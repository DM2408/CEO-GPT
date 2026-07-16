# CEO-GPT Historie

> Zeitliches Logbuch aller Arbeiten in diesem CEO-GPT. Wird jede Session aktualisiert.
> Neueste Einträge oben. Jeder Eintrag hat Datum, Titel und Bullet Points.
>
> **So läuft's:** Wenn du `/commit` nach einer sinnvollen Arbeit ausführst, trägt dein
> Mitarbeiter hier automatisch ein. Du musst diese Datei nicht selbst schreiben.

---

## 2026-07-16

### Absicherung installiert

- Git eingerichtet, CEO-GPT als Repository initialisiert
- `.gitignore` und `.env.example` angelegt, Anthropic-Key für Hintergrund-Automatisierung gesetzt
- Erster Commit gemacht, mit GitHub verbunden (`github.com/DM2408/CEO-GPT`, privat) und gepusht
- Doku-System (`docs/`) und `/commit` Befehl aufgesetzt

### Kontext für Unternehmensgruppe aufgebaut

- Drei Unternehmen strukturiert: Jerich Transport, Müllex, RMM (`context/group/`, `context/jerich-transport/`, `context/muellex/`, `context/rmm/`)
- Bilanzdaten 2020–2024 aus firmenabc.at recherchiert und in `current-data.md` sowie die einzelnen `overview.md` eingebaut
- `CLAUDE.md` auf die Unternehmensgruppe personalisiert, `/prime` auf neue Kontext-Struktur angepasst

### Daten-Modul pausiert

- Workshop ergab: BMD (Buchhaltung), CS-Transport (Jerich), rona:systems (Müllex) und "360 Grad" (RMM) haben keine einfach zugänglichen APIs
- Entschieden, das Modul zurückzustellen, bis Anbieter-Rückmeldungen zu API/Export-Möglichkeiten da sind

### Intelligenz-Modul mit Fireflies eingerichtet

- Python 3.12 über pyenv nachgezogen (Homebrew brauchte Admin-Rechte, die nicht verfügbar waren)
- Fireflies-Meeting-Sammler angebunden, verifiziert und getestet (`scripts/intel/`)
- Meetings werden automatisch nach Unternehmen getaggt (Jerich Transport/Müllex/RMM), erkannt über Stichwörter im Titel
- Automatischer Sammel-Lauf alle 4 Stunden über macOS launchd eingerichtet
- Slack/Teams-Chat bewusst ausgelassen: Teams-Chat-Anbindung über Microsoft Graph API bräuchte IT-Freigabe (Admin Consent), kein Self-Service möglich

## Test

### Absicherung Test
- Den /commit Ablauf getestet
