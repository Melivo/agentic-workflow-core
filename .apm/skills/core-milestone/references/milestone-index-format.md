# Milestone-Indexformat

`core-milestone` besitzt `.agentic-workflow/goals/<goal-id>/index.yaml` mit `milestone-index/v1`. Der Index ist die einzige Auswahlquelle für Definitionsversionen und die aktuelle Etappe. Ein ausdrücklich als Arbeitsauftrag übergebener Handoff kann nach Originalprüfung genau eine bereits ausgewählte und bestätigte Folgeversion mit belegten Abhängigkeiten ausschließlich zur Planung aktivieren; Auswahl und Definition bleiben unverändert und die Planungsbefugnis wird nicht als persönliche Einzelgenehmigung ausgegeben. Erstplan-Drafts gehören nicht in `plan_paths`; erst nach Review, vollständiger Anzeige und belegter Deckung oder neuer ausdrücklicher Nutzerfreigabe wird dieselbe Datei Confirmed und verknüpft. Schreibreihenfolge und Konkurrenzsicherung bleiben bestehen. Er verknüpft Originalnachweise, ist aber weder Task-Scheduler noch Kopie von Runstatus, Findings oder Evidenz. Lade dieses Format für Auswahl, Abschlussverknüpfung und Wiederaufnahme. Die unveränderlichen Inhalte liegen im [Ziel](goal-format.md) und den [Definitionen](milestone-format.md).

## Vollständiges Beispiel

Das Beispiel referenziert genau die Definitionen `M01-v1` und `M02-v1` aus dem Definitionsformat. Die genannten Ergebnisdateien illustrieren die Beziehungen; erst ihre tatsächliche Prüfung erlaubt Abschluss oder aktuelle Folgearbeit. Beispiele sind keine realen Freigaben oder Prüfnachweise.

```yaml
schema: milestone-index/v1
goal_path: .agentic-workflow/goals/G01/goal.md
revision: 1
milestones:
  - id: M01
    version: 1
    definition_path: .agentic-workflow/goals/G01/milestones/M01-v1.yaml
    selected: true
    selection_approval: user-confirmed
    current: false
    plan_paths:
      - .agentic-workflow/plans/plan-G01-M01-v1-p01.md
    run_paths:
      - .agentic-workflow/runs/run-G01-M01-v1-p01-r01/state.yaml
    completion_refs:
      - version: 1
        definition_path: .agentic-workflow/goals/G01/milestones/M01-v1.yaml
        acceptance_ids: [MAC01]
        plan_path: .agentic-workflow/plans/plan-G01-M01-v1-p01.md
        run_path: .agentic-workflow/runs/run-G01-M01-v1-p01-r01/state.yaml
        review_path: .agentic-workflow/runs/run-G01-M01-v1-p01-r01/review.yaml
        evidence_paths:
          - .agentic-workflow/runs/run-G01-M01-v1-p01-r01/tasks/T01.yaml
  - id: M02
    version: 1
    definition_path: .agentic-workflow/goals/G01/milestones/M02-v1.yaml
    selected: true
    selection_approval: user-confirmed
    current: true
    current_approval: user-confirmed
    plan_paths: []
    run_paths: []
    completion_refs: []
goal_completion_refs: []
```

## Auswahl und Referenzintegrität

- Pflichtfelder sind `schema`, `goal_path`, positive ganzzahlige `revision`, `milestones` als nicht leere Liste und `goal_completion_refs` als Liste. Alle Pfade sind projektrelativ. Der Indexpfad und der Zielpfad müssen dieselbe projektweit eindeutige G-ID besitzen; die Zieldatei muss existieren und diese ID bestätigen.
- Jeder Eintrag besitzt `id`, positive ganzzahlige `version`, `definition_path`, boolesche `selected`/`current`, `selection_approval`, `plan_paths`, `run_paths` und `completion_refs`. Einträge sind nach `(id, version)` eindeutig. Name, Werte und tatsächlich gelesene Definition müssen übereinstimmen. Die M-ID ist innerhalb des Ziels eindeutig, mehrere historische Versionen derselben ID sind zulässig.
- Pro M-ID gibt es genau eine ausgewählte Version (`selected: true`); andere vorhandene Einträge bleiben historische Referenzen mit `selected: false` und `current: false`. Unreferenzierte Dateien oder die höchste Nummer sind keine automatische Auswahl. Soll eine Etappe entfallen, ist das eine ausdrückliche Etappengrenzen-/Abhängigkeitsentscheidung, kein heimliches Entfernen eines Eintrags.
- Höchstens ein Eintrag hat `current: true`; er muss ausgewählt sein. `current_approval` nimmt genau diese Werte an: `user-confirmed` belegt eine echte ausdrückliche Aktivierung oder Nutzerfreigabe. `handoff-planning` ist nur zulässig, wenn der aktuelle Nutzerauftrag einen exakt referenzierten Handoff ausdrücklich als Arbeitsauftrag übergibt und dessen Originalprüfung genau diese bereits ausgewählte und bestätigte ID-Version samt Abhängigkeiten belegt; es aktiviert ausschließlich die Planung, nicht die Ausführung. `goal-covered` bezeichnet ausschließlich die aus belegter Gesamtfreigabe abgeleitete Ausführungsdeckung derselben ID-Version nach bestandenem Qualitäts- und Deckungsreview. Nur `core-milestone` setzt ihn, ausschließlich als Ersatz für `handoff-planning`, und nur bei verknüpftem Confirmed-Plan in `plan_paths`. Ohne konkrete Originalbelege (Gesamtfreigabe in `goal.md`, Definition, Index, Review) ist `goal-covered` ungültig; er beweist keine Freigabe allein. Eine echte `user-confirmed`-Aktivierung wird nie in `goal-covered` umgeschrieben. Nach ausdrücklicher Freigabe des vollständigen Erstplans bei fehlender Deckung darf ausschließlich `core-milestone` bei derselben aktuellen ID-Version `current_approval` auf `user-confirmed` setzen und den Confirmed-Plan in `plan_paths` verknüpfen; `selected`, `selection_approval` und Definition bleiben unverändert. Kein aktueller Eintrag bedeutet keine aktive Etappe.
- `selection_approval` und `current_approval` dokumentieren bestätigte beziehungsweise eng begrenzte abgeleitete Aktivierung; ihre bloße Existenz beweist keine neue Freigabe. Die bestätigte schriftliche Fassung ist beim Wiedereinstieg zu prüfen. Handoff, Startprompt, Dateiname, Toolverfügbarkeit und Run-pass wählen keine Version und erteilen weder Ausführungs- noch weitere Etappenfreigabe.
- Aktuelle Arbeit setzt nachweisbar abgeschlossene Abhängigkeiten voraus. Jede gepinnte ID-Version der aktuellen Definition muss existieren und zur ausgewählten Version der betreffenden M-ID passen. Bei anderer Auswahl oder fehlenden Abschlussnachweisen stoppe; ändere die abhängige Definition nicht automatisch. Prüfe Zyklen, Selbstreferenzen, doppelte/fehlende Einträge und Dateipfad-/Inhaltswidersprüche vor jeder Auswahl.
- `plan_paths` enthält ausschließlich bestätigte Pläne für genau diese Definitionsversion in ihrer Ablösereihenfolge; der letzte ist maßgeblich. `run_paths` verweist auf deren originale state.yaml-Dateien. Resume und Review-Reparaturen behalten dieselbe Run-ID. Ein Ersatzplan erhöht p, ein eigenständiger neuer Run erhöht r gemäß Ziel-Format; ein Name beweist keine Bestätigung.
- Im Plan müssen Ziel, Index, ID, Version und Definitionspfad eindeutig gepinnt sein. Der Run verweist auf genau diesen Plan. Start/Resume prüft Auswahl und Planbindung neu; materielle Änderung bedeutet Planentscheidung, nicht Änderung des bestätigten Plans.
- Zusätzliche Felder für duplizierte Task-/Runzustände, Findings, kopierte Checkausgaben oder Ereignisjournale sind nicht zulässig. Laufblocker werden aus Originalruns gelesen. Übersichtszustände sind aus Auswahl und aktuell gültigen Nachweisen abgeleitet, nicht zusätzlich gespeichert.

## Neustart, Resume und ID-Abhängigkeiten

Ein ausdrücklicher Startauftrag für eine benannte M-ID löst für dasselbe Ziel die höchste vorhandene Definitionsversion neu auf. Prüfe alle Definitionsdateien dieser ID numerisch nach positiver Ganzzahl, nicht lexikografisch; Definitionen anderer Ziele zählen nicht. Ein veralteter Indexeintrag verhindert diesen Neustart nicht. Die höchste Version muss vollständig gültig sein und zum Ziel gehören; ist sie ungültig, stoppt der Start ohne Rückfall auf eine niedrigere Version. Eine Dateinamenskonvention oder ein Freigabefeld allein belegt weder die Bestätigung des Inhalts noch den Nutzerauftrag zu seiner Anlage. Für Resume gilt das Gegenteil der Neuauflösung: Der bestehende Plan und Run bleiben exakt gebunden; eine neuere Definitionsversion wechselt den laufenden Run nicht.

Bei einer neu angelegten ID-Abhängigkeit wird zum Start die höchste gültige Version im selben Ziel ermittelt und exakt gegen ihren Abschlussnachweis geprüft. Der gestartete Plan pinnt diese Versionsnummer und den Definitionspfad. Ein Abschluss nur einer älteren Version genügt nicht. Bereits bestätigte feste Versionsverweise bleiben unverändert und werden nicht dynamisch aufgelöst.

Konkrete Fälle:
- Index M02-v1, gültige M02-v2, neuer Start: M02-v2 ohne Auswahlfrage.
- Offener Run M02-v1, vorhandene M02-v2: Wiederaufnahme von M02-v1.
- Höchste Fassung M02-v2 ungültig: Stopp ohne Rückfall auf M02-v1.
- M02-v9 und M02-v10 im selben Ziel, M02-v11 in fremdem Ziel: M02-v10.
- Nur selbst gesetztes Freigabefeld ohne Nutzerauftrag zur Definitionsanlage: kein Start.
- ID-Abhängigkeit M02, alte Indexauswahl v1, M02-v2 abgeschlossen: Start mit Bindung an M02-v2.
- ID-Abhängigkeit M02, nur M02-v1 abgeschlossen: kein Start bei höchster M02-v2.

## Abschluss- und Gesamtzielnachweise

`completion_refs` gehört zur ID-Version seines Eintrags. Jeder Verweis pinnt `version`, `definition_path`, nicht leere `acceptance_ids` sowie exakte `plan_path`, `run_path`, `review_path` und nicht leere `evidence_paths`. Alle Kriterien müssen zur gepinnten Definition gehören; gemeinsam müssen gültige Abschlussverweise deren sämtliche Kriterien abdecken. Originalplan, Run, Review und Task-/Checkevidenz müssen nachweisbar zusammengehören und erhalten bleiben.

Ein Run-Abschluss mit aktuellem Review-pass genügt nur, wenn auch über den Taskgraphen hinausgehende Milestone-Kriterien belegt sind. Prüfe Originalstatus, Akzeptanz-/Checkevidenz und relevante Repositorydrift; vorhandene Pfade oder eine alte Erfolgsmeldung allein genügen nicht. Fehlende Abdeckung geht zur Planentscheidung, statt Kriterien zu verkleinern. Fehlt eine erforderliche Datei, melde „Abschluss nicht verifizierbar“. Nach verifiziertem Etappenabschluss wird `current` auf false gesetzt; eine Folgeversion bleibt vorgeschlagen, bis sie ausdrücklich ausgewählt ist. Ein ausdrücklich als Arbeitsauftrag übergebener und originalgeprüfter Handoff darf eine bereits ausgewählte und bestätigte Folgeversion ausschließlich zur Planung als aktuell aktivieren, nicht zur Ausführung.

Für eine neue Definition gilt: Abschlussnachweise werden nicht automatisch übernommen. Historische Verweise bleiben am früheren Eintrag erhalten. Wiederverwendung erfordert eine ausdrückliche Prüfung gegen sämtliche betroffenen neuen Kriterien und Abhängigkeiten auf aktuellem Stand. Ein neuer Abschlussverweis pinnt dann die neue Definition, die Originalnachweise und zusätzlich `revalidation_path` auf die vorhandene schriftliche Task-/Checkevidenz dieser Prüfung. Er deklariert keine Zugehörigkeit des alten Plans zu einer neuen Version; diese Ausnahme ist nur mit belegtem Versionsvergleich und der neuen Abnahme zulässig. Ohne passenden Prüfscope oder belegte Abdeckung bleibt der Ersatzabschluss unverifiziert. Es entsteht kein separates Pflichtdossier.

`goal_completion_refs` ist zunächst leer. Bei Gesamterfolg verknüpft core-milestone hier `acceptance_ids` aus goal_acceptance, `goal_path` und nicht leere `evidence_paths` auf aktuelle Originalprüfungen oder den hier belegten versionsgebundenen Etappenabschluss. Erweitere keine unveränderliche Zieldatei. Alle ausgewählten Etappen und alle Gesamtzielkriterien müssen belegt erfüllt sein; historische Abschlüsse abgelöster Versionen genügen nicht automatisch. Gesamtprüflücken werden gemeldet, nicht als Gesamterfolg umgedeutet.

## Bestätigter Versionswechsel

Eine Ersatzdefinition und ihre Versionsauswahl benötigen ausdrückliche Bestätigung. Prüfe die Auswirkung auf Gesamtziel, aktuelle Arbeit, Kriterien und abhängige Etappen; ein Zielwechsel benötigt ein Nachfolgeziel, keine Änderung von goal.md. Schreibe und prüfe die bestätigte Ersatzdefinition an einem freien Pfad. Erst anschließend füge ihren Eintrag mit leeren Plan-/Run-/Abschlusslisten hinzu und ändere die ausdrücklich bestätigte Auswahl. Historische Einträge und ihre Originalnachweise bleiben erhalten.

Bei laufendem Run zuerst einen sicheren Haltepunkt durch Execute herstellen. Auswahl oder Definition dürfen keine laufende Mutation umdeuten. Ein versionsgebundener alter Plan kann nicht unter der neuen Auswahl fortgesetzt werden; bestehende Run-/Review-Artefakte werden nicht umgeschrieben. Route erforderliche Ersatzplanung zum Eigentümer. Betroffene Folgeetappen mit alten Abhängigkeiten bleiben blockiert, bis passende Ersatzdefinitionen bestätigt sind. Keine pauschale Invalidierung unabhängiger historischer Evidenz und keine automatische Folgefreigabe.

## Schreibreihenfolge, Konkurrenz und Wiederaufnahme

1. Lade vor jeder Mutation Ziel, Definitionsversionen und Index neu. Prüfe exakte IDs/Pfade, vorhandene Bestätigungen und den versionsgebundenen Abhängigkeitsgraphen; fehlende/widersprüchliche Eingaben blockieren.
2. Notiere die geprüfte Ausgangsfassung des Index einschließlich revision und Inhaltsvergleich. Ein Zähler allein erkennt keine fremden Änderungen; prüfe auch den Inhalt und nutze eine bedingte atomare Schreiboperation gegen diese Ausgangsfassung. Kann die verwendete Operation diesen Schutz nicht gewährleisten, stoppe statt Konkurrenzsicherheit zu behaupten. Diese Operation ist ausschließlich [`scripts/write_index.py`](../scripts/write_index.py) für jede Indexmutation, auch Neuanlage, Auswahl, Aktivierung, Plan-/Run-Bindung und Abschluss: `snapshot` liefert den SHA-256 der vollständigen Ausgangsbytes, `write` liest die neuen Bytes von stdin und verlangt `--expected-sha256` oder bei Neuanlage `--expect-absent`. Unter einer stabilen, nie gelöschten Sperrdatei je exaktem Index vergleicht er, prüft per Zeilenmuster nur die Metadaten `schema` und `revision` +1 (Neuanlage 1) und ersetzt atomar aus demselben Verzeichnis. Er gilt nur auf Linux mit lokalem ext2/3/4-, XFS-, Btrfs-, tmpfs- oder F2FS-Dateisystem und schützt nur gegen Schreiber desselben Wegs. Symlinks, Hardlinks, Pfadaliase, fremde Plattformen oder Dateisysteme, belegte Sperre (begrenzte Wartezeit) und Abweichung brechen ohne Schreiben ab; Exitcode 3 heißt neu lesen, 6 unklares Ergebnis. Er validiert kein vollständiges YAML; Form- und Referenzprüfung nach diesem Format erfolgt vorher durch Core. Abweichende Schreibweisen der Metadaten, etwa gequotet oder mehrfach, lehnt er ohne Schreiben ab. Alte und neue Indexbytes über 1 MiB lehnt er bei `snapshot` und `write` ohne Hash und ohne Trunkierung ab. Kein direktes Editieren und kein generischer Rückfall.
3. Schreibe ausschließlich bestätigte neue Ziele/Definitionen an freie Pfade mit Nicht-Überschreiben-Guard. Prüfe Inhalte, Namensbezüge und alle benötigten Referenzen, bevor der Index sie auswählt.
4. Aktualisiere den Index zuletzt, atomar und nur bei unveränderter geprüfter Ausgangsfassung; erhöhe revision um eins. Bearbeite nur bestätigte Auswahl/Freigabe oder belegte Referenzverknüpfungen. Eine Nachweisaktualisierung autorisiert keine neue Etappe.
5. Bei Schreib-/Prüffehler stoppe. Bereits geschriebene neue Dateien bleiben unreferenzierte Teilresultate, keine freigegebene Version. Nicht automatisch auswählen, löschen, umbenennen oder fremde Änderungen zurückrollen. Bei unklarem Index-Schreibergebnis zuerst neu lesen, niemals blind erneut schreiben.
6. Eine spätere autorisierte Wiederaufnahme liest die wirklichen Dateien neu und vergleicht sie mit dem bestätigten Inhalt. Nur passende bestätigte Teilresultate dürfen nach erneuter Prüfung verknüpft werden. Bei konkurrierender Änderung oder Kollision benenne die exakten Dateien und benötigte Entscheidung; fehlende Inhalte werden nicht aus Chat oder Memories rekonstruiert.

Solange Ziel oder spätere Übergaben auf Referenzen angewiesen sind, bleiben Zieldatei, historische Definitionen, Designquellen und Originalnachweise erhalten. Ein separates Handoff ist ein Wegweiser, keine neue Index- oder Freigabequelle. Legacy milestone/v1 wird gemäß Definitionsformat ausschließlich gelesen; keine automatische Migration oder Vermischung.
