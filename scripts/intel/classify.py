"""
Intelligenz: Meeting-Einordnung.

Ordnet Meetings nach Unternehmen ein (Jerich Transport, Müllex, RMM), basierend auf
Stichwörtern im Meeting-Titel. Fällt zusätzlich auf das Team-Register zurück, sobald
dort Mitarbeiter mit Abteilung/Unternehmen hinterlegt sind. Ohne Treffer landet ein
Meeting im "general"-Topf.

Aufruf:
    python scripts/intel/classify.py                  # nur unklassifizierte Meetings
    python scripts/intel/classify.py --reclassify     # alles neu einordnen
"""

import json
import argparse
from pathlib import Path
from datetime import datetime, timezone

# Import aus dem Schwester-Modul
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from db import get_connection

# Titel-Stichwörter je Unternehmen der Gruppe
COMPANY_KEYWORDS = {
    "jerich-transport": ["jerich", "transport"],
    "muellex": ["müllex", "muellex"],
    "rmm": ["rmm", "restmüllmanagement", "restmuellmanagement"],
}


def _classify_by_company(title: str) -> str | None:
    """Meeting-Titel gegen die Unternehmens-Stichwörter prüfen."""
    title_lower = title.lower()
    for stream, keywords in COMPANY_KEYWORDS.items():
        for kw in keywords:
            if kw in title_lower:
                return stream
    return None


def classify_meeting(conn, meeting: dict, department_streams: dict) -> dict:
    """Ein einzelnes Meeting nach Unternehmen/Stream einordnen.

    Args:
        conn: Datenbank-Verbindung
        meeting: Dict mit participants, title, meeting_id
        department_streams: Abteilung -> Stream-Label aus dem Team-Register.
            Leer, solange niemand im Register eingetragen ist.

    Returns:
        {"stream": str, "call_type": str, "reason": str}
    """
    participants_json = meeting.get("participants", "")
    title = (meeting.get("title") or "").strip()

    # Teilnehmer parsen
    try:
        participants = json.loads(participants_json) if participants_json else []
    except (json.JSONDecodeError, TypeError):
        participants = []

    # Jeden Teilnehmer im Team-Register nachschlagen
    staff_found = []
    external_found = []

    for p in participants:
        email = None
        name = None
        if isinstance(p, dict):
            email = p.get("email", "")
            name = p.get("name", "")
        elif isinstance(p, str):
            if "@" in p:
                email = p
            else:
                name = p

        if email:
            row = conn.execute(
                "SELECT * FROM staff_registry WHERE LOWER(email) = LOWER(?)",
                (email.strip(),)
            ).fetchone()
            if row:
                staff_found.append(dict(row))
            else:
                external_found.append({"email": email, "name": name or email})
        elif name:
            row = conn.execute(
                "SELECT * FROM staff_registry WHERE LOWER(name) = LOWER(?)",
                (name.strip(),)
            ).fetchone()
            if row:
                staff_found.append(dict(row))
            else:
                external_found.append({"name": name})

    # Call-Typ bestimmen (unabhängig von Unternehmens-Erkennung)
    staff_count = len(staff_found)
    external_count = len(external_found)

    if staff_count >= 2 and external_count == 0:
        call_type = "team_meeting"
    elif staff_count >= 1 and external_count >= 1:
        call_type = "one_on_one"
    elif staff_count == 0 and external_count >= 2:
        call_type = "external"
    else:
        call_type = "meeting"

    # 1. Vorrang: Team-Register, wenn dort schon Abteilungen/Unternehmen hinterlegt sind
    if department_streams and staff_found:
        dept = staff_found[0].get("department", "general")
        stream = department_streams.get(dept, dept)
        staff_names = [s["name"] for s in staff_found]
        return {"stream": stream, "call_type": call_type,
                "reason": f"team_register:{dept} teilnehmer:{', '.join(staff_names)}"}

    # 2. Fallback: Unternehmen aus dem Meeting-Titel erkennen
    if title:
        company_stream = _classify_by_company(title)
        if company_stream:
            return {"stream": company_stream, "call_type": call_type,
                    "reason": f"titel_unternehmen:{title[:60]}"}

    # 3. Kein Treffer
    return {"stream": "general", "call_type": call_type, "reason": "kein_unternehmen_erkannt"}


def get_department_streams(conn) -> dict:
    """Abteilung -> Stream aus dem Team-Register bauen.

    Leer, solange niemand im Register steht. Sobald Team-Mitglieder mit
    `department` (z.B. jerich-transport, muellex, rmm) eingetragen sind,
    hat das Register Vorrang vor der Titel-Erkennung.
    """
    rows = conn.execute(
        "SELECT DISTINCT department FROM staff_registry WHERE is_active = 1"
    ).fetchall()
    if not rows:
        return {}
    return {row["department"]: row["department"] for row in rows}


def classify_all(conn, reclassify: bool = False) -> int:
    """Alle (oder nur unklassifizierten) Meetings einordnen. Gibt die Anzahl zurueck."""
    department_streams = get_department_streams(conn)

    if reclassify:
        cursor = conn.execute("SELECT meeting_id, title, participants FROM meetings")
    else:
        cursor = conn.execute(
            "SELECT meeting_id, title, participants FROM meetings WHERE stream IS NULL"
        )

    meetings = [dict(row) for row in cursor.fetchall()]
    if not meetings:
        print("Keine Meetings zu klassifizieren.")
        return 0

    now = datetime.now(timezone.utc).isoformat()
    count = 0
    streams_summary = {}

    for meeting in meetings:
        result = classify_meeting(conn, meeting, department_streams)
        conn.execute(
            "UPDATE meetings SET stream = ?, call_type = ?, classified_at = ? "
            "WHERE meeting_id = ?",
            (result["stream"], result["call_type"], now, meeting["meeting_id"])
        )
        streams_summary[result["stream"]] = streams_summary.get(result["stream"], 0) + 1
        count += 1

    conn.commit()

    print(f"{count} Meetings klassifiziert:")
    for stream, ct in sorted(streams_summary.items()):
        print(f"  {stream}: {ct}")

    return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Meetings nach Unternehmen/Abteilung einordnen")
    parser.add_argument("--reclassify", action="store_true",
                        help="Alles neu einordnen, nicht nur unklassifizierte")
    args = parser.parse_args()

    conn = get_connection()
    classify_all(conn, reclassify=args.reclassify)
    conn.close()
