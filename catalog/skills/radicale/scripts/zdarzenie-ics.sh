#!/bin/bash
# skill: radicale
# danaco-id: danaco-id-0330
# program: radicale
# plik: scripts/zdarzenie-ics.sh
# Użycie: bash zdarzenie-ics.sh [PLIK] [UID] [TYTUL] [POCZATEK_UTC]
# Zapisuje poprawne zdarzenie iCalendar z końcami wierszy CRLF (domyślnie zdarzenie.ics, UID test-1@danaco, tytuł Spotkanie,
# początek 20261105T090000Z, koniec godzinę później). Radicale przyjmuje plik poleceniem curl -X PUT --data-binary @PLIK.
set -eu

plik="${1:-zdarzenie.ics}"
identyfikator="${2:-test-1@danaco}"
tytul="${3:-Spotkanie}"
poczatek="${4:-20261105T090000Z}"

dzien="${poczatek%%T*}"
godzina="${poczatek#*T}"
godzina="${godzina%Z}"
if [ "${#poczatek}" -ne 16 ] || [ "${poczatek: -1}" != "Z" ]; then
    echo "POCZATEK_UTC musi miec postac RRRRMMDDTGGMMSSZ" >&2
    exit 2
fi
if [ "$((10#${godzina:0:2}))" -ge 23 ]; then
    echo "godzina poczatku musi byc wczesniejsza niz 23, bo koniec jest godzine pozniej tego samego dnia" >&2
    exit 2
fi
koniec_godzina=$(printf '%02d' $(( 10#${godzina:0:2} + 1 )))
koniec="${dzien}T${koniec_godzina}${godzina:2}Z"

printf '%s\r\n' BEGIN:VCALENDAR VERSION:2.0 'PRODID:-//Danaco//Test//PL' BEGIN:VEVENT "UID:$identyfikator" \
    DTSTAMP:20261001T080000Z "DTSTART:$poczatek" "DTEND:$koniec" "SUMMARY:$tytul" END:VEVENT END:VCALENDAR > "$plik"
echo "zapisano $plik"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `radicale` · danaco-id-0330 · plik `scripts/zdarzenie-ics.sh`
