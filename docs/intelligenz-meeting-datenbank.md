# System: Intelligenz-Meeting-Datenbank

> Zieht Meeting-Mitschriften aus Fireflies, taggt sie nach Unternehmen und macht sie durchsuchbar.

## Architektur

```
[Fireflies GraphQL API] --> [collect_fireflies.py] --> [SQLite: data/intel.db] <-- [classify.py taggt nach Unternehmen]
                                                              ^
                                                    [collect_all.py orchestriert, läuft alle 4h via launchd]
```

## Wichtige Dateien

| Datei | Zweck |
|---|---|
| `scripts/intel/db.py` | Datenbank-Schema und Such-/Schreib-Hilfsfunktionen |
| `scripts/intel/collect_fireflies.py` | Zieht Mitschriften über die Fireflies-API |
| `scripts/intel/classify.py` | Taggt Meetings nach Unternehmen (Titel-Stichwörter) oder Team-Register |
| `scripts/intel/collect_all.py` | Orchestrator, läuft alle Sammler und die Einordnung nacheinander |
| `config/com.ceogpt.intelligenz-collect.plist` | launchd-Zeitplan, alle 4 Stunden |
| `data/intel.db` | SQLite-Datenbank (gitignored, lokal) |

## Wie es läuft

1. `collect_all.py` läuft alle 4 Stunden automatisch (launchd) oder manuell
2. `collect_fireflies.py` holt neue Mitschriften der letzten 7 Tage über die Fireflies GraphQL API
3. Neue Meetings werden in `data/intel.db` geschrieben (Tabelle `meetings`)
4. `classify.py` taggt jedes unklassifizierte Meeting: zuerst über das Team-Register (`staff_registry`, falls gepflegt), sonst über Stichwörter im Titel (`jerich`/`transport` → `jerich-transport`, `müllex`/`muellex` → `muellex`, `rmm`/`restmüllmanagement` → `rmm`), sonst `general`

## Konfiguration

| Variable | Zweck | Pflicht |
|---|---|---|
| `FIREFLIES_API_KEY` | Zugriff auf die Fireflies-API | Ja |

## Häufige Aktionen

**Manuell einmal sammeln:**
```bash
.venv/bin/python3 scripts/intel/collect_all.py
```

**Nach einem Meeting suchen:**
```bash
sqlite3 data/intel.db "SELECT title, date, stream FROM meetings WHERE title LIKE '%Stichwort%' ORDER BY date DESC;"
```

**Bei Problemen:**
- Log liegt unter `data/intel-collect.log`
- `launchctl list | grep intelligenz` zeigt, ob der Zeitplan aktiv ist und den letzten Exit-Status
- 401 von Fireflies → Key unter app.fireflies.ai/integrations prüfen/neu generieren

## Abhängigkeiten

- **Braucht:** Python 3.12 (über pyenv, siehe `.python-version`), `requests`, `python-dotenv`, `FIREFLIES_API_KEY` in `.env`
- **Wird genutzt von:** `/prime` (erwähnt die Datenbank als On-Demand-Ressource), zukünftig ggf. ein `/tagestranskript`-Befehl

## Bewusst nicht gebaut

- **Slack/Teams-Chat:** Teams-Chat-Nachrichten über Microsoft Graph API bräuchten organisationsweite Admin-Freigabe (`ChatMessage.Read.All`), kein Self-Service. Zurückgestellt, bis IT das klärt.
- **Team-Register (`staff_registry`):** noch leer, Unternehmens-Tagging läuft aktuell nur über Titel-Stichwörter.

## Historie

| Datum | Änderung |
|---|---|
| 2026-07-16 | Erste Doku, Fireflies-Anbindung mit Unternehmens-Tagging eingerichtet |
