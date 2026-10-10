#!/bin/bash
# skill: evidence-nowy
# danaco-id: danaco-id-0131
# program: evidence-nowy
# plik: scripts/sprawdz-log-budowy.sh
# Użycie: bash sprawdz-log-budowy.sh build.log
# Evidence kończy npm run build kodem 0 także przy błędach zapytań, więc kod wyjścia nie wystarcza. Skrypt liczy w logu
# błędy zapytań (Error in Query, bez oczekiwanego Parser Error dla zapytań zależnych od filtra) oraz brakujące tabele.
# Kod wyjścia 0 oznacza czysty log, 1 oznacza błędy, 2 brak pliku logu.
set -u

log="${1:?podaj plik logu budowy}"
[ -f "$log" ] || { echo "brak pliku: $log" >&2; exit 2; }

bledy=$(grep 'Error in Query' "$log" | grep -vc 'SELECT clause without selection list' || true)
brak=$(grep -c 'does not exist' "$log" || true)
echo "bledy-zapytan=$bledy brak-tabel=$brak"
[ "$bledy" -eq 0 ] && [ "$brak" -eq 0 ]

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `evidence-nowy` · danaco-id-0131 · plik `scripts/sprawdz-log-budowy.sh`
