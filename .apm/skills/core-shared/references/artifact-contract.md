# Artefaktvertrag

Repositorydateien übertragen den Workflowkontext. Dieses Dokument definiert Eigentum und Mindestformate; es ist selbst weder Laufzustand noch Eventhistorie.

## Kanonische Pfade und Eigentümer

| Information | Kanonische Source of Truth | Eigentümer |
| --- | --- | --- |
| Historische Designreferenz, keine aktuelle Quelle | `DESIGN.md` | keiner; geltende Regeln stehen in diesen Verträgen und den Skills |
| Gesamtziel und gemeinsame bestätigte Entscheidungen | `.agentic-workflow/goals/<goal-id>/goal.md` mit `goal/v1` | `core-milestone` |
| Unveränderliche Etappendefinition und Version | `.agentic-workflow/goals/<goal-id>/milestones/<milestone-id>-v<version>.yaml` mit `milestone-definition/v1` | `core-milestone` |
| Versionsauswahl, aktuelle Etappe und Nachweisreferenzen | `.agentic-workflow/goals/<goal-id>/index.yaml` mit `milestone-index/v1` | `core-milestone` |
| Ziel, Scope und Taskgraph | `.agentic-workflow/plans/<plan-name>.md` mit `plan/v1`; ein Erstplan einer Etappe mit Gesamtfreigabe, aus einem Handoff oder aus einem ausdrücklich belegten Startauftrag darf dort bis zur Bestätigung einmalig als `Draft` stehen | `core-plan` |
| unveränderliche Auftragsgrundlage eines Direktlaufs | `.agentic-workflow/runs/<run-id>/request.md` | `core-execute` |
| aktueller Resume-Zustand | `.agentic-workflow/runs/<run-id>/state.yaml` | `core-execute` |
| Task- und Checkevidenz | neue Versuche: `.agentic-workflow/runs/<run-id>/tasks/<task-id>/attempt-<nn>.yaml` mit `task-result/v1`; bestehende `.agentic-workflow/runs/<run-id>/tasks/<task-id>.yaml` bleiben lesbarer Legacy-Pfad | `core-execute` persistiert die Ergebnisse read-only Agenten; ein ausdrücklich schreibender Agent darf ausschließlich seine Ergebnisdatei gemäß Taskresultatausnahme ändern |
| Kontext für Review oder Resume | `.agentic-workflow/runs/<run-id>/handoff.md` | `core-execute` |
| Urteil und Findings | `.agentic-workflow/runs/<run-id>/review.yaml` mit `review/v1` | `core-review` |
| Produktstand | Repository und aktueller Git-Diff | Repository |

Der bestätigte Plan bleibt unverändert. Direktläufe schreiben keinen Plan und führen keinen fingierten `Confirmed`-/`plan/v1`-Status. `request.md` hält den Originalauftrag und die ausdrückliche Freigabe, Ziel/Nichtziele, erlaubte Pfade, genau einen verantwortlichen registrierten Fachagenten, Akzeptanz und Checks unveränderlich fest. `state.yaml` enthält nur den aktuellen Resume-Zustand, keine Eventhistorie. `handoff.md` wird ersetzt statt angehängt. Honcho und Tool-Memories sind keine Sources of Truth. Ziel, Definition, Index, bestätigter Plan, Runzustand, Taskversuche und Review bleiben getrennte Artefakte mit den unten ausgewiesenen Eigentümern; Task-/Reviewstatus wird nicht in Ziel oder Definition kopiert. Einfache Vorhaben ohne Etappenstruktur benötigen weder Ziel noch Index.

Für eine Etappenplanung sind die kanonischen Formate [goal/v1](../../core-milestone/references/goal-format.md), [milestone-definition/v1](../../core-milestone/references/milestone-format.md) und [milestone-index/v1](../../core-milestone/references/milestone-index-format.md). Diese Quellen sind maßgeblich; dieser Vertrag fasst Eigentum und Workflowbezüge zusammen. `milestone/v1` ist nur Legacy-Leseformat. Bei einem neuen ID-Abhängigkeitsbezug pinnt der Plan die beim Start aufgelöste höchste gültige Version im selben Ziel samt Definitionspfad und aktuellem Abschlussnachweis; bestehende feste Verweise bleiben unverändert. Resume behält Plan- und Runbindung. Den Nachweis der vorbestätigten [Entwurfsprüfung](workflow-contract.md#entwurfsprüfung-für-ziel-und-etappen) hält `core-milestone` in der bestehenden Zielprosa von `goal.md` fest, ohne YAML-Feld oder zweite Logdatei.

## `plan/v1`

Der bestätigte Plan ist ein Markdown-Dokument mit genau einem eingebetteten, validierbaren Taskgraphen. Sein Kernformat bleibt:

```yaml
schema: plan/v1
status: Confirmed
tasks:
  - id: T01
    title: Ergebnisorientierter Titel
    agent: backend-engineer
    task: Selbstständiger Auftrag für einen frischen Kontext
    context_paths: [src/example/, tests/example/]
    scope: [src/example/, tests/example/]
    dependencies: []
    required_mcps: [gortex]
    optional_mcps: [context7]
    acceptance:
      - id: AC01
        description: Beobachtbares Ergebnis
    checks:
      - id: CK01
        covers: [AC01]
        command: ["pytest", "tests/example/test_api.py"]
        cwd: "."
        pass: "Exitcode 0 und erwartete fachliche Beobachtung"
```

Jeder Task hat genau einen registrierten Agenten. `context_paths` und `scope` bleiben getrennt; leeres `scope` bedeutet read-only. Abhängigkeiten sind der einzige Ordnungsmechanismus. Jedes Akzeptanzkriterium wird durch mindestens einen Check gedeckt. Materielle Unsicherheit verhindert `Confirmed`. Task-Kriterium-Zuordnung und der Abschnitt `## Planreview` stehen im Markdowntext um den Graphen; das Kernformat erhält dafür keine Felder, und ein Planreview erzeugt weder Run noch `review/v1` ([Planreview](workflow-contract.md#planreview)). Nur der Erstplan einer Etappe mit Gesamtfreigabe, aus einem Handoff oder aus einem ausdrücklich belegten Startauftrag darf nach statischer Validierung vor dem unabhängigen Qualitäts- und Deckungsreview als Draft am einen vorgesehenen Pfad geschrieben werden; der Startauftrag muss durch Originalauftrag und gültige Etappendefinition belegt sein, ein Handoff als Kontext allein genügt nicht. `core-plan` besitzt die Datei und `core-review` schreibt keine. Draft ist nicht ausführbar, kein bestätigter Plan und nicht in `plan_paths`. Nach unabhängigem Qualitäts- und Deckungsreview sowie vollständiger tatsächlicher Anzeige wird dieselbe Datei Confirmed, wenn der Originalauftrag oder eine andere gültige Freigabe die Planwirkung deckt; fehlt der Originalauftrag, die Deckung oder ist eine Wirkung ungedeckt, bleibt sie Draft bis zur ausdrücklichen Nutzerfreigabe. `Confirmed` bedeutet ausführbar nur mit belegter Freigabequelle (persönliche Einzelbestätigung, Gesamtdeckung oder ausdrücklich belegter Startauftrag); der Statuswert allein beweist keine Freigabe. Danach verknüpft ausschließlich `core-milestone` die Datei in `plan_paths` und aktualisiert `current_approval` gemäß Indexformat. Technische Ersatzplanung und reguläre Pläne ohne Etappenbindung bleiben unberührt.

## Runzustand

`.agentic-workflow/runs/<run-id>/state.yaml` darf nur die für Wiederaufnahme erforderliche aktuelle Sicht enthalten: `run_id`, `mode` (`plan` oder `direct`), den exakt passenden Eingang (`plan_path` oder `request_path`, nicht beide), aktuellen Laufzustand, integrierte beziehungsweise ausführbare Task-IDs und die rein deskriptive Anzahl bereits verwendeter automatischer Review-Reparaturrunden; sie wird nicht operativ als Limit ausgewertet. Planruns referenzieren `plan_path`; Direktläufe referenzieren `request_path` und kein `plan_path`. Bestehende Runs mit `plan_path` bleiben als Planmodus lesbar. Es dupliziert weder Taskevidenz noch Findings oder Planinhalt und führt kein Ereignisjournal.

## Direktauftrag und Runreferenzen

`request.md` ist kein neues Plan-/Statusschema, sondern die unveränderliche, knappe Auftragsgrundlage für einen Direktlauf. Sie enthält den wörtlichen Originalauftrag und die explizite Freigabe, Ziel/Nichtziele, exakte erlaubte Pfade, genau einen verantwortlichen registrierten Fachagenten, beobachtbare Akzeptanzkriterien und exakte Checks. Resume und Umsetzungsreview lesen genau `request_path`; fehlende Eingaben werden weder erraten noch aus Chat/Memories ersetzt. `task-result/v1` und `review/v1` bleiben unverändert; sie belegen Ergebnis und unabhängiges Review in beiden Modi.

## `task-result/v1`

```yaml
schema: task-result/v1
task_id: T01
attempt: 1
status: completed | partial | blocked | failed
changed_paths: []
acceptance:
  - id: AC01
    status: pass | fail | not_checked
    evidence: konkrete Beobachtung oder Artefaktpfad
checks:
  - id: CK01
    status: pass | fail | blocked
    command: ["pytest", "tests/example/test_api.py"]
    cwd: "."
    exit_code: 0
    evidence: kurze relevante Ausgabe
limitations: []
```

`task_id` bleibt ein Pflichtfeld. Im Direktmodus verwendet das einzelne requestgebundene Ausführungsstück darin den Wert `direct`; die vorhandene Pflichtfeldsemantik von `task-result/v1` bleibt unverändert, und der Eintrag erzeugt weder Plan-Taskgraph noch Schemafelder. `changed_paths` entspricht den tatsächlichen Änderungen im Repository, einschließlich dort angelegter Helper. Private, temporäre oder extern ausgeführte Helper und ihre Wirkungen außerhalb des Repositorys stehen mit Zweck, exakten freigegebenen Pfaden und Existenz- oder Änderungsnachweis in der vorhandenen `acceptance[].evidence`, `checks[].evidence` und `limitations`; ohne Secretinhalte, ohne globale Dateisysteminventur und ohne neues Feld. Dort steht auch der kurze [Zielabgleich](workflow-contract.md#zielbindung-und-funktionaler-scope). Bei Reparaturfortschritt belegen diese vorhandenen Evidenzfelder den überprüfbaren Vorher-/Nachher-Vergleich, das verbesserte konkrete Abnahmekriterium oder die geklärte tragende Annahme und die reproduzierbare Beobachtung; eine bloß geänderte Fehlermeldung oder unbelegte Behauptung genügt nicht. Ein Exitcode ersetzt keine fachliche Beobachtung. Fehlende aktuelle Pflichtcheckevidenz führt zu `partial` oder `blocked`. `core-execute` persistiert die Rückgabe eines read-only Agenten in dessen Taskresultat; der Agent selbst erhält dadurch keine Schreibrechte an Produkt- oder Runartefakten. Ist der zugewiesene Agent ausdrücklich für Änderungen vorgesehen, darf er als eng begrenzte Ausnahme nur genau seine eigene Ergebnisdatei schreiben, nicht Plan, Runstatus, Handoff oder Review.

Für Helper- und Wirkungsnachweise bedeutet „ohne Secretinhalte“: Verwende Pfade und Metadaten statt Inhalte geheimnistragender Dateien. Falls Struktur nötig ist, redigiere sie lokal vor jeder Toolausgabe. Secretwerte gelangen weder in Toolargumente noch in Tooloutput, Evidenz oder Dispatch; nachträgliches Redigieren eines bereits ausgegebenen Inhalts genügt nicht.

Ein neuer Versuch wird als neue, unveränderliche Datei unter `tasks/<task-id>/attempt-<nn>.yaml` abgelegt (`nn` mindestens zweistellig, fortlaufend und innerhalb dieses Runs/Tasks eindeutig). Frühere Versuche bleiben erhalten; ein Retry darf sie nicht überschreiben oder umdeuten. `attempt` im `task-result/v1` beschreibt dieselbe fortlaufende Kennung. Bestehende `tasks/<task-id>.yaml` werden als Legacy-Ergebnis weiter gelesen; es gibt keine automatische Umbenennung oder Migration. Fehlende, doppelte oder widersprüchliche Versuchsbezüge blockieren Wiederverwendung.

## Entscheidungen und Installationsbelege

Wesentliche Runentscheidungen stehen mit Entscheidung, Grund und exaktem
Originalbezug in `acceptance[].evidence`, `checks[].evidence` oder
`limitations` des zuständigen Taskversuchs. Bestätigte Ziel-/Planentscheidungen
bleiben bei ihrem bisherigen Eigentümer; der Task verweist auf diese Originale.
Es entsteht weder ein neues Journal noch ein zusätzliches Schemafeld.

Tatsächliche Installationen werden in denselben Evidenzfeldern mit Zeitpunkt,
Werkzeug/Version, Zweck, Umgebung, Ergebnis und Originalprüfbezug belegt,
soweit beobachtet. Fehlende Metadaten werden als Prüflücke benannt, nicht
erraten. Geplante, hypothetische oder nicht ausgeführte Installationsschritte
bleiben ausdrücklich `nicht ausgeführt`; sie sind kein Installationsnachweis.
Ein Testfall oder eine Installationsfreigabe beweist keine reale Installation.
Das Run-Handoff verweist auf die fortsetzungsrelevanten Entscheidungs- und
Installationsoriginale samt offenen Grenzen, statt sie als Zweitprotokoll
abzuschreiben. Eigentum und Formate von Run, Taskresultat und Review bleiben
unverändert.

## Handoff

Das Handoff verwendet [`../assets/handoff.md`](../assets/handoff.md). Bei Etappenplanung referenziert es zusätzlich exakte Ziel-, Index- und Definitionspfade samt Ziel-ID, Milestone-ID und Versionsnummer. Es referenziert Plan, Run, Repositorystand, Taskresultate, Prüfevidenz und Einschränkungen, kopiert aber keinen konkurrierenden Status. Empfänger laden die referenzierten Artefakte und den aktuellen Repositorystand in frischem Kontext. Veraltete Pfade/Versionen, widersprüchliche IDs oder ein nicht zur Definition gebundener Plan blockieren; Dateinamen und neueste Version ersetzen weder Auswahl noch Bestätigung.

## `review/v1`

Das Umsetzungsreview verwendet [`../assets/review-finding.yaml`](../assets/review-finding.yaml). Ein Finding enthält reproduzierbare Evidenz, Owner, Ort, Auswirkung, erwartete Behebung und Wiederprüfung. `task_id` wird gesetzt, wenn eine eindeutige Zuordnung möglich ist; ein Querschnittsfinding erhält mindestens einen klaren `owner` und Bereich. Ein Bloat-Finding nutzt dieselben Felder: `expected_resolution` nennt den kleinsten sicheren Rückbau, `verification` die danach weiterhin erfüllten Originalkriterien.

Die Schweregrade bleiben `blocking | high | medium | low`; ein CRITICAL-Befund wird als `blocking` abgebildet, HIGH bleibt `high`. Materielle Änderungen an Ziel, Scope, Architektur oder Akzeptanz werden an `core-plan` zurückgegeben und nicht durch zusätzliche Schemafelder verschleiert.

## Git-Belege im bestehenden Run

Startmanifest vor Produktmutation und letzter belegter Run-Stand liegen als
Checkevidenz im Runordner, ohne Dateiinhalte oder neuen Workflowstatus.
Das Handoff referenziert beide Originale und den SHA-256-Dateihash des geprüften
Manifests. Die Felder und CLI von `git_work_state.py` besitzt der
Shared-Guide `../AGENTS.md`.
Ein gleichwertiger Read-only-Nachweis bleibt zulässig.

Das Umsetzungsreview pinnt genau diesen Dateihash als eindeutigen Kommentar
`# git-work-state-sha256: <64 hex digits>` in `review.yaml`.
`review/v1` und Vorlage bleiben unverändert. Fehlender oder widersprüchlicher
Pin bedeutet kein aktuelles Pass; alte Reviews ohne Pin bleiben historisch.

## Aufbewahrung und Integrität

Bestätigte Ziel-, Definitions- und Planfassungen bleiben unverändert; eine geänderte Zielsetzung benötigt ein bestätigtes Nachfolgeziel, eine geänderte Etappendefinition eine bestätigte neue Version und Auswahl. Bestehende bestätigte Ziele, Definitionen, Pläne und Runs bleiben lesbar; historische Inhalts- oder Schreibbestätigungen erzeugen keine rückwirkende Gesamtvollmacht. Fehlt einer bestätigten Fassung ein belegter Ausführungsrahmen, wird er einmal ausdrücklich geklärt und als bestätigte Nachfolgefassung unter diesen Regeln festgehalten; eine Massenmigration oder Freigabefiktion findet nicht statt. Bereits bestehende konkrete Ausführungsaufträge bleiben nach ihren bisherigen Regeln gültig. Dateiname, IDs und exakte Pfade müssen übereinstimmen: G-ID ist projektweit eindeutig; M-ID ist innerhalb des Ziels eindeutig; Versionsnummer ist positive Ganzzahl; Plan `pNN` und Run `rNN` haben mindestens zwei Stellen. Namensschema: `plan-G01-M02-v1-p01.md` und `run-G01-M02-v1-p01-r01/`. Kollidierende Namen, Pfad-/Inhaltswidersprüche, Wiederverwendung belegter Nummern oder doppelte ID-Versionen blockieren; Namen beweisen keine Freigabe. Resume und Review-Reparaturen behalten die Run-ID; ein eigenständiger neuer Lauf erhöht `r`, ein Ersatzplan erhöht `p`.

Run-Artefakte sind normalerweise gitignoriert. Bewahre Ziel, ausgewählte und referenzierte Definitionsversionen, Index, bestätigte Pläne, state.yaml, Taskversuche, Review und verknüpfte Originalprüfevidenz so lange auf, wie Ziel oder spätere Übergaben auf sie angewiesen sind; referenzabhängige Artefakte sind zu erhalten und aufzubewahren und werden nicht pauschal nach Runabschluss gelöscht. Veraltete, nicht mehr referenzierte Artefakte dürfen nur nach Prüfung ihrer Referenzen behandelt werden. Artefakte enthalten keine Secrets und werden vor Wiederverwendung gegen Repositorydrift geprüft. Der vollständige Legacy-Einstieg `milestone/v1` ist lesbar, ohne Migration oder Vermischung mit getrennten Formaten.
