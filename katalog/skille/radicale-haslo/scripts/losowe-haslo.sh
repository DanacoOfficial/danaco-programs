#!/bin/bash
# skill: radicale-haslo
# danaco-id: danaco-id-0331
# program: radicale-haslo
# plik: scripts/losowe-haslo.sh
# Użycie: bash losowe-haslo.sh [DLUGOSC]
# Wypisuje losowe hasło o zadanej długości (domyślnie 24, najmniej 12) złożone z liter i cyfr, z /dev/urandom. Wynik kieruj
# do pliku z prawami 600 albo do polecenia radicale-haslo przez potok; nie wpisuj go w argumentach i nie zapisuj w logach.
set -eu

dlugosc="${1:-24}"
case "$dlugosc" in
    ''|*[!0-9]*)
        echo "DLUGOSC musi byc liczba" >&2
        exit 2
        ;;
esac
if [ "$dlugosc" -lt 12 ]; then
    echo "DLUGOSC musi wynosic co najmniej 12" >&2
    exit 2
fi

haslo=""
while [ "${#haslo}" -lt "$dlugosc" ]; do
    haslo="$haslo$(head -c 64 /dev/urandom | tr -dc 'A-Za-z0-9')"
done
printf '%s\n' "${haslo:0:$dlugosc}"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `radicale-haslo` · danaco-id-0331 · plik `scripts/losowe-haslo.sh`
