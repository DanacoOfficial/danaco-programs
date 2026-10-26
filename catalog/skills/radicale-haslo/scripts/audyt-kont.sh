#!/bin/bash
# skill: radicale-haslo
# danaco-id: danaco-id-0331
# program: radicale-haslo
# plik: scripts/audyt-kont.sh
# Użycie: bash audyt-kont.sh PLIK_KONT
# Sprawdza plik kont Radicale: liczbę kont, wiersze niezgodne z formatem login:$2b$ (skrót bcrypt), duplikaty loginów i
# prawa pliku. Wypisuje wiersz kont=N niepoprawnych=M duplikatow=D prawa=P (loginy, nigdy skróty ani hasła). Kod wyjścia 0,
# gdy plik jest poprawny i ma prawa 600; 1, gdy znaleziono niezgodności; 2, gdy brak pliku.
set -u

plik="${1:?podaj plik kont}"
[ -f "$plik" ] || { echo "brak pliku: $plik" >&2; exit 2; }

kont="$(grep -c . "$plik" || true)"
niepoprawnych="$(grep -c -v -E '^[A-Za-z0-9._-]+:\$2[aby]\$[0-9]{2}\$.{53}$' "$plik" || true)"
duplikatow="$(cut -d: -f1 "$plik" | sort | uniq -d | wc -l)"
prawa="$(stat -c %a "$plik")"

echo "kont=$kont niepoprawnych=$niepoprawnych duplikatow=$duplikatow prawa=$prawa"
[ "$niepoprawnych" -eq 0 ] && [ "$duplikatow" -eq 0 ] && [ "$prawa" = "600" ]

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `radicale-haslo` · danaco-id-0331 · plik `scripts/audyt-kont.sh`
