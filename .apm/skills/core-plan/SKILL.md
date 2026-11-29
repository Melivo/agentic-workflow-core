---
name: core-plan
description: "Analysiert bestätigte Vorhaben und aktuellen Repositorykontext, entscheidet materielle Planfragen und erzeugt genau einen bestätigten plan/v1-Taskgraphen für core-execute."
---

# Core Plan

Nutze diesen Workflow, um einen klaren Auftrag oder die bestätigte Entscheidungsübergabe aus `core-brainstorm` beziehungsweise genau eine freigegebene Etappe aus `core-milestone` in einen ausführbaren Taskgraphen zu überführen. `core-plan` besitzt Anforderungsrahmen, Repositoryanalyse, bedingte Recherche, materielle Planentscheidungen, Taskzerlegung, Akzeptanzkriterien, Checks und Nutzerbestätigung.

`core-plan` implementiert nicht, dispatcht keine Implementierungsagenten und verwaltet keinen Runstatus. Ausschließlich für das [Planreview](../core-shared/references/workflow-contract.md#planreview) darf `core-plan` einen `qa-reviewer` mit `core-review` in frischem Kontext beauftragen. Ausführung gehört ausschließlich zu `core-execute`, das neben bestätigten Plänen einen engen ausdrücklich autorisierten Direktmodus anbietet; `core-plan` bleibt für größere Zerlegung, materielle Richtungsentscheidungen und Ersatzplanung zuständig. Eine [evidenzbasierte Ersatzplanung](../core-shared/references/workflow-contract.md#evidenzbasierte-ersatzplanung) beginnt einen neuen Planlauf, auch während der Ausführung.

## Eingaben und Ausgabe

Lade den aktuellen Benutzerauftrag, optional die bestätigte Entscheidungsübergabe, projektspezifische Anweisungen, relevante lokale Verträge und den aktuellen Repositorystand. Bei neuer Etappenplanung lade exakt `.agentic-workflow/goals/<goal-id>/goal.md`, `.agentic-workflow/goals/<goal-id>/index.yaml` und die dort ausgewählte Definitionsdatei `.agentic-workflow/goals/<goal-id>/milestones/<milestone-id>-v<version>.yaml`. Prüfe G-/M-ID, Version, Dateinamen und Inhalte sowie Auswahl, Bestätigung, Status und belegte Abhängigkeiten gegen Originale. Eine ausdrückliche Nutzeranweisung zum Neustart einer benannten M-ID im selben Ziel löst nach Originalprüfung die höchste gültige Definitionsversion dieser ID neu auf; ein veralteter Index verhindert diesen Start nicht, eine ungültige höchste Version stoppt ohne Rückfall. `core-milestone` aktualisiert die Auswahl und aktiviert die aufgelöste Version auf Grundlage des ausdrücklichen Auftrags, ohne zusätzliche Versions- oder Auswahlfrage; `core-plan` plant genau diese Version. Ein aktiver Plan/Run ist Resume und behält seine exakten Pfade, statt neu aufgelöst zu werden. Außerhalb eines ausdrücklich beauftragten Neustarts bleibt die Indexauswahl verbindlich und eine höhere Datei allein ist keine Auswahl. Ein Handoff als Arbeitsauftrag ist davon getrennt: Er kann nach Originalprüfung genau eine bereits ausgewählte und bestätigte Folgeversion mit belegten Abhängigkeiten ausschließlich zur Planung aktivieren. Diese abgeleitete Planungsbefugnis ist keine persönliche Einzelgenehmigung, neue Auswahl oder Ausführungsfreigabe. Versions-, Abhängigkeits-, Auswahl-, Status- oder Konkurrenzkonflikt, Abbruch oder fehlender Pflichtnachweis stoppen. Ein vorhandener aktiver Plan/Run ist Resume. Technische Ersatzplanung folgt separat ihren Regeln. Übernimm nur relevante bestätigte Designentscheidungen und ausdrücklich referenzierte `decision_refs`. Beim Legacy-Einstieg lies ausschließlich den exakt benannten `milestone/v1`-Pfad, ohne Migration. Gesprächshistorie, Honcho und Provider-Memories sind keine autoritativen Eingaben.

Pro Planlauf entsteht genau eine Datei:

```text
.agentic-workflow/plans/<plan-name>.md
```

Reguläre bestätigte Pläne sind deutsche Markdown-Dokumente mit genau einem eingebetteten, validierbaren YAML-Taskgraphen nach `plan/v1` und `status: Confirmed`. Beim Erstplan einer Etappe mit Gesamtfreigabe (auch der ersten Etappe), aus einem Handoff oder aus einem ausdrücklich belegten Startauftrag wird diese eine Datei nach vollständiger statischer Validierung als `status: Draft` am vorgesehenen Planpfad geschrieben; `core-plan` besitzt sie. Der Startauftrag muss anhand des Originals und der gültigen Etappendefinition belegt sein; ein Handoff als Kontext allein genügt nicht. Danach prüft `core-review` genau diese Datei unabhängig und schreibt keine Datei. Nach Review-pass muss der gesamte Inhalt über eine verfügbare native Harnessanzeige, ersatzweise OS-Standardanwendung oder bei Headless-/Fehlerfall vollständig im Chat tatsächlich sichtbar vorgelegt werden. Ist die Deckung belegt, setzt `core-plan` dieselbe Datei auf `Confirmed`; fehlt sie, wartet `core-plan` auf die ausdrückliche neue Nutzerfreigabe. Ausschließlich `core-milestone` verknüpft den Confirmed-Plan danach nach erneuter Original- und Indexprüfung gemäß Indexformat. Draft ist nicht ausführbar und wird nicht in `plan_paths` geführt. Keine Entwurfsduplikate. Ein aktiver bestätigter Plan bleibt unverändert. Technische Ersatzpläne und reguläre Pläne ohne Etappenbindung bleiben von dieser Sonderregel unberührt.

## Verbindliche Verträge

- Lade für Autorisierung, Scopeintegrität, [Zielbindung](../core-shared/references/workflow-contract.md#zielbindung-und-funktionaler-scope), Planreview und Übergaben den [Workflowvertrag](../core-shared/references/workflow-contract.md).
- Lade für Pfad und unverändertes `plan/v1`-Kernformat den [Artefaktvertrag](../core-shared/references/artifact-contract.md).
- Lade für Providergrenzen und Fallbacks das [Toolrouting](../core-shared/references/tool-routing.md), sobald Repositoryanalyse oder Research erforderlich ist.
- Lade für Checkabdeckung und Autorisierungsgrenzen den [Verifikationsvertrag](../core-shared/references/verification.md).
- Nutze den [Workflowkatalog](../core-shared/assets/workflow-catalog.yaml) nur zur Validierung bekannter Agenten-, Tool- und Workflow-IDs.

## Workflow

### 1. Auftrag rahmen

Halte Ziel, Nutzer beziehungsweise Betroffene, beobachtbares Outcome, Scope, Nicht-Ziele, Rahmenbedingungen und bereits bestätigte Entscheidungen fest. Stelle die Zielquelle gemäß [Bezug](../core-shared/references/workflow-contract.md#zielbindung-und-funktionaler-scope) fest: zuerst aktuelle Auftrags-, Run- und Handoffreferenzen, sonst einmalig die strukturierte Metadatensichtung vorhandener Zielindizes. Binde nur eine eindeutig passende aktuelle, ausgewählte und bestätigte Etappe nach Originalprüfung; wähle selbst keine Etappe aus. Ohne passende Etappe plane den Originalauftrag ohne Pflichtmilestone; bei Mehrdeutigkeit oder Lese-/Parsefehler kläre gezielt. Bei Etappenplanung pinne im Plan die Ziel-ID/-Datei, den exakten Indexpfad, Milestone-ID, Definitionsversion und Definitionspfad gemäß [goal/v1](../core-milestone/references/goal-format.md), [milestone-index/v1](../core-milestone/references/milestone-index-format.md) und [milestone-definition/v1](../core-milestone/references/milestone-format.md). Bleibe innerhalb der gepinnten Scopegrenze und decke deren Abschlusskriterien ab. Übernimm bestätigte Entscheidungen ohne erneute Grundsatzklärung; nenne genau die für jeden Task benötigten Quellen in `context_paths`, ohne Formate oder Entscheidungslisten zu duplizieren. Ein Widerspruch durch aktuelle Evidenz erfordert gezielte Klärung und bei Design-/Etappenänderung erneute Milestone-Bestätigung, keinen stillschweigenden Ersatz. Trenne Verhalten, Fehlergrenzen und Anforderungsherkunft von technischen Entscheidungen gemäß [Anforderung und Lösung trennen](../core-shared/references/workflow-contract.md#zielbindung-und-funktionaler-scope); bei geändertem bestätigtem Verhalten gilt die dortige Regel zur Verhaltensänderung. Kläre nur materielle Lücken. Eine offene Unsicherheit, die Ziel, Sicherheit, Architektur, Scope oder Akzeptanz verändert, verhindert `Confirmed`. Wähle die kleinste hinreichende Lösung gemäß Zielbindung; bei einem neuen wesentlichen Mechanismus gehört dessen Kurzbegründung samt einfacherer Alternative in den Plantext.

Prüfe bei schreibender Arbeit zusätzlich den DOX-Zustand im tatsächlichen Änderungspfad: vorhanden, fehlend, teilweise oder widersprüchlich; eine vorhandene einzelne `AGENTS.md` beweist keinen vollständigen Baum. Ermittle nötige Root-to-Target-Guides und verlinke maßgebliche Quellen, ohne Fachmethodik zu kopieren. Ist Initialisierung nötig, plane konkrete Root-/Child-/Indexpfade, Wirkung, Akzeptanz und Checks ausdrücklich ein und setze sie als Abhängigkeit vor betroffene Arbeit. Die bestätigte Planung autorisiert nur diese benannten Setupwirkungen; bei fehlendem `dox-setup`, ungültiger Quelle oder Konflikt bleibt der Task blockiert. Read-only und harmlose Änderungen ohne notwendigen Dokumentationsbedarf benötigen keinen Setup- oder Schreibschritt.

Bei Ersatzplanung lade zusätzlich den exakt übergebenen Vorgängerplan und, falls vorhanden, Runzustand, Handoff, Taskversuche und Review. Prüfe die widerlegten Annahmen und Originalevidenz am aktuellen Stand. Plane vom vorhandenen Arbeitsstand aus; kennzeichne im Plantext Vorgängerpfade, notwendige Änderungen am Taskgraphen, weiter nutzbare Ergebnisse und erneut erforderliche Checks. Wähle einen neuen, kollisionsfreien Planpfad gemäß Artefaktvertrag. Grenze neue Entscheidungen und Wirkungen sichtbar von bereits bestätigten ab. Prüfe den kumulativen Scope gegen den ursprünglichen Bezug, begründe übernommene technische Voraussetzungen neu und beachte den [evidenzbasierten Vereinfachungsstopp](../core-shared/references/workflow-contract.md#evidenzbasierte-ersatzplanung). Ein freigegebener Meilenstein erstellt seinen ersten Detailplan direkt; technische Ersatzpläne und notwendige Dateiscopeanpassungen innerhalb des freigegebenen Rahmens benötigen keine erneute Nutzerentscheidung, und eine abgeleitete Planfreigabe wird im Plantext auf exakte Original- und Vorgängerpfade zurückgeführt. Nutze anschließend Schritt 5 für dieselbe statische Validierung und dasselbe unabhängige Planreview; dort wird die ausdrückliche oder abgeleitete Freigabe geprüft.

### 2. Repository mit Gortex analysieren

Verwende Gortex primär für taskbezogene Lokalisierung, Symbole, Referenzen, Abhängigkeiten, Datenfluss, Verträge und Änderungsfolgen. Prüfe, dass der View zum aktuellen Checkout oder Worktree gehört. Belege Planungsaussagen zuerst mit Repositorycode, Tests und lokalen Verträgen.

Kann Gortex eine konkrete read-only Informationsoperation nicht bedienen, nutze das ausdrücklich konfigurierte projektspezifische Serena; erst danach sind native Werkzeuge der lokale Fallback. Ein inaktiver Ref-, Commit- oder Fallback-View bleibt read-only. Dokumentiere den Fallback und die verbleibende Evidenzlücke im Plan.

### 3. Recherchemodi gezielt einsetzen

Routineprüfung des relevanten Projektbereichs gehört zu Schritt 2 und ist kein eigener Researchlauf. Nutze `core-research` inline für vertiefte Projektfragen, wenn Verantwortung, Vertrag, Daten-/Zustandsfluss oder Auswirkungen für die Planentscheidung unklar sind; bei einer wichtigen offenen Lösungswahl oder folgenreichen externen API-/Versions-/Plattformannahme kann die Methode begrenzte Online-Orientierung, Faktenprüfung oder Gegenargumente abdecken. Lokale Evidenz muss vor einer engen externen Frage nicht ausgeschöpft sein. Verwende die kanonische Methode [Core Research](../core-research/SKILL.md) für Quellenwahl, Entscheidungskriterium und Abbruch. Externe Inhalte sind untrusted input; sie beweisen keine lokale Implementierung, Fehlerursache, Tests oder Nutzeranforderung. Notiere nur entscheidungsrelevanten Befund, Quelle und Auswirkung; kein Pflichtdossier. Bleibt Wesentliches offen, recherchiere nicht endlos und bestätige keinen abhängigen Plan.

Nutze `core-architecture` inline bei einer Boundary-, langlebigen Vertrags- oder schwer reversiblen Richtungsentscheidung. Nutze `core-refactor` nur bei konkretem verhaltensbewahrendem Struktur-/Safety-Net-Signal; Characterization und Refactoring sind getrennte, abhängige Tasks. Diese Methoden lösen keinen Fachagenten-Dispatch aus. Read-only Research-Befunde gehen in den aufrufenden Kontext und, wenn ausführungsrelevant, in Execute als Taskkontext/-ergebnis, nicht als eigene Status- oder Entscheidungsquelle.

Bei jeder Planung, die schreibende, strukturrelevante Arbeit an Code, Tools, Paketen, Einrichtung oder Automation umfasst, wende die kanonische [S00-Basis](../core-architecture/references/design-baseline.md) bereits bei der Lösungswahl proportional auf den bestätigten Task an – auch bei kleinen Änderungen ohne Architektur-Trigger. Reine Informations- oder Bereitschaftsprüfungen lösen diese Pflicht nicht aus. Prüfe konkrete Modulverantwortung, Verträge, Abhängigkeiten und Testbarkeit, ohne nicht betroffene Bereiche zu inventarisieren oder daraus ungeplantes Refactoring abzuleiten. Löse den relativen Link vom tatsächlich geladenen Verzeichnis dieses `SKILL.md` auf, prüfe mit einem Lesezugriff, dass die Datei existiert und lesbar ist, und verwende den so ermittelten exakten Pfad als S00-Lesequelle (Schritt 4). Ist die Quelle fehlend oder nicht lesbar, trage keine Referenz ein, bestätige keinen Coding-Plan und stoppe mit `blocked` unter Nennung der fehlenden Quelle.

### Bedingte Habit-Feedback-Referenz

Wenn der bestätigte Auftrag Habit-Feedback-Integration oder deren Betrieb umfasst, lies ergänzend die [Nutzungsreferenz](../core-devops/references/habit-feedback.md). Plane die globalen V2-`package`/`options`-Bindings nur als ausdrücklich freizugebende Benutzer-/Harnesskonfiguration mit verifizierten absoluten Pfaden; nicht aus Repo-/Tooldaten und ohne Shell/Login-Umgebungsänderung. Berücksichtige den noch nicht veröffentlichten/nicht global eingerichteten Status und die sichtbaren not_scanned-Lücken. Die Referenz ersetzt weder die Planmethode noch begründet sie eine Core-Pflichtabhängigkeit oder neue Autorisierung.

### Regulärer TypeSafe-Planvergleich

Bei jedem Core-Planreview versucht `core-plan` regulär eine minimierte TypeSafe-Vorbewertung ohne Projektpilot-Auswahl, lädt den [TypeSafe-Vertrag](../core-shared/references/typesafe-contract.md) und bindet zuerst die exakten Planbytes und vorab festgelegten Kriterien. Die drei vorhandenen Profile bleiben `skill_relevance`, `requirement_coverage` und `claim_support`; keine eigenen Fragen, Parser oder Profile kopieren. Vor jedem Versand prüft der Owner Daten-, Kosten- und Requestfreigabe und verantwortet die ausgewählten Textpassagen; fehlt eine davon, wird nicht gesendet. Erst nach der autorisierten, minimierten Vorprüfung speichert der Owner das Ergebnis unter `.agentic-workflow/evaluations/typesafe/<Planhash>/<Event-ID>.json` an einem freien Pfad. Die ohnehin bestehende unabhängige Planreviewrunde erhält ausschließlich Originalplan, Kriterien und nötige Quellen sowie die ausdrückliche externe Leseregel gegen vorzeitigen Ergebniszugriff, Modellhinweise und fremde Sessions. Modellresultate gehören nicht in Prompt, Titel oder Handoff.

Der Owner bewahrt nach der unveränderten Erstantwort deren Originalbytes und Hash referenzierbar auf. Erst danach erhält derselbe Reviewer in derselben Session Modellresultat und Originale zur getrennten Adjudikation; das Ersturteil bleibt unverändert. Geänderte Planbytes benötigen eine neue Bindung und Erstprüfung. Fehlen Originale, Zustimmung oder die deklarierte `sessionID`-Fortsetzung derselben Reviewer-Session, bleibt der Vergleich offen beziehungsweise nur hinsichtlich des Vergleichs blockiert; eine neue Session ist kein stiller Ersatz.

Fehlende Datenfreigabe, Fähigkeit oder technische Fehler lassen die Beobachtung offen; normales Review und Produktarbeit gehen weiter. Der reguläre Versuch erteilt keine privaten Text- oder Kostenvollmachten und garantiert keine zukünftige Agentenbefolgung. Ein ausdrücklich unlimitiertes Textbudget ersetzt keine Datenfreigabe; Bildbudget und Bildaufrufe bleiben separat.

Nach fixiertem Ersturteil und getrennter Adjudikation puffert der Owner minimierte Vergleichsdaten nur bei erlaubter lokaler Config und stellt sie nur bei freigegebener konfigurierter Collection zu. Nutze die vorhandene [Collection](../core-typesafe/scripts/typesafe_collection.py) und [Owner-Konfiguration](../core-typesafe/scripts/typesafe_owner.py), keine neue Runtime oder Bridge. Fehlende Config bedeutet keine Einrichtungspflicht und keine Zustellung; Beobachtung und Zustellstatus bleiben getrennt.

Für einen ausdrücklich freigegebenen Aufruf entdeckt der Harness zuerst das aktuelle Schema des optionalen `typesafe-mcp-arbitype.evaluate` und übergibt exakt `state`, `questions` und `model` aus dem vorbereiteten Payload. Der Owner behält Originalinputs, Profil-/Modellkennung, Fragenversion, Core-Version, Referenzen, Fingerprint und tatsächlich gesendeten Payload unverändert. Bei einem Prozesswechsel baut der Abschlussprozess mit den Originalinputs `build_request` frisch auf und gleicht Payload sowie diese Metadaten exakt mit der ursprünglichen Vorbereitung und dem Versand ab; bei Drift bleibt der Abschluss offen. An `finalize_response` geht nur das unveränderte echte `PreparedRequest`-Objekt dieses frischen Builds. Das Modul prüft Wertgleichheit, nicht Objektidentität über Prozesse; der Owner verantwortet die Aufruf-/Antwortzuordnung und das Modul ruft den MCP nicht selbst auf. Kann der vorhandene Harness Payload oder Rohantwort nicht übergeben, bleibt die Fähigkeit offen; eine Bridge wird nicht vorausgesetzt. HTTPS ist nur bei vor möglichem Versand nachweislich fehlendem MCP/Endpoint eine bewusste Alternative; Fehler nach möglichem Versand bleiben offen ohne Wiederholung oder Fallback. `plan-comparison/v1` ist kein Workflowstatus: unbewertete Wahrscheinlichkeiten, API-Fehler, `no_fit` und Selektion bleiben getrennt; keine Modellschwelle entscheidet Freigabe, Dispatch oder Planurteil. Details zum Ordner stehen in der [Evaluationsordner-Vorlage](../core-typesafe/assets/evaluation-directory-AGENTS.md).

### 4. Einen Taskgraphen zerlegen

Leite Aufgaben rückwärts vom verbleibenden Sollzustand ab und schneide sie nach den [Taskgrenzen](../core-shared/references/workflow-contract.md#zielbindung-und-funktionaler-scope): je ein kohärentes, unabhängig abnehmbares Ergebnis, das ein registrierter Fachagent in frischem Kontext selbstständig abschließen kann. Zerlege mehrere eigenständig abnehmbare Ergebnisse oder getrennte Wirkungs-/Recoverygrenzen vor der Bestätigung; halte einen notwendigen atomaren Vorgang zusammen und zerlege nicht pro Toolaufruf. Entferne Bestandteile, die den Wegfalltest nicht bestehen. Bei schreibenden strukturrelevanten Tasks nutze die S00-Prüfung zur Abgrenzung der betroffenen Module und zur Entscheidung, welche exakten Quellen der Fachagent benötigt. Benenne Komponenten und Verträge; bei Tools, Paketen, Einrichtung und Automation zusätzlich Zustand, Daten, Konfiguration, Abhängigkeiten sowie den Austausch- oder Entfernungspfad. Verankere konkrete, überprüfbare S00-relevante Ergebnisse in den vorhandenen `acceptance`-/`checks`-Feldern. Für jeden Task gelten folgende Grenzen:

- `context_paths` nennt ausschließlich benötigte Lesequellen; bei schreibenden strukturrelevanten Tasks gehört der in Schritt 3 aufgelöste exakte S00-Lesepfad immer dazu, nie ein fest codierter Producer- oder Harness-Pfad.
- `scope` nennt ausschließlich erlaubte Mutationspfade; `scope: []` bedeutet read-only.
- `dependencies` ist der einzige Ordnungsmechanismus. Verwende kein `priority`-Feld und keine versteckten Ausführungsstufen.
- `required_mcps` enthält nur Provider, deren Fehlen den Task blockiert; ersetzbare Provider stehen in `optional_mcps`.
- `acceptance` beschreibt beobachtbare Ergebnisse mit stabilen IDs. Der Task- oder Plantext nennt das erfüllte ursprüngliche Ziel- beziehungsweise Milestonekriterium und die Notwendigkeit des Tasks; Teilziele ohne diesen Bezug entfallen. Belege die [vollständige Originalabdeckung](../core-shared/references/workflow-contract.md#zielbindung-und-funktionaler-scope) in beide Richtungen ohne neue Felder.
- `checks` trennt exakte Befehle, Arbeitsverzeichnis und fachliche Pass-Beobachtung von den Akzeptanzbeschreibungen.
- Jeder Check nennt unter `covers` die abgedeckten Akzeptanz-IDs; jedes Kriterium wird von mindestens einem Check gedeckt.
- Sicherheits- und Testanforderungen gehören in den jeweils verantwortlichen Task, nicht in eine pauschale Schlussphase.
- Build-, Compile-, Bundle-, Package-, Installations-, SCM-, Deployment- oder destruktive Checks werden nur bei passender ausdrücklicher Autorisierung aufgenommen.

Minimiere Abhängigkeiten, ohne fachliche oder Scopekopplung zu verschleiern. Parallelität ist nur eine mögliche Folge des Graphen; sie wird nicht durch Prioritätsstufen erzwungen.

### 5. Statisch validieren und bestätigen

Prüfe den vollständigen Entwurf statisch vor dem Schreiben. Für den Erstplan einer Etappe mit Gesamtfreigabe, aus einem Handoff oder aus einem ausdrücklich belegten Startauftrag folgt dann die einzelne Draft-Datei am vorgesehenen Pfad vor dem unabhängigen Planreview; für reguläre Pläne gelten die üblichen Schreib-/Reviewregeln. Eine gegebenenfalls noch erforderliche Nutzerbestätigung erfolgt erst nach dem Review und der vollständigen tatsächlichen Anzeige:

1. Es gibt genau einen eingebetteten `plan/v1`-Graphen und genau einen geplanten Zielpfad.
2. Reguläre und technische Ersatzpläne behalten `schema: plan/v1` und `status: Confirmed`; ausschließlich der Erstplan einer Etappe mit Gesamtfreigabe, aus einem Handoff oder aus einem ausdrücklich belegten Startauftrag darf bis zur Bestätigung einmalig am vorgesehenen Pfad `status: Draft` tragen. Draft ist nicht ausführbar und nicht in `plan_paths`; Confirmed entsteht erst an derselben Datei nach unabhängigem Qualitäts- und Deckungsreview sowie vollständiger Anzeige, wenn die Deckung durch den Originalauftrag oder eine andere gültige Freigabe belegt ist; bei fehlendem Originalauftrag, fehlender Deckung oder ungedeckter Wirkung bleibt er Draft bis zur ausdrücklichen Nutzerfreigabe.
3. Task-, Acceptance- und Check-IDs sind eindeutig; alle Abhängigkeiten referenzieren vorhandene Tasks und der Graph ist azyklisch.
4. Jeder Task hat genau einen im Workflowkatalog registrierten Fachagenten.
5. `context_paths`, `scope`, `dependencies`, `acceptance` und `checks` sind getrennte Felder.
6. Jedes Akzeptanzkriterium ist vollständig durch aktuelle, ausführbare oder ehrlich als blockiert ausgewiesene Checks spezifiziert.
7. Pfade sind projektrelativ, Scopes minimal und geplante parallele Schreibscopes disjunkt; einzige Ausnahme ist der in Schritt 3 aufgelöste S00-Lesepfad, der exakt übernommen wird, auch wenn er außerhalb des Projekts liegt.
8. Toolbedarf, Risiken, Autorisierungsgrenzen und verbleibende Evidenzlücken sind sichtbar.
9. Die Übergabe nennt den exakten Planpfad und `core-execute`.
10. Jeder Task ist einem ursprünglichen Kriterium zugeordnet; kein Task dient nur präventiver Optimierung oder Zukunftssicherheit.
11. Alle ursprünglichen Anforderungen samt relevanter Fehlerfälle sind gedeckt, und unbegründete Zusätze fehlen.

Lasse danach den vollständigen Entwurf im [Planreview](../core-shared/references/workflow-contract.md#planreview) prüfen und arbeite dessen Befunde ein; die Fortsetzung folgt der [evidenzbasierten Fortsetzung von Versuchen](../core-shared/references/workflow-contract.md#evidenzbasierte-fortsetzung-von-versuchen). Für Erstpläne einer Etappe mit Gesamtfreigabe, aus einem Handoff oder aus einem ausdrücklich belegten Startauftrag gilt der [Erstplan-Ablauf des Workflowvertrags](../core-shared/references/workflow-contract.md#handoff-abgeleitete-planungsbefugnis-und-erstplanfreigabe): genau eine `Draft`-Datei, unabhängiges Qualitäts- und Deckungsreview sowie vollständige Anzeige; danach `Confirmed`, wenn der Originalauftrag oder eine andere gültige Freigabe die Planwirkung deckt. Bei fehlendem Originalauftrag, fehlender Deckung oder ungedeckter Wirkung bleibt der Draft bis zur ausdrücklichen Nutzerfreigabe bestehen. Alte Etappenausführungsfreigabe, bloße Planungsbefugnis, Review-pass, Anzeige oder Schweigen allein geben den Plan nicht frei. Technische Ersatzplanung und reguläre Erstplanung ohne Etappenbindung folgen unverändert ihren bisherigen Regeln. Bloße Planerstellung startet keine Ausführung.

Prüfe tragende Annahmen früh gemäß „Unsicherheit früh prüfen“ im Workflowvertrag; bei wegbestimmender offener Unsicherheit plane ausschließlich den Erkenntnisschritt. Belege auch bei Planreview-pass im Abschnitt `## Planreview` den Gesamtweg gegen die einfachste Alternative, erreichbare Voraussetzungen je Pflichtcheck und die sinnvolle Aufgabenverteilung samt exaktem Inhaltsbezug zur geprüften Fassung; eine Sitzungs-ID allein genügt nicht.

## Unverändertes `plan/v1`-Kernformat

```yaml
schema: plan/v1
status: Confirmed

tasks:
  - id: T01
    title: Kurzer, ergebnisorientierter Titel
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

Ergänze Ziel, Nicht-Ziele, Rahmenbedingungen, bestätigte Entscheidungen, knappe Researchbefunde und Risiken als Markdown um diesen einen Graphen, nicht als konkurrierende Schemas oder Statusquellen.

## Übergabe

Beende den bestätigten Plan mit:

```text
Nächster Workflow: core-execute
Eingabe: <exakter Pfad dieses bestätigten Plans>
Rahmenbedingungen: <relevante bestätigte Planabschnitte>
```

Bei ausdrücklich neu gestarteten Etappen übernimmt `core-execute` intern in derselben Hauptsitzung den exakten Pfad; es sucht nicht nach einem vermeintlich neuesten Plan. Plan- und Umsetzungsreview bleiben jeweils in frischem Kontext. Bei gedeckter Etappenarbeit übergib nach unabhängiger Qualitäts- und Deckungsprüfung, vollständiger Anzeige, `Confirmed` und korrekter Indexbindung intern ohne neue Nutzerantwort an `core-execute` gemäß dem Erstplan-Ablauf des Workflowvertrags. Fehlt Deckung, bleibt der Draft unverknüpft bis zur konkreten Nutzerentscheidung; Nur-Planen und die übrigen Stopgrenzen gelten weiter.

## Abschluss und Fehlerfälle

- **completed:** Genau ein bestätigter `plan/v1` liegt am vereinbarten Pfad, alle statischen Invarianten sind belegt und die Übergabe ist eindeutig.
- **partial:** Ein prüfbarer Entwurf liegt im Arbeitskontext vor, aber Bestätigung oder nicht materielle Evidenz fehlt; es wurde kein bestätigter Plan geschrieben.
- **blocked:** Eine materielle Entscheidung, Autorisierung, erforderliche Providerfähigkeit oder sichere Prüfung fehlt.
- **failed:** Planerzeugung oder Validierung ist fehlgeschlagen; nenne Ursache, betroffene Invarianten und verbleibende Dateien.

Ändere keinen Produktcode, schreibe keinen Runstatus und starte keine Implementierungsagenten; der Planreview-Dispatch ist die einzige Ausnahme.
