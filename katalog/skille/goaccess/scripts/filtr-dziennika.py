#!/usr/bin/env python3
# skill: goaccess
# danaco-id: danaco-id-1218
# program: goaccess
# plik: scripts/filtr-dziennika.py
# Zawęża dziennik dostępu (Caddy JSON albo COMBINED) do okna dat i hosta przed podaniem go goaccess.
# Dla Caddy opcja --czas-us zamienia ułamkowe sekundy pola duration na całkowite mikrosekundy.
import argparse
import datetime
import json
import re
import sys

MIESIACE = {m: i for i, m in enumerate(
    ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"), start=1)}
DATA_COMBINED = re.compile(r"\[(\d{2})/([A-Za-z]{3})/(\d{4}):(\d{2}):(\d{2}):(\d{2}) ([+-]\d{4})\]")


def czas_graniczny(tekst, koniec_dnia):
    if len(tekst) == 10:
        dzien = datetime.datetime.strptime(tekst, "%Y-%m-%d").replace(tzinfo=datetime.timezone.utc)
        return dzien + datetime.timedelta(days=1) if koniec_dnia else dzien
    czas = datetime.datetime.fromisoformat(tekst)
    return czas if czas.tzinfo else czas.replace(tzinfo=datetime.timezone.utc)


def czas_combined(wiersz):
    m = DATA_COMBINED.search(wiersz)
    if not m or m.group(2) not in MIESIACE:
        return None
    d, mies, r, g, mi, s, strefa = m.groups()
    przesuniecie = datetime.timedelta(hours=int(strefa[1:3]), minutes=int(strefa[3:5]))
    if strefa[0] == "-":
        przesuniecie = -przesuniecie
    return datetime.datetime(int(r), MIESIACE[mies], int(d), int(g), int(mi), int(s),
                             tzinfo=datetime.timezone(przesuniecie))


def main():
    parser = argparse.ArgumentParser(description="Filtr dziennika dostępu przed goaccess")
    parser.add_argument("format", choices=("caddy", "combined"))
    parser.add_argument("plik", nargs="?", default="-", help="plik dziennika albo - (wejście)")
    parser.add_argument("--od", help="początek okna: RRRR-MM-DD albo czas ISO (UTC, gdy bez strefy)")
    parser.add_argument("--do", dest="do_czasu", help="koniec okna: RRRR-MM-DD (cały dzień) albo czas ISO")
    parser.add_argument("--host", help="tylko żądania do tego hosta (Caddy: request.host)")
    parser.add_argument("--czas-us", action="store_true", help="Caddy: duration w mikrosekundach")
    args = parser.parse_args()

    od = czas_graniczny(args.od, False) if args.od else None
    do_czasu = czas_graniczny(args.do_czasu, True) if args.do_czasu else None
    wejscie = sys.stdin if args.plik == "-" else open(args.plik, encoding="utf-8", errors="replace")
    przyjete = pominiete = bledne = 0
    for wiersz in wejscie:
        if not wiersz.strip() or wiersz.startswith("#"):
            continue
        if args.format == "caddy":
            try:
                rekord = json.loads(wiersz)
                czas = datetime.datetime.fromtimestamp(float(rekord["ts"]), datetime.timezone.utc)
            except (ValueError, KeyError, TypeError):
                bledne += 1
                continue
            if args.host and rekord.get("request", {}).get("host") != args.host:
                pominiete += 1
                continue
        else:
            czas = czas_combined(wiersz)
            if czas is None:
                bledne += 1
                continue
        if (od and czas < od) or (do_czasu and czas >= do_czasu):
            pominiete += 1
            continue
        if args.format == "caddy" and args.czas_us and isinstance(rekord.get("duration"), (int, float)):
            rekord["duration"] = int(round(rekord["duration"] * 1_000_000))
            wiersz = json.dumps(rekord, ensure_ascii=False) + "\n"
        sys.stdout.write(wiersz)
        przyjete += 1
    print(f"filtr: przyjęte {przyjete}, pominięte {pominiete}, nieczytelne {bledne}", file=sys.stderr)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `goaccess` · danaco-id-1218 · plik `scripts/filtr-dziennika.py`
