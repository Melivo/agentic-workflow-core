# Git, History und Ownership

Lade dies für Branches, Commits, Pull Requests, Rebase/Merge, Tags oder Release-Baselines. Git verändert Index, lokale History und ggf. Remote-Refs; prüfe Status und Scope unmittelbar vor jeder autorisierten Operation.

## Vor der Aktion

- Lies aktuellen Branch, Upstream, Ahead/Behind-Stand, gestagte/ungestagte/unversionierte Dateien, Konflikte und passende Historie. Gezielte Git-CLI-Beobachtungen: git status --short --branch, git diff --stat, git diff --cached --stat und git log --oneline -10.
- Prüfe Projektregeln in CONTRIBUTING, Commit-Hooks, Branchschutz, Pull-Request-Vorlagen und gegebenenfalls CODEOWNERS. Ownership-Dateien zeigen Zuständigkeit, nicht automatisch Freigabe.
- Lies relevante Diffs; suche in vorgeschlagenen Pfaden nach versehentlich enthaltenen Secrets, ohne Werte auszugeben. Bewahre fremde Änderungen und unversionierte Dateien.
- Zerlege jede gewünschte Wirkung: Commit, Branch, Merge, Rebase, Push, Tag und Release sind getrennte Autorisierungen. „Fertig“ oder „veröffentlichen“ ist ohne eindeutiges Ziel keine zusätzliche Freigabe.

## Commit und PR

Verwende vorhandene Commitkonventionen. Conventional Commits sind geeignet, wenn das Repository sie verlangt oder verwendet: übliche Struktur type(scope): summary; Typen, Scope, Sprache, Ticketbezug und Breaking-Change-Form folgen den lokalen Regeln. Teile Änderungen nach logisch unabhängigem Zweck, nicht allein nach Dateizahl. Lies den vollständig gestagten Diff, stage ausschließlich benannte Pfade und umgehe keine Hooks. Commit-only endet strikt mit dem lokalen Commit. Push oder PR erfolgen ausschließlich bei aktueller ausdrücklicher Freigabe für genau diese Wirkung und ihr Ziel; Projektkonventionen bestimmen das Verfahren, nicht die Freigabe.

Vor PR: vergleiche Basis und Head, prüfe betroffene Tests, Konflikte, Ownership und erforderliche Checks. PR-Beschreibung benennt Zweck, relevante Risiken, Prüfungen und bekannte Einschränkungen. Ein grüner Teilcheck ersetzt keine erforderliche CI.

## Begrenzte Task- und Korrekturcommits

Nur eine separate ausdrückliche SCM-Freigabe für die geprüften Dateiänderungen
ermöglicht Staging und Commit; Umsetzung oder Review-pass genügt nicht.
Ohne Freigabe bleiben Index und History unverändert. Prüfe vor jeder Mutation
Ausgang, letzten belegten Stand, aktuelle Diffs und Pfadzuordnung. Überlappende
oder nicht eindeutig eigene Pfade blockieren: auch fremde Teiländerungen in
einer sonst eigenen Datei werden nicht mitgenommen. Fremdes Staging und fremde
Arbeitsbaumänderungen bleiben erhalten; kein Stash, Reset oder Umstagen fremder
Pfade als Hilfsschritt. Konflikte, laufender Merge/Rebase oder Drift stoppen.

Nach Integration und erfolgreichen betroffenen Checks nutze native Git-Befehle
mit exakt benannten literalen Dateipfaden, keine Verzeichnis-/Wildcardauswahl:

1. Prüfe `git --literal-pathspecs diff HEAD -- <pfade>` und den vollständigen
   gestagten Diff getrennt. Neue Dateien lies zusätzlich vor dem Staging.
   Ohne Dateiänderung entsteht kein Commit; kein leerer Commit.
2. Erst nach Freigabe: `git --literal-pathspecs add -- <pfade>`.
   Prüfe `git --literal-pathspecs diff --cached -- <pfade>` gegen den geprüften
   Inhalt und `git --literal-pathspecs diff -- <pfade>` auf erneute Drift.
3. Committe ausschließlich diese Pfade mit
   `git --literal-pathspecs commit --only -m <nachricht> -- <pfade>`.
   `--only` nimmt deren aktuellen Arbeitsbauminhalt, nicht bloß den geprüften
   Index; bei Inhaltsdrift stoppe und prüfe neu. Ein bloßes `git commit` würde
   fremdes Staging einschließen. Keine Hooks umgehen.
4. Lies Commit-ID, Elterncommit und tatsächliche Commitpfade frisch zurück
   (`git rev-parse HEAD`, `git rev-parse HEAD^`,
   `git diff-tree --no-commit-id --name-only -r -z HEAD`) und vergleiche mit
   Freigabe und vorherigem HEAD. Prüfe fremde Indexeinträge und Arbeitsbaumdaten
   gegen den Ausgang sowie den neuen Git-Stand; Abweichungen ergeben kein Pass.
   Nach Fehlern erst Zustand erheben, nicht blind wiederholen oder zurücksetzen.

Korrekturen bleiben neue additive Commits: Nachricht und Taskresultat nennen
Befundreferenz und betroffene Task-IDs; kein automatischer Amend oder
History-Rewrite. Dokumentiere im vorhandenen Taskresultat Freigabequelle,
geprüfte Pfade/Checks, Commit-ID, Elterncommit und verbleibenden Fremdstand.
Ohne Freigabe oder Änderung steht dort „nicht ausgeführt“ mit Grund.
Die Quellenprüfung belegt diese Regeln; isolierte native Git-Tests belegen nur
das Git-Verhalten, weder Agentenbefolgung noch einen Workflow-Runner.

## History und Remote

- Branch-/Worktree-/Merge-/Rebase-Ziel und ausgeschlossene Refs vorab konkret benennen.
- Bei nicht-fast-forward Push: Remotezustand lesen und Divergenz lokal integrieren; nicht mit Force wiederholen.
- Rebase, Amend, Reset, Clean, Restore mit Datenverlust, Force-Push, Branch-/Taglöschung und Hook-Umgehung sind besonders destruktiv und benötigen gesonderte genaue Freigabe. Geteilte/publizierte History nicht still umschreiben.
- Bei Konflikten beide fachlichen Absichten erhalten, Konfliktstellen und betroffene Dateien nachvollziehen und betroffene Checks nach Lösung erneut ausführen. Konfliktmarker oder unklare Semantik bedeuten Stopp, nicht automatisches ours/theirs.
- Push verifiziert den ausdrücklich benannten Remote und Ref sowie verbleibende lokale Abweichungen. Tagerstellung, Tag-Push und Provider-Release nicht zusammenfassen.

## Read-only-Arbeitsstand

Für Start-, Resume- und Reviewbelege verwende `git_work_state.py` aus dem
Nachbarbundle `core-shared` oder einen gleichwertigen Read-only-Nachweis.
Der Shared-Guide `../../core-shared/AGENTS.md`
besitzt CLI, Felder, Fehlerfälle und Vergleichsgrenzen. HEAD, Index und
Arbeitsbaum einschließlich nicht ignorierter unversionierter Inhalte bleiben
getrennt; Statusliste oder Branchname allein sind kein Inhaltsbeleg.
Die Erhebung autorisiert weder Staging noch Commit und bewahrt fremde Zustände.
Nicht beobachtbare Zustände oder ungeklärte Fremddrift ergeben kein Pass.

## Baselines und Ergebnis

Für Release-Baselines Version, Basis-Commit, Zielbranch, Tagmuster und vorhandene Releaseautomation aus Projektquellen ableiten. Tags/Releaseartefakte nicht aus dem Branch allein vermuten. Nach jeder Mutation Status, Diffs, Commit-ID, lokale/Remote-Refs und ggf. Providerstatus frisch prüfen. Berichte nur beobachtete Wirkungen; fehlende Remote-/CI-Zugriffe als Evidenzlücke nennen.
