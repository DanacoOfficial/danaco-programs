#!/bin/bash
# skill: diff
# danaco-id: danaco-id-0689
# program: diff
# plik: scripts/zrob-latke.sh
# Użycie: bash zrob-latke.sh STARY NOWY WYNIK.patch [WZORZEC_WYKLUCZENIA...]
# Tworzy łatkę unified poleceniem diff -ruN z dwóch katalogów i sprawdza ją na kopii katalogu STARY: po zastosowaniu
# patch -p1 kopia musi być identyczna z katalogiem NOWY. STARY i NOWY to nazwy katalogów bez ukośników i ścieżek
# (łatka ma wtedy dokładnie jeden człon prefiksu, który zdejmuje -p1). Wypisuje latka-poprawna, katalogi-identyczne
# albo komunikat błędu; kod wyjścia 0 oznacza sukces, 2 błąd.
set -u

stary="${1:?podaj katalog STARY}"
nowy="${2:?podaj katalog NOWY}"
wynik="${3:?podaj plik wynikowy .patch}"
shift 3

case "$stary$nowy" in
    */*) echo "STARY i NOWY musza byc nazwami katalogow bez ukosnikow" >&2; exit 2 ;;
esac

wykluczenia=()
for wzorzec in "$@"; do
    wykluczenia+=(-x "$wzorzec")
done

LC_ALL=C diff -ruN ${wykluczenia[@]+"${wykluczenia[@]}"} "$stary" "$nowy" > "$wynik"
kod=$?
if [ "$kod" -gt 1 ]; then
    echo "diff zakonczyl sie bledem, kod $kod" >&2
    exit 2
fi
if [ "$kod" -eq 0 ]; then
    echo katalogi-identyczne
    exit 0
fi

wynik_bezwzgledny="$(cd "$(dirname "$wynik")" && pwd)/$(basename "$wynik")"
roboczy="$(mktemp -d)"
trap 'rm -rf "$roboczy"' EXIT
cp -a "$stary" "$roboczy/$stary"
(cd "$roboczy/$stary" && patch -p1 -s < "$wynik_bezwzgledny") || { echo "patch odrzucil latke" >&2; exit 2; }
if LC_ALL=C diff -rq ${wykluczenia[@]+"${wykluczenia[@]}"} "$roboczy/$stary" "$nowy" > /dev/null; then
    echo latka-poprawna
else
    echo "latka nie odtwarza katalogu NOWY" >&2
    exit 2
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `diff` · danaco-id-0689 · plik `scripts/zrob-latke.sh`
