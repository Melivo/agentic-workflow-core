"""Offline provenance contracts and illustrative cases; never installs tools."""
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
ARTIFACT = ".apm/skills/core-shared/references/artifact-contract.md"
HANDOFF = ".apm/skills/core-shared/assets/handoff.md"
AUTOMATION = ".apm/skills/core-devops/references/development-automation.md"
M02_ENTRY = ".apm/skills/core-milestone/scripts/write_index.py"
GIT_GUIDE = "core/.apm/skills/core-devops/references/git-operations.md"

# Exact canonical clauses, not an agent runner or an installation receipt API.
CLAUSES = {
    ARTIFACT: (
        "Wesentliche Runentscheidungen stehen mit Entscheidung, Grund und exaktem Originalbezug",
        "in `acceptance[].evidence`, `checks[].evidence` oder `limitations` des zuständigen Taskversuchs.",
        "Bestätigte Ziel-/Planentscheidungen bleiben bei ihrem bisherigen Eigentümer;",
        "Es entsteht weder ein neues Journal noch ein zusätzliches Schemafeld.",
        "Tatsächliche Installationen werden in denselben Evidenzfeldern mit Zeitpunkt, Werkzeug/Version, Zweck, Umgebung, Ergebnis und Originalprüfbezug belegt, soweit beobachtet.",
        "Fehlende Metadaten werden als Prüflücke benannt, nicht erraten.",
        "Geplante, hypothetische oder nicht ausgeführte Installationsschritte bleiben ausdrücklich `nicht ausgeführt`; sie sind kein Installationsnachweis.",
        "Ein Testfall oder eine Installationsfreigabe beweist keine reale Installation.",
        "Das Run-Handoff verweist auf die fortsetzungsrelevanten Entscheidungs- und Installationsoriginale samt offenen Grenzen, statt sie als Zweitprotokoll abzuschreiben.",
        "Eigentum und Formate von Run, Taskresultat und Review bleiben unverändert.",
    ),
    HANDOFF: (
        "Entscheidungen: `<exakte Taskversuchs-/Ziel-/Planreferenz mit Grund und Originalbezug; nur fortsetzungsrelevant>`",
        "Installationen: `<Originalprüfbezug im Taskversuch mit Zeitpunkt, Werkzeug/Version, Zweck, Umgebung und Ergebnis soweit belegt; sonst nicht ausgeführt oder konkrete Prüflücke>`",
    ),
    AUTOMATION: (
        "[Artefaktvertrag](../../core-shared/references/artifact-contract.md#entscheidungen-und-installationsbelege)",
        "im bestehenden Taskversuch; das Handoff verweist auf fortsetzungsrelevante Originale.",
        "Keine separate Installationshistorie und kein neues Schema.",
        "Erfasse nur beobachtete Metadaten und benenne fehlende Belege.",
        "ausgeführte Schritte bleiben `nicht ausgeführt`, auch bei erteilter Freigabe oder bestandener synthetischer Fallprüfung.",
        "Dieser Nachweisvertrag autorisiert keine Installation oder Erweiterung des Schreibscopes.",
    ),
}


def check_sources(sources):
    for path, clauses in CLAUSES.items():
        text = " ".join(sources[path].split())
        for clause in clauses:
            if clause not in text:
                raise AssertionError(path + ": missing provenance clause: " + clause)


class SourceContracts(unittest.TestCase):
    def setUp(self):
        self.sources = {path: (ROOT / path).read_text() for path in CLAUSES}

    def test_canonical_sources_positive(self):
        check_sources(self.sources)

    def test_each_removed_clause_negative(self):
        for path, clauses in CLAUSES.items():
            normalized = " ".join(self.sources[path].split())
            for clause in clauses:
                with self.subTest(path=path, clause=clause):
                    self.assertEqual(normalized.count(clause), 1)
                    changed = dict(self.sources, **{path: normalized.replace(clause, "", 1)})
                    with self.assertRaisesRegex(AssertionError, "missing provenance clause"):
                        check_sources(changed)


class IllustrativeCases(unittest.TestCase):
    """Required information only: synthetic fixtures do not prove agent behavior."""

    def test_decision_original_and_handoff_positive(self):
        decision = {
            "decision": "Use the existing task evidence, not a second journal",
            "reason": "Keep ownership and source references unambiguous",
            "original": "plan.md#task-T03",
        }
        task = {"acceptance": [{"evidence": decision}], "limitations": []}
        handoff = {"decision_ref": "tasks/T03/attempt-01.yaml"}
        self.assertEqual(task["acceptance"][0]["evidence"]["original"], "plan.md#task-T03")
        self.assertEqual(handoff["decision_ref"], "tasks/T03/attempt-01.yaml")
        for key in decision:
            with self.subTest(missing=key):
                incomplete = dict(decision)
                incomplete.pop(key)
                self.assertFalse(all(incomplete.get(k) for k in decision))

    def test_synthetic_installation_metadata_positive_and_missing_negative(self):
        # Explicitly synthetic; no subprocess, package manager or installation.
        example = {
            "time": "2026-01-01T12:00:00Z", "tool_version": "example-tool 1.0",
            "purpose": "synthetic fixture", "environment": "fictional disposable host",
            "result": "success in example only", "original": "checks/example-output.txt",
        }
        self.assertTrue(all(example.values()))
        for key in example:
            with self.subTest(missing=key):
                incomplete = dict(example)
                incomplete.pop(key)
                self.assertFalse(all(incomplete.get(k) for k in example))

    def test_unexecuted_and_authorized_are_not_installation_evidence(self):
        for kind in ("planned", "hypothetical", "authorized", "synthetic"):
            with self.subTest(kind=kind):
                case = {"kind": kind, "status": "nicht ausgeführt", "receipt": None}
                self.assertEqual(case["status"], "nicht ausgeführt")
                self.assertIsNone(case["receipt"])


class SnapshotLinks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location(
            "provenance_habit_checks", ROOT / "scripts/check_habit_feedback.py")
        cls.producer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.producer)

    def sources(self):
        return {"core/" + name: (ROOT / name).read_bytes()
                for name in self.producer.CORE_FILES}

    def test_full_link_set_requires_recorded_m02_target(self):
        files = self.sources()
        self.assertEqual(self.producer.CORE_FILES.count(M02_ENTRY), 1)
        self.producer.check_links(files)
        del files["core/" + M02_ENTRY]
        with self.assertRaisesRegex(
                self.producer.CheckError,
                r"unresolved Core snapshot link: .*milestone-index-format.md -> ../scripts/write_index.py"):
            self.producer.check_links(files)

    def test_new_git_helper_link_is_rejected(self):
        files = self.sources()
        self.producer.check_links(files)
        files[GIT_GUIDE] += b"\n[Injected helper](../../core-shared/scripts/git_work_state.py)\n"
        with self.assertRaisesRegex(
                self.producer.CheckError,
                r"unresolved Core snapshot link: core/.*git-operations.md -> ../../core-shared/scripts/git_work_state.py"):
            self.producer.check_links(files)


if __name__ == "__main__":
    unittest.main()
