# skill: python-komunikacja
# danaco-id: danaco-id-0322
# program: python-komunikacja
# plik: scripts/rozwin_cykliczne.py
"""Rozwija zdarzenia z pliku .ics (także cykliczne RRULE z wyjątkami EXDATE) na terminy w zakresie dat.
Użycie: python-komunikacja rozwin_cykliczne.py PLIK.ics OD RRRR-MM-DD DO RRRR-MM-DD
Wypisuje: początek (ISO, ze strefą), koniec, tytuł — po jednym wierszu na wystąpienie."""
import sys
from datetime import date

import recurring_ical_events
from icalendar import Calendar


def main():
    plik, od, do = sys.argv[1], date.fromisoformat(sys.argv[2]), date.fromisoformat(sys.argv[3])
    with open(plik, "rb") as f:
        kal = Calendar.from_ical(f.read())
    for z in recurring_ical_events.of(kal).between(od, do):
        print(z["DTSTART"].dt.isoformat(), z["DTEND"].dt.isoformat(), str(z.get("SUMMARY", "")), sep="\t")


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-komunikacja` · danaco-id-0322 · plik `scripts/rozwin_cykliczne.py`
