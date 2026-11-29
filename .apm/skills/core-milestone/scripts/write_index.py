#!/usr/bin/env python3
"""Einziger Schreibweg für `.agentic-workflow/goals/<Gnn>/index.yaml`.

Sperre pro exaktem Index (stabile Nachbardatei, nie gelöscht), Vergleich der
vollständigen Ausgangsbytes (SHA-256) oder erwarteter Abwesenheit unter dieser
Sperre, danach atomarer Ersatz aus demselben Verzeichnis. Nur Linux auf lokal
geprüften Dateisystemen; alles andere stoppt ohne generischen Rückfall.
Harte Grenze 1 MiB für alten und neuen Index; größere Bestände werden ohne
Hash abgelehnt, nie trunkiert. Schützt nur gegen Schreiber, die denselben Helfer nutzen.

Nutzung (neue Bytes über stdin):
  write_index.py snapshot --root R --index .agentic-workflow/goals/G01/index.yaml
  write_index.py write --root R --index ... (--expected-sha256 HEX | --expect-absent)
"""
import argparse
import errno
import fcntl
import hashlib
import json
import os
import re
import stat
import sys
import time

EXIT_USAGE, EXIT_STALE, EXIT_BUSY, EXIT_PLATFORM, EXIT_IO = 2, 3, 4, 5, 6
LOCAL_FS = {'ext2', 'ext3', 'ext4', 'xfs', 'btrfs', 'tmpfs', 'f2fs'}
INDEX_RE = re.compile(r'\.agentic-workflow/goals/(G[0-9]{2,})/index\.yaml')
REVISION_RE = re.compile(rb'^revision: *([0-9]+) *$', re.M)
SCHEMA_RE = re.compile(rb'^schema: *milestone-index/v1 *$', re.M)
KEY_RE = {key: re.compile(rb'^["\']?' + key + rb'["\']?\s*:', re.M) for key in (b'schema', b'revision')}
MAX_BYTES = 1 << 20


class Stop(Exception):
    def __init__(self, code, reason):
        super().__init__(reason)
        self.code, self.reason = code, reason


def no_symlink_dir(path):
    try:
        info = os.lstat(path)
    except FileNotFoundError:
        raise Stop(EXIT_USAGE, f'Verzeichnis fehlt: {path}')
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode):
        raise Stop(EXIT_USAGE, f'kein echtes Verzeichnis (Symlink/Datei): {path}')


def resolve(root_arg, index_arg):
    """Kanonische Identität: echte Wurzel + exakter relativer Pfad ohne Aliase."""
    if not sys.platform.startswith('linux'):
        raise Stop(EXIT_PLATFORM, 'nur Linux unterstützt')
    if not os.path.isabs(root_arg) or os.path.realpath(root_arg) != os.path.normpath(root_arg):
        raise Stop(EXIT_USAGE, 'Wurzel muss absolut und symlinkfrei sein')
    if os.path.isabs(index_arg) or not INDEX_RE.fullmatch(index_arg):
        raise Stop(EXIT_USAGE, 'Index muss exakt .agentic-workflow/goals/<Gnn>/index.yaml lauten')
    root = os.path.normpath(root_arg)
    no_symlink_dir(root)
    current = root
    for part in index_arg.split('/')[:-1]:
        current = os.path.join(current, part)
        no_symlink_dir(current)
    fstype = mount_fstype(current)
    if fstype not in LOCAL_FS:
        raise Stop(EXIT_PLATFORM, f'Dateisystem {fstype!r} nicht als lokal abgesichert')
    return current, os.path.join(current, 'index.yaml')


def mount_fstype(directory):
    best, fstype = '', None
    try:
        with open('/proc/self/mountinfo', encoding='utf-8') as handle:
            for line in handle:
                left, _, right = line.partition(' - ')
                point = re.sub(r'\\([0-7]{3})', lambda m: chr(int(m.group(1), 8)), left.split()[4])
                prefix = point.rstrip('/') + '/'
                if (directory + '/').startswith(prefix) and len(point) >= len(best):
                    best, fstype = point, right.split()[0]
    except OSError:
        raise Stop(EXIT_PLATFORM, 'mountinfo nicht lesbar')
    return fstype


def read_index(path):
    """(bytes, mode) des aktuellen Index oder (None, None) bei Abwesenheit."""
    try:
        # Auch eine Pipe ohne Gegenstelle muss bis zur Typprüfung öffnen können.
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK)
    except FileNotFoundError:
        return None, None
    except OSError as exc:
        if exc.errno == errno.ELOOP:
            raise Stop(EXIT_USAGE, 'Index ist ein Symlink')
        raise Stop(EXIT_IO, f'Index nicht lesbar: {exc}')
    with os.fdopen(fd, 'rb') as handle:
        info = os.fstat(handle.fileno())
        if not stat.S_ISREG(info.st_mode):
            raise Stop(EXIT_USAGE, 'Index ist keine reguläre Datei')
        if info.st_nlink != 1:
            raise Stop(EXIT_USAGE, 'Index hat Hardlinks; Identität mehrdeutig')
        data = handle.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise Stop(EXIT_USAGE, 'Index größer als 1 MiB; kein Vergleich, nicht geschrieben')
        return data, stat.S_IMODE(info.st_mode)


def acquire(directory, timeout):
    lock = os.path.join(directory, '.index.yaml.lock')
    try:
        fd = os.open(lock, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600)
    except OSError as exc:
        raise Stop(EXIT_USAGE if exc.errno == errno.ELOOP else EXIT_IO, f'Sperrdatei unbrauchbar: {exc}')
    info = os.fstat(fd)
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        os.close(fd)
        raise Stop(EXIT_USAGE, 'Sperrdatei ist keine eindeutige reguläre Datei')
    deadline = time.monotonic() + timeout
    while True:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return fd
        except BlockingIOError:
            if time.monotonic() >= deadline:
                os.close(fd)
                raise Stop(EXIT_BUSY, 'Index gesperrt; nicht geschrieben, später neu lesen')
            time.sleep(0.02)


def validate_new(data, old):
    if len(data) > MAX_BYTES or not data.strip():
        raise Stop(EXIT_USAGE, 'neuer Inhalt leer oder zu groß')
    try:
        data.decode('utf-8')
    except UnicodeDecodeError:
        raise Stop(EXIT_USAGE, 'neuer Inhalt ist kein UTF-8')
    if len(KEY_RE[b'schema'].findall(data)) != 1 or len(SCHEMA_RE.findall(data)) != 1:
        raise Stop(EXIT_USAGE, 'genau eine Zeile schema: milestone-index/v1 erforderlich')
    if len(KEY_RE[b'revision'].findall(data)) != 1:
        raise Stop(EXIT_USAGE, 'genau eine revision-Zeile erforderlich')
    revisions = REVISION_RE.findall(data)
    old_revisions = [] if old is None else REVISION_RE.findall(old)
    expected = 1 if old is None else int(old_revisions[0]) + 1 if len(old_revisions) == 1 else None
    if len(revisions) != 1 or expected is None or int(revisions[0]) != expected:
        raise Stop(EXIT_USAGE, f'revision muss genau einmal und gleich {expected} sein')


def write(directory, index, data, expected_sha, expect_absent, timeout):
    fd = acquire(directory, timeout)
    temporary = None
    try:
        old, mode = read_index(index)
        if expect_absent:
            if old is not None:
                raise Stop(EXIT_STALE, 'Index existiert bereits; neu lesen')
        elif old is None or hashlib.sha256(old).hexdigest() != expected_sha:
            raise Stop(EXIT_STALE, 'Ausgangsfassung geändert oder fehlt; neu lesen, nicht blind wiederholen')
        validate_new(data, old)
        candidate = os.path.join(directory, f'.index.yaml.{os.getpid()}.{time.monotonic_ns()}.tmp')
        tmp_fd = os.open(candidate, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600)
        temporary = candidate  # erst nach O_EXCL eigene Datei; nur diese wird aufgeräumt
        with os.fdopen(tmp_fd, 'wb') as handle:
            handle.write(data)
            handle.flush()
            os.fchmod(handle.fileno(), mode if mode is not None else 0o644 & ~current_umask())
            os.fsync(handle.fileno())
        if expect_absent:
            os.link(temporary, index)  # kein Überschreiben, auch nicht fremder Dateien
            os.unlink(temporary)
        else:
            os.replace(temporary, index)
        temporary = None
        dir_fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
        try:
            os.fsync(dir_fd)
        finally:
            os.close(dir_fd)
        return hashlib.sha256(data).hexdigest()
    except FileExistsError:
        raise Stop(EXIT_STALE, 'Index entstand parallel ohne Sperre; neu lesen')
    except OSError as exc:
        raise Stop(EXIT_IO, f'Schreibergebnis unklar ({exc}); zuerst neu lesen')
    finally:
        if temporary is not None:
            try:
                os.unlink(temporary)
            except FileNotFoundError:
                pass
        os.close(fd)  # gibt flock frei; Sperrdatei bleibt bewusst bestehen


def current_umask():
    value = os.umask(0)
    os.umask(value)
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('command', choices=('snapshot', 'write'))
    parser.add_argument('--root', required=True)
    parser.add_argument('--index', required=True)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--expected-sha256')
    group.add_argument('--expect-absent', action='store_true')
    parser.add_argument('--timeout', type=float, default=5.0)
    args = parser.parse_args(argv)
    try:
        directory, index = resolve(args.root, args.index)
        if args.command == 'snapshot':
            old, _ = read_index(index)
            result = {'status': 'absent'} if old is None else {
                'status': 'present', 'sha256': hashlib.sha256(old).hexdigest(), 'bytes': len(old)}
        else:
            if not (args.expect_absent or re.fullmatch(r'[0-9a-f]{64}', args.expected_sha256 or '')):
                raise Stop(EXIT_USAGE, '--expected-sha256 (64 hex) oder --expect-absent erforderlich')
            if not 0 < args.timeout <= 30:
                raise Stop(EXIT_USAGE, '--timeout muss in (0, 30] liegen')
            data = sys.stdin.buffer.read(MAX_BYTES + 1)
            result = {'status': 'written', 'sha256': write(
                directory, index, data, args.expected_sha256, args.expect_absent, args.timeout)}
    except Stop as stop:
        print(json.dumps({'status': 'refused', 'code': stop.code, 'reason': stop.reason}, ensure_ascii=False))
        return stop.code
    print(json.dumps(result))
    return 0


if __name__ == '__main__':
    sys.exit(main())
