#!/bin/bash
# skill: radicale
# danaco-id: danaco-id-0330
# program: radicale
# plik: scripts/zapytanie-zakres.sh
# Użycie: bash zapytanie-zakres.sh URL_KOLEKCJI UZYTKOWNIK HASLO OD DO
# Wysyła REPORT calendar-query z filtrem time-range (daty w formacie RRRRMMDDTGGMMSSZ) i wypisuje liczbę pozycji
# kalendarza, których zdarzenia mieszczą się w przedziale. Hasło podawaj ze zmiennej, nie z literału w historii powłoki.
set -eu

kolekcja="${1:?podaj adres kolekcji, na przyklad http://127.0.0.1:PORT/jan/kal/}"
uzytkownik="${2:?podaj uzytkownika}"
haslo="${3:?podaj haslo}"
od="${4:?podaj poczatek przedzialu}"
do_="${5:?podaj koniec przedzialu}"

zapytanie='<C:calendar-query xmlns:D="DAV:" xmlns:C="urn:ietf:params:xml:ns:caldav"><D:prop><D:getetag/></D:prop>
<C:filter><C:comp-filter name="VCALENDAR"><C:comp-filter name="VEVENT">
<C:time-range start="'"$od"'" end="'"$do_"'"/></C:comp-filter></C:comp-filter></C:filter></C:calendar-query>'

curl -s -u "$uzytkownik:$haslo" -X REPORT -H 'Depth: 1' -H 'Content-Type: application/xml' --data "$zapytanie" "$kolekcja" \
    | grep -o '<response>' | wc -l

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `radicale` · danaco-id-0330 · plik `scripts/zapytanie-zakres.sh`
