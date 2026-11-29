# Verifikationsvertrag

Verifikation belegt beobachtbares Verhalten auf dem aktuellen Stand. Exitcode, Markdownbericht oder Agentenselbstauskunft allein beweisen keine Erfüllung.

## Pflichtcheckvertrag

Jedes Akzeptanzkriterium eines `plan/v1` wird von mindestens einem Check gedeckt. Im Direktmodus werden Akzeptanz und Checks stattdessen ausdrücklich in der unveränderlichen `request.md`-Auftragsgrundlage festgelegt; die Evidenz- und Qualitätsregeln gelten gleich. Ein ausführbarer Check nennt eindeutige ID, abgedeckte Kriterien, exaktes `command`-Array, projektrelatives `cwd` und die erwartete fachliche Beobachtung. Ausgeführt wird der gepinnte Check unverändert und seriell pro Run.

Aktuelle Evidenz umfasst:

- ausgeführtes Kommando und Arbeitsverzeichnis,
- Exitcode oder dokumentierten Blockierungsgrund,
- kurze relevante Ausgabe oder reproduzierbare Beobachtung,
- betroffene Kriterien und Artefaktpfade,
- Stand, auf dem die Prüfung lief,
- bekannte Einschränkungen.

Ein alternativer Befehl, ein anderes Arbeitsverzeichnis oder eine ältere Ausführung ersetzt keinen gepinnten Pflichtcheck.

## Bedarfsabhängige Messvergleiche

Nur ein konkreter Auftrag mit tatsächlich benötigtem Vorher-/Nachher-Messvergleich aktiviert die Vergleichbarkeitsregeln: benannte Metrik mit Einheit und Richtung, gleiche Methode und gleicher Befehl, gleiche Daten und gleiche Umgebung vor und nach der Änderung, aktuelle Originalbelege mit Runbezug sowie die relevante fachliche Akzeptanz. Bei rauschenden Metriken gilt die vorhandene projektspezifische Stichproben- oder Toleranzmethode; eine einzelne Timingprobe beweist keine Regression. Fehlende oder nicht vergleichbare Messungen bleiben als fehlende Evidenz offen und werden nicht als Verbesserung ausgegeben. Gewöhnliche Tests und Lint aktivieren keine Mess- oder Scoringphase; Pflichtkriterien, Korrektheit sowie Sicherheits- und Freigabegrenzen bleiben unabhängig vom Messergebnis, und Geschwindigkeitsgewinn kompensiert keine Verletzung.

## Autorisierungsgrenzen

Build, Compile, Bundle, Package, Installation, Commit, Push, Tag, Release, Deployment sowie produktive oder destruktive Infrastruktur- und Datenbankaktionen werden nur bei passender ausdrücklicher Autorisierung ausgeführt. Eine aktuelle eindeutige auftragsbezogene Nutzeranweisung kann separate Bestätigungs-/Diff-Gates niedrigerer Skills oder AGENTS.md ersetzen, bleibt aber auf ihren Zweck und Wirkungsrahmen begrenzt. Eine belegte Gesamtfreigabe mit begrenztem Ausführungsrahmen deckt Planung und Umsetzung einer bestätigten Etappe ebenfalls nur innerhalb dieses Rahmens; Pflichtchecks bleiben auszuführen, Sonderwirkungen benötigen passende Deckung. Preview, Dry-run oder Scratch-Installation gelten weiterhin als Installation beziehungsweise paketbezogene Prüfung, wenn der bestätigte Plan oder die unveränderliche direkte Auftragsgrundlage sie so begrenzt.

Fehlt die Autorisierung, bleibt die Prüfung `blocked`; sie wird weder ausgelassen noch durch eine schwächere Prüfung als bestanden dargestellt. Paketdefaults erweitern keine Freigabe.

## Ergebniszuordnung

- `pass`: Der exakte Check lief auf aktuellem Stand erfolgreich und die erwartete fachliche Beobachtung liegt vor.
- `fail`: Der Check lief, aber Exitcode oder fachliche Beobachtung verfehlt die Erwartung.
- `blocked`: Der Check konnte wegen fehlender Autorisierung, Eingabe, Fähigkeit oder sicherer Umgebung nicht ausgeführt werden.

Ein Task ist `completed`, wenn alle Kriterien und Pflichtchecks aktuell belegt sind. Fehlende oder blockierte Pflichtcheckevidenz führt zu `partial` oder `blocked`; ein Ausführungsfehler führt zu `failed`, sofern kein engerer Blockierungsgrund gilt.

## Reihenfolge bei Änderungen

1. Vor einer Mutation Impact, Verträge und Scope prüfen. Bei Etappenarbeit die exakt bestätigten Ziel-, Index- und Definitionspfade sowie ihre Referenzen einbeziehen.
2. Die kleinste autorisierte Änderung ausführen.
3. Post-edit Change Detection durchführen und tatsächliche Pfade gegen `scope` prüfen.
4. Betroffene Guards, Tests und Contracts auf dem neuen Stand ausführen.
5. Nach jeder Korrektur alle betroffenen Checks und die Reviewprüfung wiederholen.
6. Evidenz nur wiederverwenden, wenn Eingaben, Abhängigkeiten und Repositorystand unverändert sind. Ein Task-Retry erzeugt einen neuen unveränderlichen Versuchspfad; Resume oder Review-Reparatur erzeugt dagegen keinen neuen Run und übernimmt keine ältere Taskevidenz ungeprüft. Bei Etappenabschluss deckt aktuelles Review-pass nur Plan/Run ab; `core-milestone` prüft zusätzlich die gepinnte Definition, bevor es deren Abschluss im Index verknüpft. Folgeetappen benötigen ausdrückliche Freigabe, Gesamtabschluss eigene Zielkriterien und Nachweise.

Tests, Hooks oder Validierungen dürfen nicht deaktiviert, übersprungen oder abgeschwächt werden, um einen Lauf grün erscheinen zu lassen. Grüne Tests eines selbst erstellten Helpers belegen nur den Helper, nicht den fachlichen Fortschritt; diesen bewertet der [Zielabgleich](workflow-contract.md#zielbindung-und-funktionaler-scope). Statische Checks und Fixtures belegen Vertragskonsistenz, keine künftige Modellbefolgung; fehlende Verhaltensevidenz bleibt sichtbar, und grüne Tests ersetzen keinen fachlichen Zielnachweis.

## Unabhängiges Review

`core-review` startet in frischem Kontext und implementiert keine Fixes. Das Planreview folgt dem [Workflowvertrag](workflow-contract.md#planreview), trennt Qualität und Deckung und erzeugt kein `review/v1`. Das Umsetzungsreview liest im Planmodus den bestätigten Plan, im Direktmodus stattdessen den exakt referenzierten `request.md`-Eingang, dazu aktuellen Gesamtdiff, kompaktes Handoff, aktuelle Task-/Checkevidenz und Einschränkungen. Es urteilt:

- `pass`, wenn Zielbezug, funktionaler Scope, Kriterien und relevante Risiken mit aktueller Evidenz erfüllt sind; technische Korrektheit allein genügt bei belegtem Scopeverstoß nicht;
- `changes_requested`, wenn innerhalb des bestätigten Scopes behebbarer Änderungsbedarf besteht;
- `blocked`, wenn ein belastbares Urteil oder eine erforderliche Behebung durch eine materielle Lücke verhindert wird.

Findings verwenden `review/v1` und die Schweregrade `blocking | high | medium | low`. Eine materielle Änderung von Ziel, Scope, Architektur oder Akzeptanz geht zu `core-plan`; sie wird nicht als normale Reparatur eingeordnet. Die Fortsetzung automatischer `execute ↔ review`-Korrekturrunden folgt der [evidenzbasierten Fortsetzung von Versuchen](workflow-contract.md#evidenzbasierte-fortsetzung-von-versuchen); ohne tragfähigen Ansatz stoppt der Lauf mit sichtbaren verbleibenden Findings.

## Arbeitsstand und Wiederverwendung

Ein Pass bindet die tatsächlich geprüfte Revision einschließlich getrenntem
HEAD-, Index- und Arbeitsbaumstand sowie nicht ignorierten unversionierten
Inhalten. Vor Produktmutation wird der Ausgang erhoben; Resume vergleicht
Ausgang und letzten belegten Run-Stand mit dem aktuellen Manifest.
Nicht eindeutig zugeordnete Fremddrift stoppt. Prüfe denselben Fingerprint
unabhängig vor und nach dem Abschlussreview und vor Wiederverwendung.
Bei Drift sind betroffene Checks und Review-pass neu zu erheben;
nicht zuverlässig beobachtbare Zustände ergeben kein Pass.
Der Skriptvertrag in `../AGENTS.md` definiert
die Read-only-Erhebung; ein gleichwertiger Nachweis bleibt zulässig.
Der Manifestpin folgt dem [Artefaktvertrag](artifact-contract.md#git-belege-im-bestehenden-run);
ein altes Review ohne Pin ist nur historisch.

## Blockierte Paketfreigabeprüfungen

`apm compile --validate`, APM-Preview, `apm install --dry-run` und Scratch-Installationen gehören nur dann zu einem aktuell ausführbaren Pflichtcheck, wenn der bestätigte Plan und die Benutzerautorisierung dies erlauben. Andernfalls werden sie mit Grund als `blocked` dokumentiert und nicht ausgeführt.
