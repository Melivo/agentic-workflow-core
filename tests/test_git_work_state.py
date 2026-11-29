"""Isolated Git behavior and canonical source contracts; no workflow runner."""
import base64
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT / ".apm/skills/core-shared/scripts/git_work_state.py"
spec = importlib.util.spec_from_file_location("git_work_state", HELPER)
state = importlib.util.module_from_spec(spec)
spec.loader.exec_module(state)

# Exact clauses bind the documented consumer behavior, not real agent compliance.
CLAUSES = {
    "core-execute/SKILL.md": [
        "Vor jeder Produktmutation halte den Ausgang",
        "jeweils geladenen `SKILL.md` als Nachbarbundle",
        "sowohl mit dem Ausgang als auch mit dem letzten belegten",
        "Nicht eindeutig zugeordnete Fremddrift stoppt.",
        "vor und nach dem\nAbschlussreview und vor jeder Wiederverwendung.",
        "Altes Review ohne Pin bleibt historisch, nicht aktuell.",
    ],
    "core-review/SKILL.md": [
        "jeweils\ngeladenen `SKILL.md` als Nachbarbundle",
        "Fingerprint unabhängig vor und nach dem Abschlussreview und vor Wiederverwendung:",
        "nicht ignorierte unversionierte Inhalte",
        "ergeben kein Pass.",
        "# git-work-state-sha256: <64 hex digits>",
        "Fehlender oder widersprüchlicher Pin ergibt kein\naktuelles Pass.",
    ],
}


def validate_sources(sources):
    for name, clauses in CLAUSES.items():
        for clause in clauses:
            if clause not in sources[name]:
                raise ValueError((name, clause))


class GitStateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="core-git-state-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "repo"
        self.root.mkdir()
        # No inherited Git selectors, external config, hooks, signing or identity.
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(
            GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
            GIT_CONFIG_SYSTEM=os.devnull,
            GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.invalid",
            GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="fixture@example.invalid",
            GIT_CONFIG_COUNT="3", GIT_CONFIG_KEY_0="core.hooksPath",
            GIT_CONFIG_VALUE_0=os.devnull, GIT_CONFIG_KEY_1="commit.gpgsign",
            GIT_CONFIG_VALUE_1="false", GIT_CONFIG_KEY_2="tag.gpgsign",
            GIT_CONFIG_VALUE_2="false",
        )
        self.environment = patch.dict(os.environ, self.env, clear=True)
        self.environment.start()
        self.addCleanup(self.environment.stop)
        self.git("init", "-q")
        (self.root / "tracked").write_bytes(b"original")
        (self.root / ".gitignore").write_text("ignored\n")
        self.git("add", "--", "tracked", ".gitignore")
        self.git("commit", "-qm", "fixture")

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args],
                                       env=self.env, stderr=subprocess.PIPE)

    def take(self):
        return state.snapshot(self.root)

    def native(self):
        # Independent pre-helper capture: no helper parsing/hash/path routines.
        head = self.git("rev-parse", "HEAD").strip().decode()
        heads, indexes = {}, {}
        for entry in self.git("ls-tree", "-r", "-z", "HEAD").split(b"\0"):
            if entry:
                meta, name = entry.split(b"\t", 1)
                mode, _, oid = meta.decode().split()
                heads[name] = {"mode": mode, "oid": oid}
        index = self.git("ls-files", "--stage", "-z")
        for entry in index.split(b"\0"):
            if entry:
                meta, name = entry.split(b"\t", 1)
                mode, oid, stage = meta.decode().split()
                indexes[name] = {"mode": mode, "oid": oid, "stage": int(stage)}
        other = set(filter(None, self.git("ls-files", "--others", "--exclude-standard", "-z").split(b"\0")))
        rows = []
        for raw in sorted(heads.keys() | indexes.keys() | other):
            path = os.path.join(os.fsencode(self.root), raw)
            if not os.path.lexists(path):
                wt = {"kind": "missing"}
            else:
                mode = os.lstat(path).st_mode & 0o7777
                symlink = os.path.islink(path)
                data = os.readlink(path) if symlink else Path(os.fsdecode(path)).read_bytes()
                wt = {"kind": "symlink" if symlink else "file", "mode": format(mode, "04o"),
                      "sha256": hashlib.sha256(data).hexdigest()}
            rows.append({"path_b64": base64.b64encode(raw).decode(),
                         "head": heads.get(raw), "index": indexes.get(raw),
                         "untracked": raw in other, "worktree": wt})
        index_path = Path(self.git("rev-parse", "--git-path", "index").decode().strip())
        if not index_path.is_absolute():
            index_path = self.root / index_path
        return {"head": head, "git_index_sha256": hashlib.sha256(index_path.read_bytes()).hexdigest(), "paths": rows}

    def test_native_capture_and_resume_attribution(self):
        (self.root / "foreign").write_bytes(b"preexisting")
        self.git("add", "--", "foreign")
        start = self.native()
        self.assertTrue(state.compare(start, self.take())["equal"])
        (self.root / "tracked").write_bytes(b"task")
        current = self.take()
        diff = state.compare(start, current, ["tracked"])
        self.assertTrue(diff["accepted"])
        self.assertEqual(diff["changes"][0]["fields"], ["worktree"])
        self.assertTrue(state.compare(current, self.take())["equal"])
        (self.root / "foreign").write_bytes(b"unknown")
        self.assertFalse(state.compare(start, self.take(), ["tracked"])["accepted"])
        self.assertFalse(state.compare(current, self.take())["accepted"])

    def test_equal_status_different_content(self):
        path = self.root / "tracked"
        path.write_bytes(b"one")
        before = self.take()
        path.write_bytes(b"two")
        after = self.take()
        self.assertEqual(before["status_b64"], after["status_b64"])
        self.assertNotEqual(before["fingerprint"], after["fingerprint"])
        self.assertFalse(state.compare(before, after)["accepted"])

    def test_index_and_head_never_allowed_by_path(self):
        before = self.take()
        (self.root / "tracked").write_bytes(b"staged")
        self.git("add", "--", "tracked")
        self.assertFalse(state.compare(before, self.take(), ["tracked"])["accepted"])
        staged = self.take()
        self.git("commit", "-qm", "second")
        self.assertIn("head", state.compare(staged, self.take(), ["tracked"])["anchor_changes"])

    def test_untracked_content_add_delete_rename(self):
        before = self.take()
        (self.root / "new").write_bytes(b"sentinel-not-output")
        first = self.take()
        self.assertTrue(state.compare(before, first, ["new"])["accepted"])
        self.assertEqual(state.compare(before, first)["added_b64"], [state.encoded(b"new")])
        self.assertNotIn("sentinel-not-output", json.dumps(first))
        (self.root / "new").write_bytes(b"other")
        self.assertFalse(state.compare(first, self.take())["equal"])
        (self.root / "new").rename(self.root / "renamed")
        diff = state.compare(first, self.take())
        self.assertEqual(diff["removed_b64"], [state.encoded(b"new")])
        self.assertEqual(diff["added_b64"], [state.encoded(b"renamed")])

    def test_modes_symlinks_raw_names_and_missing(self):
        (self.root / "tracked").chmod(0o755)
        os.symlink("target-one", self.root / "link")
        raw = os.fsencode(self.root) + b"/odd-\xff\nname"
        if os.name == "posix":
            with open(raw, "wb") as stream:
                stream.write(b"raw")
        before = self.take()
        self.assertTrue(state.compare(self.native(), before)["equal"])
        os.unlink(self.root / "link")
        os.symlink("target-two", self.root / "link")
        (self.root / "tracked").unlink()
        after = self.take()
        self.assertFalse(state.compare(before, after)["equal"])
        row = next(r for r in after["paths"] if r["path_b64"] == state.encoded(b"tracked"))
        self.assertEqual(row["worktree"], {"kind": "missing"})

    def test_ignored_and_read_only_git(self):
        (self.root / "ignored").write_text("not captured")
        index = (self.root / ".git/index").read_bytes()
        head = self.git("rev-parse", "HEAD")
        status = self.git("status", "--porcelain=v2", "-z", "--untracked-files=all")
        before = self.take()
        self.assertNotIn(state.encoded(b"ignored"), [p["path_b64"] for p in before["paths"]])
        self.assertTrue(state.compare(before, self.take())["equal"])
        self.assertEqual(index, (self.root / ".git/index").read_bytes())
        self.assertEqual(head, self.git("rev-parse", "HEAD"))
        self.assertEqual(status, self.git("status", "--porcelain=v2", "-z", "--untracked-files=all"))
        self.assertFalse((self.root / ".git/index.lock").exists())

    def test_unsupported_and_unreadable_no_pass(self):
        if hasattr(os, "mkfifo"):
            (self.root / "tracked").unlink()
            os.mkfifo(self.root / "tracked")
            with self.assertRaises(state.Unobservable):
                self.take()
            (self.root / "tracked").unlink()
            (self.root / "tracked").write_bytes(b"original")
        with patch.object(state, "worktree", side_effect=PermissionError):
            with self.assertRaises(PermissionError):
                self.take()
        (self.root / "tracked").unlink()
        os.symlink("/outside", self.root / "tracked")
        with self.assertRaises(state.Unobservable):
            state.worktree(self.root, b"tracked/nested")

    def test_drift_and_conflicts_no_pass(self):
        with patch.object(state, "observe", side_effect=[{"x": 1}, {"x": 2}]):
            with self.assertRaises(state.Unobservable):
                self.take()
        oid = self.git("rev-parse", "HEAD:tracked").strip()
        self.git("update-index", "--force-remove", "--", "tracked")
        subprocess.run(["git", "-C", str(self.root), "update-index", "--index-info"],
                       input=b"100644 " + oid + b" 1\ttracked\n",
                       env=self.env, check=True)
        with self.assertRaises(state.Unobservable):
            self.take()

    def test_tampered_manifest_and_duplicates(self):
        before = self.take()
        broken = copy.deepcopy(before)
        broken["head"] = "not-the-head"
        with self.assertRaises(state.Unobservable):
            state.compare(before, broken)
        del broken["fingerprint"]
        broken["paths"].append(broken["paths"][0])
        with self.assertRaises(state.Unobservable):
            state.compare(before, broken)

    def test_invalid_equal_manifests_never_pass(self):
        # Independent reproduction: neither snapshot nor fingerprint routines.
        invalid = [
            {"head": None, "git_index_sha256": None, "paths": []},
            {"head": "not-a-revision", "git_index_sha256": None, "paths": []},
            {"head": "0" * 40, "git_index_sha256": None, "paths": []},
            [], None,
        ]
        native = self.native()
        for field in ("head", "git_index_sha256", "paths"):
            broken = copy.deepcopy(native)
            del broken[field]
            invalid.append(broken)
        for field, values in {
            "head": [False, 1, "a" * 39, "g" * 40],
            "git_index_sha256": [False, 1, "", "g" * 64],
            "paths": [None, {}, "paths"],
            "schema": [None, "unknown/v1"],
            "fingerprint": [None, "", "g" * 64],
            "status_b64": [None, 1, "!"],
        }.items():
            for value in values:
                broken = copy.deepcopy(native)
                broken[field] = value
                invalid.append(broken)
        for field, values in {
            "path_b64": [None, 1, "!", state.encoded(b"nul\0name"),
                         state.encoded(b"/absolute"), state.encoded(b"../outside")],
            "head": [{}, [], {"mode": "160000", "oid": "a" * 40},
                     {"mode": "100644", "oid": "g" * 40},
                     {"mode": "100644", "oid": "0" * 40}],
            "index": [{}, {"mode": "100644", "oid": "a" * 40, "stage": True},
                      {"mode": "100644", "oid": "a" * 40, "stage": 1}],
            "untracked": [None, 0, True],
            "worktree": [None, {}, {"kind": "fifo"}, {"kind": "file"},
                         {"kind": "missing", "sha256": "a" * 64},
                         {"kind": "file", "mode": "8888", "sha256": "a" * 64},
                         {"kind": "symlink", "mode": "0777", "sha256": "x" * 64}],
        }.items():
            for value in values:
                broken = copy.deepcopy(native)
                broken["paths"][0][field] = value
                invalid.append(broken)
        for field in ("path_b64", "head", "index", "untracked", "worktree"):
            broken = copy.deepcopy(native)
            del broken["paths"][0][field]
            invalid.append(broken)
        broken = copy.deepcopy(native)
        broken["git_index_sha256"] = None
        invalid.append(broken)
        broken = copy.deepcopy(native)
        broken["paths"][0].update(head=None, index=None, untracked=False)
        invalid.append(broken)
        broken = copy.deepcopy(native)
        broken["paths"][0].update(head=None, index=None, untracked=True,
                                  worktree={"kind": "missing"})
        invalid.append(broken)
        # A correct self-hash cannot make invalid evidence observable.
        signed = copy.deepcopy(invalid[0])
        signed["fingerprint"] = hashlib.sha256(state.canonical(signed)).hexdigest()
        invalid.append(signed)
        left = Path(self.temp.name) / "invalid.json"
        right = Path(self.temp.name) / "valid.json"
        right.write_text(json.dumps(native))
        for number, broken in enumerate(invalid):
            with self.subTest(case=number):
                left.write_text(json.dumps(broken))
                for before, after in ((left, left), (left, right), (right, left)):
                    with patch("builtins.print") as output:
                        code = state.main(["compare", "--before", str(before),
                                           "--after", str(after), "--allow-path", ".gitignore"])
                    self.assertEqual(code, 2)
                    self.assertTrue(any("no pass" in str(call) for call in output.call_args_list))

    def test_native_optional_metadata_and_valid_path_transitions(self):
        start = self.native()
        self.assertNotIn("schema", start)
        self.assertNotIn("fingerprint", start)
        self.assertTrue(state.compare(start, self.take())["accepted"])
        (self.root / "tracked").unlink()
        self.assertTrue(state.compare(start, self.take(), ["tracked"])["accepted"])
        self.git("rm", "--cached", "--", "tracked")
        (self.root / "tracked").write_bytes(b"recreated after staged deletion")
        recreated = self.take()
        self.assertTrue(state.compare(self.native(), recreated)["equal"])
        row = next(r for r in recreated["paths"] if r["path_b64"] == state.encoded(b"tracked"))
        self.assertIsNotNone(row["head"])
        self.assertIsNone(row["index"])
        self.assertTrue(row["untracked"])
        # Missing index is documented, but cannot accompany index entries.
        (self.root / ".git/index").unlink()
        no_index = self.take()
        self.assertIsNone(no_index["git_index_sha256"])
        self.assertTrue(state.compare(no_index, self.take())["equal"])

    def test_cli_neighbor_bundle_without_installation(self):
        bundles = Path(self.temp.name) / "bundles"
        shared = bundles / "core-shared/scripts"
        shared.mkdir(parents=True)
        shutil.copy2(HELPER, shared / HELPER.name)
        for consumer in ("core-execute", "core-review"):
            (self.root / "tracked").write_bytes(b"original")
            skill = bundles / consumer / "SKILL.md"
            skill.parent.mkdir()
            skill.write_text("fixture")
            helper = (skill.parent / "../core-shared/scripts/git_work_state.py").resolve()
            process = subprocess.run(
                [os.sys.executable, "-B", str(helper), "snapshot", "--repo", str(self.root)],
                cwd=self.temp.name, env=self.env, capture_output=True, check=False)
            self.assertEqual(process.returncode, 0, process.stderr)
            captured = json.loads(process.stdout)
            self.assertTrue(state.compare(self.take(), captured)["equal"])
            left, right = Path(self.temp.name) / "left.json", Path(self.temp.name) / "right.json"
            left.write_text(json.dumps(captured))
            right.write_text(json.dumps(captured))
            command = [os.sys.executable, "-B", str(helper), "compare",
                       "--before", str(left), "--after", str(right)]
            self.assertEqual(subprocess.run(command, env=self.env, capture_output=True).returncode, 0)
            (self.root / "tracked").write_bytes(b"drift")
            right.write_text(json.dumps(self.take()))
            self.assertEqual(subprocess.run(command, env=self.env, capture_output=True).returncode, 1)
            right.write_text("{")
            self.assertEqual(subprocess.run(command, env=self.env, capture_output=True).returncode, 2)

    def test_staged_rename_and_worktree_mode_only(self):
        before = self.take()
        (self.root / "tracked").chmod(0o755)
        self.assertFalse(state.compare(before, self.take())["equal"])
        self.git("mv", "--", "tracked", "moved")
        diff = state.compare(before, self.take(), ["tracked", "moved"])
        self.assertFalse(diff["accepted"])
        self.assertIn("git_index_sha256", diff["anchor_changes"])

    def test_gitlink_unborn_and_nested_root_rejected(self):
        oid = self.git("rev-parse", "HEAD").strip().decode()
        self.git("update-index", "--add", "--cacheinfo", "160000," + oid + ",sub")
        with self.assertRaises(state.Unobservable):
            self.take()
        nested = self.root / "nested"
        nested.mkdir()
        with self.assertRaises(state.Unobservable):
            state.snapshot(nested)
        empty = Path(self.temp.name) / "empty"
        empty.mkdir()
        subprocess.run(["git", "-C", str(empty), "init", "-q"], env=self.env, check=True)
        with self.assertRaises(state.Unobservable):
            state.snapshot(empty)

    def test_git_environment_and_error_contract(self):
        captured = []
        def fake_run(command, **kwargs):
            captured.append((command, kwargs["env"]))
            return subprocess.CompletedProcess(command, 0, b"ok", b"")
        with patch.dict(os.environ, {"GIT_DIR": "/foreign", "GIT_INDEX_FILE": "/foreign/index"}):
            with patch.object(state.subprocess, "run", side_effect=fake_run):
                self.assertEqual(state.git(self.root, "status"), b"ok")
        command, env = captured[0]
        self.assertIn("--no-optional-locks", command)
        self.assertEqual(env["GIT_NO_LAZY_FETCH"], "1")
        self.assertEqual(env["GIT_NO_REPLACE_OBJECTS"], "1")
        self.assertNotIn("GIT_DIR", env)
        self.assertNotIn("GIT_INDEX_FILE", env)
        with patch.object(state.subprocess, "run", return_value=subprocess.CompletedProcess([], 1, b"", b"private")):
            with self.assertRaises(state.Unobservable):
                state.git(self.root, "status")

    def test_canonical_consumer_clauses_and_each_negative(self):
        sources = {name: (ROOT / ".apm/skills" / name).read_text() for name in CLAUSES}
        validate_sources(sources)
        for name, clauses in CLAUSES.items():
            for clause in clauses:
                with self.subTest(name=name, clause=clause):
                    mutated = dict(sources)
                    mutated[name] = mutated[name].replace(clause, "", 1)
                    with self.assertRaises(ValueError):
                        validate_sources(mutated)


if __name__ == "__main__":
    unittest.main()
