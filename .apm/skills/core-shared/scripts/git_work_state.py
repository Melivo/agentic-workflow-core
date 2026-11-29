#!/usr/bin/env python3
"""Read-only Git evidence. JSON on stdout; errors never expose file contents."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

SCHEMA = "git-work-state/v1"
TIMEOUT = 60


class Unobservable(ValueError):
    """No reliable evidence can be produced."""


def encoded(value):
    return base64.b64encode(value).decode("ascii")


def digest(value):
    return hashlib.sha256(value).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def git(root, *args):
    env = dict(os.environ)
    for key in list(env):
        if key.startswith("GIT_") and key not in {"GIT_CONFIG_NOSYSTEM", "GIT_CONFIG_GLOBAL"}:
            del env[key]
    env.update(GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0",
               GIT_NO_LAZY_FETCH="1", GIT_NO_REPLACE_OBJECTS="1", LC_ALL="C")
    result = subprocess.run(
        ["git", "--no-optional-locks", "--no-lazy-fetch", "-c", "core.fsmonitor=false",
         "-c", "core.untrackedCache=false", "-C", os.fspath(root), *args],
        env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=TIMEOUT,
        check=False,
    )
    if result.returncode:
        raise Unobservable("Git observation failed")
    return result.stdout


def safe_path(root, raw):
    parts = raw.split(b"/")
    if not raw or any(p in {b"", b".", b"..", b".git"} for p in parts):
        raise Unobservable("Unsafe repository path")
    current = os.fsencode(root)
    for part in parts[:-1]:
        current = os.path.join(current, part)
        try:
            if not stat.S_ISDIR(os.lstat(current).st_mode):
                raise Unobservable("Non-directory ancestor")
        except FileNotFoundError:
            break
    return os.path.join(os.fsencode(root), raw)


def stable_stat(value):
    return (value.st_dev, value.st_ino, value.st_mode, value.st_size,
            value.st_mtime_ns, value.st_ctime_ns)


def worktree(root, raw):
    path = safe_path(root, raw)
    try:
        before = os.lstat(path)
    except FileNotFoundError:
        return {"kind": "missing"}
    mode = stat.S_IMODE(before.st_mode)
    if stat.S_ISLNK(before.st_mode):
        value = os.readlink(path)
        kind = "symlink"
        checksum = digest(value)
    elif stat.S_ISREG(before.st_mode):
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        fd = os.open(path, flags)
        with os.fdopen(fd, "rb") as stream:
            opened = os.fstat(stream.fileno())
            if not stat.S_ISREG(opened.st_mode) or (opened.st_dev, opened.st_ino) != (before.st_dev, before.st_ino):
                raise Unobservable("File replaced during observation")
            hashed = hashlib.sha256()
            while block := stream.read(1024 * 1024):
                hashed.update(block)
            after_fd = os.fstat(stream.fileno())
        if stable_stat(opened) != stable_stat(after_fd):
            raise Unobservable("File changed during observation")
        kind, checksum = "file", hashed.hexdigest()
    else:
        raise Unobservable("Unsupported worktree type")
    after = os.lstat(path)
    if stable_stat(before) != stable_stat(after):
        raise Unobservable("Path changed during observation")
    return {"kind": kind, "mode": format(mode, "04o"), "sha256": checksum}


def index_fingerprint(root):
    raw = git(root, "rev-parse", "--git-path", "index").rstrip(b"\n")
    path = Path(os.fsdecode(raw))
    if not path.is_absolute():
        path = root / path
    try:
        before = path.lstat()
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(before.st_mode):
        raise Unobservable("Unsupported index file")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(path, flags), "rb") as stream:
        opened = os.fstat(stream.fileno())
        if stable_stat(before) != stable_stat(opened):
            raise Unobservable("Index replaced")
        checksum = hashlib.sha256()
        while block := stream.read(1024 * 1024):
            checksum.update(block)
        if stable_stat(opened) != stable_stat(os.fstat(stream.fileno())):
            raise Unobservable("Index changed")
    if stable_stat(before) != stable_stat(path.lstat()):
        raise Unobservable("Index path changed")
    return checksum.hexdigest()


def observe(root):
    head = git(root, "rev-parse", "--verify", "HEAD").strip().decode("ascii")
    tree = git(root, "ls-tree", "-r", "-z", "HEAD")
    index = git(root, "ls-files", "--stage", "-z")
    other = git(root, "ls-files", "--others", "--exclude-standard", "-z")
    status = git(root, "status", "--porcelain=v2", "-z", "--untracked-files=all")
    heads, indexes = {}, {}
    for record in tree.split(b"\0"):
        if record:
            meta, path = record.split(b"\t", 1)
            mode, kind, oid = meta.split()
            if kind != b"blob":
                raise Unobservable("Gitlinks/submodules require separate evidence")
            heads[path] = {"mode": mode.decode(), "oid": oid.decode()}
    for record in index.split(b"\0"):
        if record:
            meta, path = record.split(b"\t", 1)
            mode, oid, stage = meta.split()
            if stage != b"0" or mode == b"160000" or path in indexes:
                raise Unobservable("Unmerged index or gitlink")
            indexes[path] = {"mode": mode.decode(), "oid": oid.decode(), "stage": 0}
    others = set(filter(None, other.split(b"\0")))
    paths = []
    for path in sorted(set(heads) | set(indexes) | others):
        paths.append({"path_b64": encoded(path), "head": heads.get(path),
                      "index": indexes.get(path), "untracked": path in others,
                      "worktree": worktree(root, path)})
    return {"head": head, "git_index_sha256": index_fingerprint(root),
            "status_b64": encoded(status), "paths": paths}


def snapshot(repo):
    root = Path(repo).resolve(strict=True)
    actual = os.fsdecode(git(root, "rev-parse", "--show-toplevel").rstrip(b"\n"))
    if Path(actual).resolve() != root:
        raise Unobservable("--repo must name the repository root")
    first, second = observe(root), observe(root)
    if first != second:
        raise Unobservable("Repository drift during observation")
    value = {"schema": SCHEMA, **first}
    value["fingerprint"] = digest(canonical(value))
    return value


def path_map(value):
    """Validate evidence before any equality or permission decision."""
    def checksum(item, lengths):
        return (isinstance(item, str) and len(item) in lengths
                and re.fullmatch("[0-9a-f]+", item) is not None)

    if (not isinstance(value, dict) or not checksum(value.get("head"), (40, 64))
            or value["head"] == "0" * len(value["head"])):
        raise Unobservable("Invalid HEAD")
    oid_length = len(value["head"])
    if ("git_index_sha256" not in value
            or (value["git_index_sha256"] is not None
                and not checksum(value["git_index_sha256"], (64,)))
            or not isinstance(value.get("paths"), list)):
        raise Unobservable("Invalid manifest anchors or paths")
    if "schema" in value and value["schema"] != SCHEMA:
        raise Unobservable("Unsupported manifest schema")
    if "status_b64" in value:
        if not isinstance(value["status_b64"], str):
            raise Unobservable("Invalid status encoding")
        base64.b64decode(value["status_b64"], validate=True)
    if "fingerprint" in value and not checksum(value["fingerprint"], (64,)):
        raise Unobservable("Invalid fingerprint")
    result = {}
    for row in value["paths"]:
        if (not isinstance(row, dict)
                or not {"path_b64", "head", "index", "untracked", "worktree"} <= row.keys()
                or not isinstance(row["path_b64"], str)
                or type(row["untracked"]) is not bool):
            raise Unobservable("Invalid path row")
        raw = base64.b64decode(row["path_b64"], validate=True)
        if b"\0" in raw or encoded(raw) != row["path_b64"]:
            raise Unobservable("Invalid path encoding")
        safe_path(Path("."), raw)
        for key in ("head", "index"):
            entry = row[key]
            if entry is None:
                continue
            if (not isinstance(entry, dict)
                    or entry.get("mode") not in ("100644", "100755", "120000")
                    or not checksum(entry.get("oid"), (oid_length,))
                    or entry["oid"] == "0" * oid_length
                    or (key == "index" and (type(entry.get("stage")) is not int
                                            or entry["stage"] != 0))):
                raise Unobservable("Invalid Git path state")
        wt = row["worktree"]
        if not isinstance(wt, dict):
            raise Unobservable("Invalid worktree state")
        if wt.get("kind") == "missing":
            if wt != {"kind": "missing"}:
                raise Unobservable("Invalid missing state")
        elif (wt.get("kind") not in ("file", "symlink")
              or not isinstance(wt.get("mode"), str)
              or re.fullmatch("[0-7]{4}", wt["mode"]) is None
              or not checksum(wt.get("sha256"), (64,))):
            raise Unobservable("Invalid worktree metadata")
        if (row["index"] is not None and (row["untracked"]
                                         or value["git_index_sha256"] is None)
                or row["untracked"] and wt["kind"] == "missing"
                or row["head"] is None and row["index"] is None and not row["untracked"]):
            raise Unobservable("Inconsistent path state")
        if raw in result:
            raise Unobservable("Duplicate path identity")
        result[raw] = {key: row[key] for key in ("head", "index", "untracked", "worktree")}
    return result


def compare(before, after, allowed=()):
    """Field comparison also accepts the documented native pre-T01 manifest."""
    left, right = path_map(before), path_map(after)
    for value in (before, after):
        if "fingerprint" in value:
            unsigned = {k: v for k, v in value.items() if k != "fingerprint"}
            if digest(canonical(unsigned)) != value["fingerprint"]:
                raise Unobservable("Manifest fingerprint mismatch")
    allowed = {os.fsencode(p) for p in allowed}
    changes, unexpected = [], []
    for raw in sorted(set(left) | set(right)):
        a, b = left.get(raw), right.get(raw)
        if a == b:
            continue
        fields = [k for k in ("head", "index", "untracked", "worktree")
                  if (a or {}).get(k) != (b or {}).get(k)]
        entry = {"path_b64": encoded(raw), "fields": fields, "before": a, "after": b}
        changes.append(entry)
        # Permission only covers worktree/path-set changes, never staged/history changes.
        if raw not in allowed or any(k in fields for k in ("head", "index")):
            unexpected.append(entry)
    anchors = [k for k in ("head", "git_index_sha256") if before[k] != after[k]]
    # Status is diagnostic, not a substitute for field comparison.
    return {"equal": not changes and not anchors, "accepted": not unexpected and not anchors,
            "anchor_changes": anchors, "changes": changes, "unexpected": unexpected,
            "intersection_b64": [encoded(p) for p in sorted(set(left) & set(right))],
            "added_b64": [encoded(p) for p in sorted(set(right) - set(left))],
            "removed_b64": [encoded(p) for p in sorted(set(left) - set(right))]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    take = commands.add_parser("snapshot")
    take.add_argument("--repo", required=True)
    diff = commands.add_parser("compare")
    diff.add_argument("--before", required=True)
    diff.add_argument("--after", required=True)
    diff.add_argument("--allow-path", action="append", default=[])
    args = parser.parse_args(argv)
    try:
        if args.command == "snapshot":
            value, code = snapshot(args.repo), 0
        else:
            with open(args.before, encoding="utf-8") as stream:
                before = json.load(stream)
            with open(args.after, encoding="utf-8") as stream:
                after = json.load(stream)
            value = compare(before, after, args.allow_path)
            code = 0 if value["accepted"] else 1
        print(json.dumps(value, indent=2, sort_keys=True))
        return code
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        print("git_work_state: observation/comparison unavailable; no pass", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
