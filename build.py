"""Build london-watch.ics from events.json. Needs: pip install icalendar

All-day entries use YYYY-MM-DD with an inclusive end date.
Timed entries use UTC, e.g. 2027-02-17T12:00Z.
status: confirmed, tentative or cancelled. An optional "uid" keeps an entry's
identity when its title or date changes.
"""
import json, re
from datetime import date, datetime, timedelta, timezone
from icalendar import Calendar, Event

rows = json.load(open("events.json", encoding="utf-8"))
cal = Calendar()
for k, v in {"prodid": "-//London Watch//EN", "version": "2.0", "method": "PUBLISH",
             "x-wr-calname": "London Watch", "x-published-ttl": "PT12H"}.items():
    cal.add(k, v)
seen = set()
for r in rows:
    timed = "T" in r["start"]
    parse = (lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))) if timed else date.fromisoformat
    start, end = parse(r["start"]), parse(r["end"])
    assert end >= start, r
    uid = r.get("uid") or f"{r['start'][:10]}-{re.sub('[^a-z0-9]+', '-', r['title'].lower()).strip('-')}"
    assert uid not in seen, f"duplicate {uid}"
    seen.add(uid)
    assert r["status"] in ("confirmed", "tentative", "cancelled"), r
    ev = Event()
    ev.add("uid", uid + "@london-watch")
    ev.add("dtstamp", datetime.fromisoformat(r["checked"]).replace(tzinfo=timezone.utc))
    ev.add("dtstart", start)
    ev.add("dtend", end if timed else end + timedelta(days=1))
    ev.add("summary", ("CANCELLED: " if r["status"] == "cancelled" else "") + r["title"])
    ev.add("location", r["location"])
    ev.add("categories", [r["category"]])
    ev.add("description", f"{r['category']}. {r['note']}".strip() + f"\nSource: {r['source']}\nChecked {r['checked']}")
    ev.add("transp", "TRANSPARENT")
    ev.add("status", r["status"].upper())
    cal.add_component(ev)
open("london-watch.ics", "wb").write(cal.to_ical())
print(len(rows), "events")
