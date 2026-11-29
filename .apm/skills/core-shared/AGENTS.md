# Gemeinsame Core-Verträge

## Purpose

Gemeinsame Verträge und Vorlagen für die Core-Workflows bündeln.

## Ownership

Dieser Bereich besitzt `references/`, `assets/` und den Read-only-Helfer
`scripts/git_work_state.py` für gemeinsame Grenzen.
[SKILL.md](SKILL.md) ist nur der interne Index; konkrete Abläufe und
Fachmethodik bleiben bei den konsumierenden Skills.

## Local Contracts

- [Workflowvertrag](references/workflow-contract.md): Freigaben und Scope,
  einschließlich Etappenstart, Resume, Planreview, vorbestätigter
  Entwurfsprüfung für Ziel und Etappen sowie Alignment nur auf ausdrücklichen
  Auftrag.
- [Artefaktvertrag](references/artifact-contract.md): Formate und Eigentümer, einschließlich request.md und unterscheidbarer Run-Eingangsreferenzen.
- [Toolrouting](references/tool-routing.md): Provider- und
  Fallbackgrenzen sowie die gemeinsame Auswahlregel für ergänzende
  Fachmethoden. [Core Research](../core-research/SKILL.md) besitzt die beiden
  Recherchemodi; Toolrouting wählt Fähigkeit und Provider getrennt von der
  Quellenqualität.
- [Verifikation](references/verification.md): Nachweise, Reviewgrenzen und bedarfsabhängige
  Messvergleich-Klarstellung.
- [TypeSafe-Vertrag](references/typesafe-contract.md): Bewertungs-, Planvergleichs- und Datenprotokollgrenzen; regulärer minimierter Beobachtungsversuch bei jedem Core-Planreview, ohne Produktblockade bei offener Beobachtung. Der optionale Harness-MCP-Weg ist eine bedingte Fähigkeit, keine globale Setup-Pflicht.
- [Third-Party-Notices](THIRD_PARTY_NOTICES.md): gepinnte fremde Quellen und vollständige
  Lizenztexte der Vertragsübernahmen, derzeit die OMA-Messvergleich-Adaption.
- [Benutzeranweisungen](references/user-instructions-contract.md): sichere
  Änderungen an manuellen Anweisungen.
- [Methodenerhalt](references/method-preservation.md): bedingter Referenzindex
  für übernommene Methoden, Rechtegrenzen und Nichtübernahmen.
- [Projektdokumentation und DOX](references/workflow-contract.md#projektdokumentation-und-dox):
  gemeinsame Dokumentationsabdeckung, Baumprüfung und Setupgrenzen.

## Work Guidance

Vertragsänderungen mit den betroffenen Verbrauchern und Vorlagen abgleichen.
Katalog und Assets sind kein Plan-, Run- oder Statusspeicher. Fachmethodik
nicht in den gemeinsamen Index verschieben.

Toolrouting begrenzt native Projektermittlung auf Pfad-/Namenssuche vor
Projektzuordnung; bekannte Projekte behalten ihre Providerfolge und die
Home-Ausnahme bleibt separat. Serena-Readiness ist rein lesend, keine
Einrichtungs- oder Sprachabgleichfreigabe.

## Git-Arbeitsstand: Skriptvertrag

`scripts/git_work_state.py` benötigt nur Python 3.8+ und Git mit
`--no-optional-locks` und `--no-lazy-fetch`; fehlende Unterstützung stoppt.
Lazy Fetch, Replace-Objekte und Fsmonitor sind für die Erhebung ausgeschaltet.
Execute und Review
lösen vom Verzeichnis ihres jeweils geladenen `SKILL.md` das Nachbarbundle
`../core-shared/scripts/git_work_state.py` auf; niemals einen Producerpfad im
Verbraucherprojekt voraussetzen. Aufruf mit absolut aufgelöstem Skriptpfad:

```text
python -B <helper> snapshot --repo <repository-root>
python -B <helper> compare --before <start.json> --after <current.json>
python -B <helper> compare --before <last> --after <now> --allow-path <path>
```

Der Helfer schreibt nur JSON auf stdout; Umleitung und Evidenzablage gehören
dem aufrufenden Runowner. Keine Git-Schreiboperation, Inhaltsausgabe oder
Workflowsteuerung. Exit 0 bedeutet beobachtbar beziehungsweise akzeptierter
Vergleich, 1 unerwartete Drift, 2 nicht zuverlässig prüfbar; nur 0 erlaubt
Wiederverwendung nach fachlicher Zuordnungsprüfung.

`git-work-state/v1` enthält `head`, `git_index_sha256` (SHA-256 der physischen
Git-Indexdatei; null bei fehlendem Index), `status_b64` als Diagnose und `paths`.
Je Pfad: `path_b64` (projektrelative Rohpfadbytes), `head` als
`{mode, oid}` oder null, `index` als `{mode, oid, stage}` oder null,
`untracked` und `worktree` als `{kind, mode, sha256}` oder
`{kind: missing}`. Modi sind oktale Strings; Dateibytes und Symlinkzielbytes
werden unverändert gehasht. `fingerprint` ist SHA-256 des übrigen Objekts als
sortiertes kompaktes ASCII-JSON, ohne Zeitstempel oder absoluten Projektpfad.
Er ist nicht der Hash der formatierten Manifestdatei.

Zwei vollständige Beobachtungen müssen übereinstimmen. Fehlendes HEAD,
Konfliktstages, Gitlinks/Submodule, Sonderdateien, unsichere Pfade,
Lese-/Gitfehler und beobachtete Nebenläufigkeit liefern kein Pass.
Ignorierte unversionierte Dateien liegen außerhalb der Erhebung und benötigen
bei Prüfrelevanz separate Evidenz; keine künstliche Vollabdeckung behaupten.
Die Beobachtung ist kein Dateisystem-Lock und keine atomare Transaktion:
Schreiber während Erhebung und Vergleich ausschließen.

`compare` akzeptiert auch die native Ersterfassung mit denselben Feldern ohne
Schema/Fingerprint. Es vergleicht Zustände feldweise, nicht Serialisierungshashes,
und liefert Schnittmenge, hinzugefügte/entfernte Pfade sowie Vorher/Nachher je
Änderung als B64-Identitäten. Wiederholtes `--allow-path` erlaubt nur exakt
benannte Arbeitsbaum-/Pfadmengenänderungen, niemals HEAD- oder Indexdrift.
Erlaubte Pfade sind kein Eigentumsbeleg; der Owner muss jeden Übergang anhand
des Taskresultats zuordnen. Ohne Ausnahme gilt nur identischer Zustand.

## Verification

Bestehende Vertragsprüfungen: `mise run check` aus der Repositorywurzel.
Die betroffenen Gruppen stehen in
[ci_contract_targets.json](https://github.com/Melivo/agentic-workflow-core/blob/main/scripts/ci_contract_targets.json).

## Child DOX Index

- No child DOX guides.
