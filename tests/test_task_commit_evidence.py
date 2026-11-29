"""T02: source-rule regression and separate native Git evidence, not a runner."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "execute": ROOT / ".apm/skills/core-execute/SKILL.md",
    "devops": ROOT / ".apm/skills/core-devops/references/git-operations.md",
}
# Independent required clauses; deleting any one must fail its source check.
RULES = {
    "execute": (
        "erst nach Integration und erfolgreicher Prüfung",
        "samt separater SCM-Freigabe",
        "Ohne diese Freigabe bleiben Index und History unverändert",
        "bestehendes Staging und fremde Arbeitsbaumänderungen bleiben erhalten",
        "Überlappende oder nicht eindeutig eigene Pfade blockieren den Commit",
        "Ohne Dateiänderung entsteht kein Commit; kein leerer Commit",
        "als neue additive Commits",
        "mit Befundreferenz und betroffenen Task-IDs",
        "kein automatischer Amend oder History-Rewrite",
        "Commit-ID, Elterncommit und verbleibenden Fremdstand",
        "acceptance[].evidence",
        "checks[].evidence",
        "limitations",
        "nicht ausgeführt",
        "Nach einem Commit erhebe den Git-Stand neu",
        "../core-devops/references/git-operations.md#begrenzte-task--und-korrekturcommits",
    ),
    "devops": (
        "Nur eine separate ausdrückliche SCM-Freigabe",
        "Ohne Freigabe bleiben Index und History unverändert",
        "oder nicht eindeutig eigene Pfade blockieren",
        "Fremdes Staging und fremde Arbeitsbaumänderungen bleiben erhalten",
        "Nach Integration und erfolgreichen betroffenen Checks",
        "Ohne Dateiänderung entsteht kein Commit; kein leerer Commit",
        "git --literal-pathspecs add -- <pfade>",
        "git --literal-pathspecs commit --only -m <nachricht> -- <pfade>",
        "bei Inhaltsdrift stoppe und prüfe neu",
        "Keine Hooks umgehen",
        "Befundreferenz und betroffene Task-IDs",
        "kein automatischer Amend oder History-Rewrite",
        "Commit-ID, Elterncommit und verbleibenden Fremdstand",
        "nicht ausgeführt",
        "isolierte native Git-Tests belegen nur das Git-Verhalten",
    ),
}


def normalized(text):
    return " ".join(text.replace("\u0060", "").split())


def contract_section(owner, text):
    text = normalized(text)
    if owner == "execute":
        return text.split("### 5. Serialisiert integrieren und verifizieren", 1)[-1].split(
            "### 6. An frisches Review übergeben", 1)[0]
    return text.split("## Begrenzte Task- und Korrekturcommits", 1)[-1].split(
        "## History und Remote", 1)[0]


def missing_rules(owner, text):
    text = normalized(contract_section(owner, text))
    return [rule for rule in RULES[owner] if normalized(rule) not in text]


class SourceContracts(unittest.TestCase):
    """Static consistency only; these assertions do not enforce agent decisions."""

    def test_current_sources(self):
        for owner, path in SOURCES.items():
            with self.subTest(owner=owner):
                self.assertEqual(missing_rules(owner, path.read_text()), [])

    def test_each_removed_clause_fails_independently(self):
        for owner, path in SOURCES.items():
            original = normalized(contract_section(owner, path.read_text()))
            for rule in RULES[owner]:
                with self.subTest(owner=owner, removed=rule):
                    anchor = normalized(rule)
                    self.assertEqual(original.count(anchor), 1)
                    self.assertIn(rule, missing_rules(owner, original.replace(anchor, "", 1)))

    def test_wrapping_and_unrelated_prose_do_not_fail(self):
        for owner, path in SOURCES.items():
            text = path.read_text()
            self.assertEqual(missing_rules(owner, text.replace(" ", "\n") + "\nHinweis."), [])


def isolated_environment(home):
    """Allowlist only; never inherit GIT_DIR/INDEX_FILE/CONFIG/OBJECT_* or identity."""
    return {
        "PATH": os.defpath,
        "HOME": str(home),
        "XDG_CONFIG_HOME": str(home),
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_SYSTEM": os.devnull,
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_ATTR_NOSYSTEM": "1",
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_AUTHOR_NAME": "Fixture",
        "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
        "GIT_COMMITTER_NAME": "Fixture",
        "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
        "LC_ALL": "C",
    }


class NativeGitEvidence(unittest.TestCase):
    """Explicit commands in disposable repositories, no authorization/commit runner."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="t02-git-", dir="/tmp/opencode")
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        self.repo = base / "repo"
        self.repo.mkdir()
        home = base / "home"
        home.mkdir()
        hooks = base / "empty-hooks"
        hooks.mkdir()
        self.env = isolated_environment(home)
        self.git_executable = shutil.which("git", path=os.defpath)
        self.assertIsNotNone(self.git_executable, "native Git is required")
        self.prefix = [
            self.git_executable, "-c", "core.hooksPath=" + str(hooks),
            "-c", "commit.gpgSign=false", "-c", "tag.gpgSign=false",
            "-c", "core.fsmonitor=false", "-c", "core.untrackedCache=false",
            "--literal-pathspecs",
        ]
        self.git("init", "--template=", "-b", "fixture")
        for name in ("task.txt", "foreign-staged.txt", "foreign-worktree.txt"):
            self.write(name, "base\n")
        self.git("add", "--", "task.txt", "foreign-staged.txt", "foreign-worktree.txt")
        self.git("commit", "-m", "fixture baseline")
        self.parent = self.git("rev-parse", "HEAD").stdout

    def git(self, *args, check=True):
        return subprocess.run(
            self.prefix + list(args), cwd=self.repo, env=self.env,
            capture_output=True, check=check, timeout=20,
        )

    def write(self, name, text):
        (self.repo / name).write_text(text)

    def foreign_changes(self):
        self.write("foreign-staged.txt", "staged foreign\n")
        self.git("add", "--", "foreign-staged.txt")
        self.write("foreign-staged.txt", "unstaged foreign on staged path\n")
        self.write("foreign-worktree.txt", "foreign worktree\n")
        self.write("foreign-untracked.txt", "foreign untracked\n")

    def foreign_state(self):
        return (
            self.git("ls-files", "--stage", "-z", "--",
                     "foreign-staged.txt", "foreign-worktree.txt").stdout,
            tuple((self.repo / name).read_bytes() for name in (
                "foreign-staged.txt", "foreign-worktree.txt", "foreign-untracked.txt")),
        )

    def test_scoped_commit_and_additive_correction_preserve_foreign_state(self):
        self.foreign_changes()
        before = self.foreign_state()
        # Filename deliberately contains pathspec metacharacters.
        new = "task[1].txt"
        self.write(new, "new own content\n")
        self.write("task.txt", "own change\n")
        self.git("add", "--", "task.txt", new)
        self.assertEqual(self.git("diff", "--", "task.txt", new).stdout, b"")
        self.assertIn(b"own change", self.git("diff", "--cached", "--", "task.txt").stdout)
        self.git("commit", "--only", "-m", "feat: T02 scoped change", "--", "task.txt", new)
        first = self.git("rev-parse", "HEAD").stdout
        self.assertEqual(self.git("rev-parse", "HEAD^").stdout, self.parent)
        self.assertEqual(set(self.git("diff-tree", "--no-commit-id", "--name-only",
                                      "-r", "-z", "HEAD").stdout.split(b"\0")) - {b""},
                         {b"task.txt", new.encode()})
        self.assertEqual(self.foreign_state(), before)
        self.assertEqual(self.git("show", "HEAD:foreign-staged.txt").stdout, b"base\n")
        self.assertEqual(self.git("show", "HEAD:task.txt").stdout, b"own change\n")

        self.write("task.txt", "corrected own change\n")
        self.git("add", "--", "task.txt")
        self.git("commit", "--only", "-m", "fix: F01; Tasks: T02, T01", "--", "task.txt")
        self.assertEqual(self.git("rev-parse", "HEAD^").stdout, first)
        message = self.git("log", "-1", "--format=%B").stdout
        for reference in (b"F01", b"T02", b"T01"):
            self.assertIn(reference, message)
        self.assertEqual(self.git("rev-list", "--count", "HEAD").stdout.strip(), b"3")
        self.assertEqual(self.git("show", first.decode().strip() + ":task.txt").stdout,
                         b"own change\n")
        self.assertEqual(self.foreign_state(), before)
        self.assertEqual(self.git("diff-tree", "--no-commit-id", "--name-only",
                                  "-r", "-z", "HEAD").stdout, b"task.txt\0")

    def test_no_authorization_has_no_git_writes(self):
        self.foreign_changes()
        self.write("task.txt", "not authorized\n")
        index = (self.repo / ".git/index").read_bytes()
        before = self.foreign_state()
        # Deliberately no add/commit: the source contract owns the authorization gate.
        self.assertEqual(self.git("rev-parse", "HEAD").stdout, self.parent)
        self.assertEqual((self.repo / ".git/index").read_bytes(), index)
        self.assertEqual(self.foreign_state(), before)

    def test_native_empty_scoped_commit_fails_despite_foreign_staging(self):
        self.foreign_changes()
        before = self.foreign_state()
        result = self.git("commit", "--only", "-m", "no change", "--", "task.txt", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.git("rev-parse", "HEAD").stdout, self.parent)
        self.assertEqual(self.foreign_state(), before)

    def test_worktree_drift_is_visible_and_only_uses_worktree_not_index(self):
        self.write("task.txt", "checked content\n")
        self.git("add", "--", "task.txt")
        self.write("task.txt", "later content\n")
        self.assertNotEqual(self.git("diff", "--", "task.txt").stdout, b"")
        # Demonstrates why the documented drift STOP is necessary, not permitted.
        self.git("commit", "--only", "-m", "fixture: demonstrate Git semantics", "--", "task.txt")
        self.assertEqual(self.git("show", "HEAD:task.txt").stdout, b"later content\n")

    def test_environment_cannot_inherit_git_redirection(self):
        from unittest.mock import patch
        with patch.dict(os.environ, {
            "GIT_DIR": "/must-not-use", "GIT_WORK_TREE": "/must-not-use",
            "GIT_INDEX_FILE": "/must-not-use", "GIT_OBJECT_DIRECTORY": "/must-not-use",
            "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "core.hooksPath",
            "GIT_CONFIG_VALUE_0": "/must-not-use", "GIT_CONFIG_PARAMETERS": "bad",
            "GIT_AUTHOR_NAME": "foreign", "HOME": "/must-not-use",
        }):
            env = isolated_environment(self.repo.parent / "home")
        self.assertEqual(env, self.env)
        self.assertEqual(self.git("config", "--global", "--list").stdout, b"")
        self.assertEqual(self.git("config", "--system", "--list").stdout, b"")
        self.assertEqual(self.git("config", "--get", "commit.gpgSign").stdout.strip(), b"false")
        self.assertEqual(list((self.repo / ".git/hooks").glob("*")), [])


if __name__ == "__main__":
    unittest.main()
