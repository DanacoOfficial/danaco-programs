# skill: python-komunikacja
# danaco-id: danaco-id-0322
# program: python-komunikacja
# plik: scripts/caldav_rezerwacje.py
"""Wzorzec klienta CalDAV: zakłada kalendarz „Rezerwacje”, dodaje dwie wizyty i wyszukuje zakres dat.
Użycie: python-komunikacja caldav_rezerwacje.py URL LOGIN HASLO"""
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

import caldav

W = ZoneInfo("Europe/Warsaw")


def main():
    url, login, haslo = sys.argv[1:4]
    klient = caldav.DAVClient(url=url, username=login, password=haslo)
    osoba = klient.principal()
    kal = osoba.make_calendar(name="Rezerwacje")
    kal.save_event(dtstart=datetime(2026, 10, 12, 10, tzinfo=W), dtend=datetime(2026, 10, 12, 11, tzinfo=W),
                   summary="Wizyta: Anna", uid="wizyta-1@danaco")
    kal.save_event(dtstart=datetime(2026, 11, 3, 9, tzinfo=W), dtend=datetime(2026, 11, 3, 10, tzinfo=W),
                   summary="Wizyta: Piotr", uid="wizyta-2@danaco")
    w_pazdzierniku = kal.search(start=datetime(2026, 10, 1, tzinfo=W), end=datetime(2026, 11, 1, tzinfo=W),
                                event=True, expand=True)
    print("kalendarze:", [k.get_display_name() for k in osoba.calendars()])
    print("pazdziernik:", [str(z.icalendar_component["SUMMARY"]) for z in w_pazdzierniku])


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-komunikacja` · danaco-id-0322 · plik `scripts/caldav_rezerwacje.py`
