"""Regressionen für den gemeinsamen Core-Indexschreibweg (echte Prozesse, temp FS)."""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HELPER = Path(__file__).resolve().parents[1] / '.apm/skills/core-milestone/scripts/write_index.py'
REL = '.agentic-workflow/goals/G01/index.yaml'


def content(revision, marker='a'):
    return f'schema: milestone-index/v1\ngoal_path: .agentic-workflow/goals/G01/goal.md\nrevision: {revision}\n# {marker}\n'.encode()


def run(root, *args, data=b'', index=REL, timeout=60):
    proc = subprocess.run([sys.executable, '-I', '-B', str(HELPER), *args, '--root', str(root), '--index', index],
                          input=data, capture_output=True, timeout=timeout)
    return proc.returncode, json.loads(proc.stdout or b'{}')


class IndexWriterTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(os.path.realpath(self.tmp.name))
        self.goal = self.root / '.agentic-workflow/goals/G01'
        self.goal.mkdir(parents=True)
        self.index = self.goal / 'index.yaml'

    def tearDown(self):
        self.tmp.cleanup()

    def sha(self):
        return hashlib.sha256(self.index.read_bytes()).hexdigest()

    def leftovers(self):
        return sorted(p.name for p in self.goal.iterdir() if p.name.endswith('.tmp'))

    def test_create_update_and_stale(self):
        self.assertEqual(run(self.root, 'snapshot')[1]['status'], 'absent')
        self.assertEqual(run(self.root, 'write', '--expect-absent', data=content(1))[0], 0)
        self.assertEqual(run(self.root, 'write', '--expect-absent', data=content(1, 'b'))[0], 3)
        old = self.sha()
        code, out = run(self.root, 'write', '--expected-sha256', old, data=content(2))
        self.assertEqual((code, out['sha256']), (0, self.sha()))
        lock_inode = (self.goal / '.index.yaml.lock').stat().st_ino
        # gleiche Revision, fremd geänderter Inhalt: stale trotz identischem Zähler
        self.index.write_bytes(content(2, 'foreign'))
        before = self.index.read_bytes()
        self.assertEqual(run(self.root, 'write', '--expected-sha256', old, data=content(3))[0], 3)
        self.assertEqual(self.index.read_bytes(), before)
        self.assertEqual((self.goal / '.index.yaml.lock').stat().st_ino, lock_inode)
        self.assertEqual(self.leftovers(), [])

    def test_revision_and_schema_validation(self):
        run(self.root, 'write', '--expect-absent', data=content(1))
        for bad in (content(3), content(1), b'revision: 2\n', b''):
            self.assertEqual(run(self.root, 'write', '--expected-sha256', self.sha(), data=bad)[0], 2)
        self.assertEqual(self.index.read_bytes(), content(1))
        self.assertEqual(run(self.root, 'write', data=content(2))[0], 2)  # kein Altmodus ohne Vergleich
        for dup in (b'schema: other/v9\n' + content(2), content(2) + b'schema: milestone-index/v1\n',
                    content(2) + b'"schema": other/v9\n', content(2) + b"'revision': 9\n",
                    content(2).replace(b'schema: milestone-index/v1', b'schema: "milestone-index/v1"')):
            self.assertEqual(run(self.root, 'write', '--expected-sha256', self.sha(), data=dup)[0], 2, dup)
        self.assertEqual(self.index.read_bytes(), content(1))

    def test_oversized_index_refused_without_hash(self):
        prefix = content(3) + b'#' * (1 << 20)
        self.index.write_bytes(prefix + b'A')
        truncated = hashlib.sha256((prefix + b'A')[:(1 << 20) + 1]).hexdigest()
        self.assertEqual(run(self.root, 'snapshot')[0], 2)
        self.index.write_bytes(prefix + b'B')  # Drift hinter der Grenze
        self.assertEqual(run(self.root, 'write', '--expected-sha256', truncated, data=content(4))[0], 2)
        self.assertEqual(self.index.read_bytes(), prefix + b'B')
        self.index.write_bytes(content(1))
        self.assertEqual(run(self.root, 'write', '--expected-sha256', self.sha(),
                             data=content(2) + b'#' * (1 << 20))[0], 2)
        self.assertEqual(self.index.read_bytes(), content(1))
        self.assertEqual(self.leftovers(), [])

    def test_concurrent_processes_single_winner(self):
        run(self.root, 'write', '--expect-absent', data=content(1))
        base = self.sha()
        script = ('import subprocess,sys;sys.exit(subprocess.run([sys.executable,"-I","-B",sys.argv[1],"write",'
                  '"--root",sys.argv[2],"--index",sys.argv[3],"--expected-sha256",sys.argv[4],"--timeout","20"],'
                  'input=sys.argv[5].encode(),capture_output=True).returncode)')
        procs = [subprocess.Popen([sys.executable, '-c', script, str(HELPER), str(self.root), REL, base,
                                   content(2, f'w{i}').decode()]) for i in range(12)]
        codes = sorted(p.wait(timeout=60) for p in procs)
        self.assertEqual(codes, [0] + [3] * 11)
        self.assertIn(b'revision: 2', self.index.read_bytes())
        self.assertEqual(self.leftovers(), [])

    def test_busy_lock_is_bounded(self):
        run(self.root, 'write', '--expect-absent', data=content(1))
        holder = subprocess.Popen([sys.executable, '-c', 'import fcntl,os,sys,time;fd=os.open(sys.argv[1],os.O_RDWR);'
                                   'fcntl.flock(fd,fcntl.LOCK_EX);print("x",flush=True);time.sleep(30)',
                                   str(self.goal / '.index.yaml.lock')], stdout=subprocess.PIPE)
        try:
            holder.stdout.readline()
            code, out = run(self.root, 'write', '--expected-sha256', self.sha(), '--timeout', '0.3', data=content(2))
            self.assertEqual(code, 4, out)
            self.assertEqual(self.index.read_bytes(), content(1))
        finally:
            holder.kill()
            holder.wait()
            holder.stdout.close()

    def test_path_aliases_and_links_refused(self):
        for index in ('./' + REL, REL.replace('G01/', 'G01/../G01/'), '/tmp/index.yaml',
                      '.agentic-workflow/goals/G01/other.yaml', '.agentic-workflow/goals/x/index.yaml'):
            self.assertEqual(run(self.root, 'write', '--expect-absent', data=content(1), index=index)[0], 2, index)
        foreign = self.root / 'foreign.yaml'
        foreign.write_bytes(b'keep')
        self.index.symlink_to(foreign)
        self.assertEqual(run(self.root, 'write', '--expect-absent', data=content(1))[0], 2)
        self.index.unlink()
        os.link(foreign, self.index)
        sha = hashlib.sha256(b'keep').hexdigest()
        self.assertEqual(run(self.root, 'write', '--expected-sha256', sha, data=content(1))[0], 2)
        self.index.unlink()
        (self.goal / '.index.yaml.lock').unlink()  # nur im Test: Sperrdatei durch Symlink ersetzen
        (self.goal / '.index.yaml.lock').symlink_to(foreign)
        self.assertEqual(run(self.root, 'write', '--expect-absent', data=content(1))[0], 2)
        (self.goal / '.index.yaml.lock').unlink()
        other = self.root / 'real-goals'
        other.mkdir()
        (self.root / '.agentic-workflow/goals/G02').symlink_to(other)
        self.assertEqual(run(self.root, 'write', '--expect-absent', data=content(1),
                             index='.agentic-workflow/goals/G02/index.yaml')[0], 2)
        link_root = self.root / 'alias-root'
        link_root.symlink_to(self.root)
        self.assertEqual(run(link_root, 'write', '--expect-absent', data=content(1))[0], 2)
        self.assertEqual(foreign.read_bytes(), b'keep')
        self.assertEqual(list(other.iterdir()), [])

    def test_fifo_index_refused_without_blocking(self):
        os.mkfifo(self.index)
        before = self.index.lstat()
        for args in (('snapshot',), ('write', '--expect-absent')):
            with self.subTest(command=args[0]):
                code, out = run(self.root, *args, data=content(1), timeout=5)
                self.assertEqual(code, 2, out)
                self.assertEqual(out['reason'], 'Index ist keine reguläre Datei')
                self.assertEqual(self.index.lstat().st_ino, before.st_ino)
        self.index.unlink()
        self.assertEqual(run(self.root, 'write', '--expect-absent', '--timeout', '0.2',
                             data=content(1), timeout=5)[0], 0)
        self.assertEqual(self.index.read_bytes(), content(1))
        self.assertEqual(self.leftovers(), [])

    def test_unsupported_filesystem_stops(self):
        sys.path.insert(0, str(HELPER.parent))
        try:
            import write_index
        finally:
            sys.path.pop(0)
        original = write_index.mount_fstype
        write_index.mount_fstype = lambda directory: 'nfs4'
        try:
            with self.assertRaises(write_index.Stop) as caught:
                write_index.resolve(str(self.root), REL)
            self.assertEqual(caught.exception.code, write_index.EXIT_PLATFORM)
        finally:
            write_index.mount_fstype = original
        original_platform = write_index.sys.platform
        write_index.sys.platform = 'darwin'
        try:
            with self.assertRaises(write_index.Stop) as caught:
                write_index.resolve(str(self.root), REL)
            self.assertEqual(caught.exception.code, write_index.EXIT_PLATFORM)
        finally:
            write_index.sys.platform = original_platform

    def test_replace_failure_keeps_original_and_cleans_temp(self):
        run(self.root, 'write', '--expect-absent', data=content(1))
        sys.path.insert(0, str(HELPER.parent))
        try:
            import write_index
        finally:
            sys.path.pop(0)
        original = write_index.os.replace

        def fail(*_):
            raise OSError(28, 'No space left on device')
        write_index.os.replace = fail
        try:
            with self.assertRaises(write_index.Stop) as caught:
                write_index.write(str(self.goal), str(self.index), content(2), self.sha(), False, 1.0)
            self.assertEqual(caught.exception.code, write_index.EXIT_IO)
        finally:
            write_index.os.replace = original
        self.assertEqual(self.index.read_bytes(), content(1))
        self.assertEqual(self.leftovers(), [])
        unrelated = self.goal / 'notes.tmp'
        unrelated.write_bytes(b'user')
        self.assertEqual(run(self.root, 'write', '--expected-sha256', self.sha(), data=content(2))[0], 0)
        self.assertEqual(unrelated.read_bytes(), b'user')


if __name__ == '__main__':
    unittest.main()
