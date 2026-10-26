# skill: python-komunikacja
# danaco-id: danaco-id-0322
# program: python-komunikacja
# plik: scripts/utworz_wydarzenie.py
"""Tworzy plik .ics ze zdarzeniem w strefie Europe/Warsaw, opcjonalnie cyklicznym i jako zaproszenie.
Użycie: python-komunikacja utworz_wydarzenie.py WYJSCIE.ics "TYTUŁ" RRRR-MM-DDTGG:MM MINUTY [RRULE] [--zaproszenie ORGANIZATOR UCZESTNIK]
RRULE w zapisie iCalendar, np. FREQ=WEEKLY;COUNT=4. Z --zaproszenie dodaje METHOD:REQUEST, ORGANIZER i ATTENDEE."""
import sys
import uuid
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from icalendar import Calendar, Event, vCalAddress, vRecur

W = ZoneInfo("Europe/Warsaw")


def main():
    arg = sys.argv[1:]
    zaproszenie = None
    if "--zaproszenie" in arg:
        i = arg.index("--zaproszenie")
        zaproszenie = arg[i + 1:i + 3]
        arg = arg[:i]
    wyjscie, tytul, poczatek, minuty = arg[:4]
    start = datetime.fromisoformat(poczatek).replace(tzinfo=W)
    kal = Calendar()
    kal.add("prodid", "-//Danaco//python-komunikacja//PL")
    kal.add("version", "2.0")
    ev = Event()
    ev.add("uid", f"{uuid.uuid4()}@danaco")
    ev.add("summary", tytul)
    ev.add("dtstart", start)
    ev.add("dtend", start + timedelta(minutes=int(minuty)))
    ev.add("dtstamp", datetime.now(ZoneInfo("UTC")))
    if len(arg) > 4:
        ev.add("rrule", vRecur.from_ical(arg[4]))
    if zaproszenie:
        kal.add("method", "REQUEST")
        ev.add("organizer", vCalAddress(f"mailto:{zaproszenie[0]}"))
        uczestnik = vCalAddress(f"mailto:{zaproszenie[1]}")
        uczestnik.params["rsvp"] = "TRUE"
        ev.add("attendee", uczestnik)
    kal.add_component(ev)
    kal.add_missing_timezones()
    with open(wyjscie, "wb") as f:
        f.write(kal.to_ical())
    print(f"zapisano {wyjscie}")


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-komunikacja` · danaco-id-0322 · plik `scripts/utworz_wydarzenie.py`
