#!/usr/bin/env bash
# skill: tee
# danaco-id: danaco-id-0224
# program: tee
# plik: scripts/sprawdz-tee.sh
# Sprawdza w katalogu tymczasowym zachowania tee ważne w praktyce: nadpisanie, dopisywanie,
# stderr, kilka plików i kod wyjścia potoku. Każdy wiersz wyniku ma postać "nazwa: wynik".
katalog="$(mktemp -d)"
trap 'rm -r "$katalog"' EXIT

printf 'x' | tee -a "$katalog/a.txt" > /dev/null
printf 'y' | tee "$katalog/a.txt" > /dev/null
[ "$(cat "$katalog/a.txt")" = "y" ] && echo "nadpisanie bez -a: ok"

printf 'a\n' | tee "$katalog/b.txt" > /dev/null
printf 'b\n' | tee -a "$katalog/b.txt" > /dev/null
echo "dopisywanie z -a: $(wc -l < "$katalog/b.txt") wiersze"

{ echo ok; echo blad >&2; } 2> /dev/null | tee "$katalog/c.txt" > /dev/null
echo "stderr bez 2>&1: $(wc -l < "$katalog/c.txt") wiersz w pliku"
{ echo ok; echo blad >&2; } 2>&1 | tee "$katalog/d.txt" > /dev/null
echo "stderr z 2>&1: $(wc -l < "$katalog/d.txt") wiersze w pliku"

echo x | tee "$katalog/e1.txt" "$katalog/e2.txt" > /dev/null
echo "kilka plików: $(cat "$katalog/e1.txt" "$katalog/e2.txt" | wc -l) wiersze"

bash -c 'false | tee /dev/null > /dev/null; echo "kod bez pipefail: $?"'
bash -c 'set -o pipefail; false | tee /dev/null > /dev/null; echo "kod z pipefail: $?"'

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tee` · danaco-id-0224 · plik `scripts/sprawdz-tee.sh`
