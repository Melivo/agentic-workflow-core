# Vertrags- und Integrationstests

## Purpose

Workflowverträge, Portabilität, Sicherheit sowie Paket- und Integrationsgrenzen
mit den vorhandenen Regressionstests prüfen.

## Ownership

Dieser Bereich besitzt Tests und Szenariodaten. Produktionsverträge bleiben
unter [.apm/skills/](../.apm/skills/AGENTS.md), Prüf- und Paketwerkzeuge unter
[scripts/](../scripts/AGENTS.md). Die Provider-Originaltests bleiben beim
[internen Providerbundle](../.apm/skills/core-init-project/AGENTS.md).

## Local Contracts

[ci_contract_targets.json](../scripts/ci_contract_targets.json) bestimmt die
Vertragsgruppen; [mise.toml](../mise.toml) die gemeinsamen Prüfeinstiege.
Szenariodaten liegen in `core_scenario_cases.json`; die Szenariotypen
`goal_binding`, `task_cut`, `tool_choice`, `goal_check`, `plan_review`,
`draft_review` und `alignment` prüfen die Zielbindung, Tasknotwendigkeit und
-grenzen,
Werkzeugwahl, laufenden Zielabgleich, Gesamtwegprüfung mit belegtem Pass sowie
die vorbestätigte Ziel-/Etappenentwurfsprüfung gegen den gemeinsamen
Workflowvertrag und die jeweiligen Verbraucher. `DRAFT_REVIEW_SOURCES` und
`DRAFT_REVIEW_WIDENING` binden die Entwurfsprüfung und den Planreviewnachweis
quellengebunden; `ALIGNMENT_SOURCES` und `ALIGNMENT_WIDENING` ebenso das
Alignment nur auf ausdrücklichen Auftrag. Klauselentfernung und Aufweichung
schlagen fehl.
`GOAL_SOURCES` und `GOAL_LEGACY` in
`check_core_contracts.py` sind die quellengebundene Prüfzuordnung; die Fälle
belegen statische Konsistenz, keine reale Agentenwirksamkeit. Die Abdeckung
`S-dox-projektdokumentation` und die `g04-*`-Abdeckungen (Autorisierungsrahmen,
Aufwand/Geldkosten, Reparaturfortsetzung, Sicherheitsannahmen, Delegation,
Katalog ohne starres Limit) verlangen Positiv- und Negativfälle ihrer Regeln,
Mutationstests entfernen die kanonischen DOX-Sätze nur im Speicher
und führen dort die früheren Drift-only-Klauseln von core-docs wieder ein.
Pakettests und ausdrücklich vorgesehene CI-Prüfungen benötigen ihre
dokumentierte isolierte Toolchain; die optionale hostgebundene TypeSafe-Abnahme
ist eine lokale Betreiberprüfung und keine CI-Pflicht.
`test_ci_portability.py` prüft mise als numerische stabile Mindestversion
(gleich/neuer, älter, ungültig, Vorabversion, fehlgeschlagene/fehlende Abfrage),
die Konsistenz mit `mise.toml` und weiterhin exakte übrige Pins.
`test_ci_workflows.py` sichert die stabile Standardauswahl der SHA-gepinnten
mise-action mit signierten Prüfsummen statt festem mise-Binärhash; Mutationen
weisen exakte/literale Versionsinputs, statische Hashes und Install-/Cachedrift
weiterhin zurück.
Ersatzplantests verbinden
die vorhandenen Rahmen-/Ziel-/Kosten-/Wirkungsfixtures mit den konkreten
Ablaufquellen und weisen die Wiedereinfügung alter zwingender
Bestätigungsklauseln auch bei erhaltener positiver Rahmenprosa zurück.
Pakettests verlangen den quellengebundenen DOX-Skillindex, prüfen seine Links
und weisen fehlende,
veränderte oder nicht aus den Quellen stammende Indexdateien zurück. Tests für
gitignorierte TypeSafe-Evaluationsartefakte verwenden ausschließlich temporäre
synthetische Projektfixtures; sie setzen die echte `.agentic-workflow/`-Kopie
weder voraus noch legen sie sie an. Die
synthetischen Archiv-/Installationsfixtures decken zusätzlich Aufnahme und
Ablehnung fehlender oder verkürzter `core-shared/THIRD_PARTY_NOTICES.md`-Notice
samt Report-Lizinventar ab, ohne realen Paketbau. Satzbasierte
Positiv-/Negativfälle
und In-Memory-Mutationen sichern die kanonischen Messvergleichsklauseln
(Auslöser,
gleiche Methode/Daten/Umgebung, Rauschen, fehlende Evidenz, unabhängige Grenzen)
statisch, ohne neuen Szenario- oder Orakelmechanismus. Die Abdeckungen
`execute-direkt-eingang` , `execute-freigabevorrang` und
`execute-zusatzdelegation`
modellieren exklusive Plan-/Direkteingänge samt Legacy-`plan_path`, verlorene
oder
gebundene Planarbeit, Scopegrenzen, Resume-/Reviewgrundlage, Freigabe ohne
Änderungsauftrag sowie Owner-/Dispatchgrenzen; In-Memory-Mutationen entfernen
die
Direktklauseln, fügen Ausweitungen ein oder kehren die Negativklausel zur
Freigabe ohne Änderungsauftrag um. Das belegt statische Konsistenz,
keine reale Agentenbefolgung. TypeSafe-Quelltests entfernen die regulären
Planreview-Defaultklauseln und injizieren optionale Pilotprojektauswahl,
Produktblockade sowie unautorisierte Text-/Collectionfreigaben im Speicher.
Blindheit, Originalurteil und kein Doppelversand bleiben separat geprüft.
`test_core_contracts.py` lädt zusätzlich den
Habit-Producer pfadbezogen (ohne main/package/stage) und prüft dessen
bestehendes `check_links` auf der `CORE_FILES`-Snapshotmenge im Speicher,
positiv und mit entfernten direkten Linkzielen einschließlich `image_probe.py`,
`cases.json` , `typesafe_owner.py` und `typesafe_collection.py` . Synthetische
Archivdaten weisen fehlende oder abweichende
Bytes dieser statischen Quellen über `inspect_archive` zurück; kein
Producerlauf, SDK/TypeScript, PNG-Korpus oder Bildbeispiellauf ist beteiligt.
Der M02-Methodenerhaltstest nutzt `link_findings` aus
`check_design_principles.py` für Ziele und Anker von `method-preservation.md`
samt direktem bedingtem Einstieg aus `core-shared/SKILL.md` ;
`workflow-contract.md`
und `core-devops/SKILL.md` brauchen nur ihre Geltungs-/Autorenbedingungen, keine
eigene Linkkante. In-Memory-Mutationen brechen Anker, Ziele außerhalb `core-*`,
private Laufzeitpfade, Einstieg, Einstiegsbedingungen sowie Autoritäts- und
Rechteklauseln. Das ist statische Konsistenz, keine M05-Abnahme.

Die Handoff-Abdeckungen `handoff-planungsbefugnis`, `handoff-erstplan-halt`
und `handoff-sichtbare-anzeige` verwenden dieselben Szenariodaten und
Prüfhelpers: bestätigte Auswahl und Abhängigkeiten, begrenzte Indexänderung,
eine statisch validierte Draft-Datei, unabhängiges Review, vollständige Anzeige
und neue Erstplanfreigabe bleiben getrennt. In-Memory-Mutationen entfernen
Quellklauseln oder ergänzen widersprechende Freigabe-/Anzeigebehauptungen.
Die Abdeckung `handoff-gesamtdeckung` hält als Szenarien nur gedeckte Handoff-
und Erstetappenpläne, die bestätigte Sicherheitsmaßnahme, echte
Einzelbestätigung, Mehrfeldfälle und je einen Fehlfall pro Prüfzweig. Die
übrigen Ein-Feld-Kriterien (Freigabequelle, Rahmen, Definitionsversion,
Revieweingaben, Urteil, Abweichungen, Sicherheitsmaßnahme ohne Rahmenbeleg,
Plantext, Planlink, Recheck, Execute-Prüfung) prüft der Unit-Test als
In-Memory-Mutationen des gedeckten Falls mit exakter Meldung; keine
Vollkopien. Eine Sicherheitsmaßnahme gilt nur bei exakter Nennung im
bestätigten Rahmen (`frame_security_measures`), ohne semantische Bewertung.
Weitere Mutationen fügen den alten zwingenden Einzelplanhalt und unbegrenzte
Erstplan-Ablaufsätze wieder ein.
Native Anzeige, anderer Harness, OS-Fallback und Headless-/Fehlerfall sind
modellierte Beziehungen, keine tatsächlichen GUI- oder Modellnachweise.
Execute-Draft-Ablehnung und technische Ersatzplanregeln bleiben separat geprüft.
Die Freigaberahmen-Fälle (Gesamtfreigabe mit Reichweitenklärung, erste
Indexauswahl ohne Verengung, Nur-Planen als `planning_only`, Inhaltsbestätigung
ohne sichtbaren Rahmen) ergänzen positive Szenarien und In-Memory-Mutationen auf
denselben Szenariodaten; sie belegen statische Konsistenz, keine reale
Agentenbefolgung.

Die Research-Tests in `test_core_contracts.py` prüfen beide Modi und deren
Verbraucher einschließlich Domänen, Architecture und Milestone: kanonische
Klauseln einzeln entfernen, Debugreihenfolge umkehren und widersprechende
Alt-/Ausweitungsregeln bei erhaltener positiver Prosa anhängen. Die echte
`workflows`-Gruppe wird mit im Speicher ersetztem `Path.read_text` geprüft.
Das belegt statische Quellenkonsistenz, keine automatische Rechercheentscheidung
oder reale Agentenbefolgung. Der S00-Planmutationstest verändert gezielt die
Lösungswahlklausel im S00-Absatz, nicht gleichlautende Research-Prosa.

Die M04-Auswahltests sichern den gemeinsamen Zusatzmethodenvertrag mit
Positiv-/Negativklauseln und In-Memory-Mutationen sowie alle zwölf Profilowner,
Shared-Einstiege und lokale Link-/Ankerziele über vorhandene Prüfhelpers ab.
Externe Lesegrenzen werden nur als Vertragstext geprüft; weder echte
Methodenverfügbarkeit noch Modellbefolgung oder M05-Praxisabnahme folgen daraus.

`test_typesafe_pilot.py` prüft offline die Bundlekopie, feste pseudonyme
Core-IDs, explizite Policy ohne Wildcard, Legacydefault, gepufferte
Zwei-Projektzustellung, sichere Config, SSH-Bindungsdrift und Monatsende in
Europe/Berlin einschließlich Schaltjahr/DST. Das aktiviert weder normale
Planreviews noch einen Scheduler und belegt keinen Modell- oder Hostbetrieb.

Die portablen Tests `test_typesafe_collection.py` und
`test_typesafe_collection_transport.py` prüfen Sammlung, Outbox und
Transportgrenzen mit synthetischen Daten, temporären Ressourcen und gefälschten
SSH-Kindprozessen; `test_typesafe_comparison.py` prüft den Vergleich. Sie sind
keine Hostabnahme. Owner-Schnittstelle und Evaluationszweck stehen in der
[Operationsreferenz](../docs/operations/typesafe-collection.md) .

`test_typesafe_integration.py` prüft zusätzlich die versionierten Bildreferenzen
und ihre direkten Links mit vorhandenen Link-/Quellenhelpers; Negativmutationen
entfernen erforderliche Kanten im Speicher. Das bleibt eine statische
Quellenregression und wertet keine Modellantworten. `test_typesafe_eval.py`
prüft das portable `core-typesafe` -Bundle offline: Netzwerk
blockiert und protokolliert, synthetische Antworten, Uhren und Secret-Sentinels,
Lauf
aus einer Kopie außerhalb des Repositorys. Die `finalize_response` -Fälle
verwenden
ein echtes unverändertes `build_request` -Objekt im selben Prozess; sie decken
strikte
Rohantwortprüfung, unbekannte Usage, lokal übergebene Dauer, konservatives
`request_sent` und feste Fehlergrenzen ab. Sie simulieren keinen MCP-Toolaufruf
und
belegen keine Liveintegration oder Providerrequestzahl. Die
Gesamtfristregressionen nutzen ausschließlich einen isolierten Test-Unterprozess
mit Loopback für tröpfelnde Statuszeilen, Header und Body sowie TLS; DNS/TCP
werden dort blockierend simuliert. Der IO-Worker muss vor Rückgabe eingesammelt
sein. Die Netzsperre des Haupttestprozesses bleibt unverändert. Das belegt keine
Modellgüte und keine Live-Kompatibilität. Paket-, Release- und Bestandstests
erwarten 23 Bundles.

Die Abschlussreferenztests verwenden synthetische Indexfixtures für sichere
Originalquellen und Vorgängerruns sowie unsichere/leere Pfade, Pflichtfelder,
Plan-/Run-/Reviewbindung und Versionsrevalidierung. Der echte G06-Index ist
keine Testfixture; eine separate Strukturprüfung belegt keinen Etappenabschluss.

`test_milestone_index_writer.py` führt den Indexschreibhelfer von
`core-milestone` in temporären Projekten mit echten Prozessen aus: Neuanlage,
Update, Drift bei gleicher Revision, parallele Schreiber mit genau einem
Gewinner, begrenzte belegte Sperre, Pfad-/Link-/Plattformablehnung und
Ersetzungsfehler ohne Restdateien. Andere Dateisysteme werden nur simuliert.

Die benannten `test_m02_v3_*`-Fälle prüfen neue und feste Abhängigkeiten,
numerische zielgebundene Neuauflösung trotz altem Index, ungültige höchste
Definition ohne Rückfall, exakten Abschluss, Resume-Bindung und belegte
Startdeckung. Gegenmutationen erzwingen ungedeckte Bestätigung, einen zweiten
Hauptkoordinator, fehlenden Definitionsauftrag oder eine Abschlusskaskade.
Die drei Fortschrittsfälle verbinden quellengebundene Klauselmutationen mit
modellierten Test-/Annahmenvergleichen und unabhängigem Gesamtwegreview bei
fehlendem Beleg. Reparaturhistorien prüfen die beiden Rechercheschwellen
einschließlich umbenannter Ersatzpläne; kein neuer Runner oder globaler Zähler.
Neue Szenarien werden ergänzt, bestehende M01-Fälle bleiben erhalten. Das sind
Offline-Vertragsbelege, keine echten Agenten-, Review- oder
Ausführungsnachweise.

Die M03-Tests trennen drei Nachweise: `test_git_work_state.py` prüft
Read-only-Gitstände, Resume-Zuordnung und quellengebundene Reviewpins;
`test_task_commit_evidence.py` prüft native Gitoperationen nur in isolierten
Wegwerfrepos und die Execute-/DevOps-Klauseln;
`test_run_provenance.py` prüft Entscheidungs-/Installationsorte und
Handoff-Verweise mit getrennten Positiv-/Negativfällen und Klauselmutationen.
Synthetische Installationsfälle sind keine tatsächlichen Installationen.
Der Provenienztest lädt nur die Linkprüfung des Habit-Producers und prüft die
vollständige Linkmenge mit dessen echtem Inventar. Fehlt in einer Speicherkopie
das M02-Ziel `write_index.py` oder wird ein Link auf `git_work_state.py` neu
injiziert, muss die Prüfung jeweils gezielt scheitern.

## Work Guidance

Tests mit dem fachlich verantwortlichen Vertrag abgleichen, nicht zur bloßen
Beseitigung eines Fehlers abschwächen. Kontrollierte Stubs, echte Werkzeuge
und tatsächliche Hostintegration in Nachweisen klar unterscheiden.
Keine globalen Provider oder Benutzerkonfiguration als Testnebenwirkung ändern.
`test_project_block_reconcile.py` führt den Init-Helper in temporären Projekten
aus und prüft Auswahl, Vorschau-/Bestätigungsbindung, Markerfehler, Fakten- und
Byteerhaltung sowie den diff-freien Zweitlauf ohne Provideraktionen.

`test_core_init_provider.py` prüft native Projektermittlung, read-only
Serena-Readiness und belegte Markdownlint-Konfiguration mit positiven Klauseln,
verbotenen Altregeln und In-Memory-Mutationen. Originaltests prüfen erzeugte
Vorlagen; der Blockabgleich erhält Außenbytes auch mit den echten Vorlagen.
Diese Nachweise sind statisch und lokal, keine reale Modellbefolgung.

Die Vorlagenfälle sichern außerdem die endungsunabhängige Textprüfungspflicht,
Markdown-Skriptgrenze, manuelle Rubrikprüfung und
report-only-/Installationsgrenze
samt expliziter Prüflückenmeldung durch positive und negative Mutationen.

`test_devops_contracts.py` trennt reine Authoring-Werkzeuge von der
vollständigen,
verfügbarkeitsgeprüften Init-Auditpassage: keine APM-Abhängigkeit oder
automatische
Installation, keine weiteren Toolnennungen im Verbrauchertext. README-Rollen und
verlorene Auditgrenzen werden mit isolierten Textmutationen geprüft;
FreshFixture
in `test_ci_portability.py` führt denselben Vertrag unverändert ohne
installierte
Authoring-Skills aus.

## Verification

`mise run check` aus der Repositorywurzel führt Vertrags- und
Portabilitätsprüfungen mit der vorbereiteten Toolchain aus. Paketbau und
Scratch-Installationen bleiben gesondert freigabepflichtig; ein fehlendes
Werkzeug ist kein bestandener Test.

## Child DOX Index

- No child DOX guides.
