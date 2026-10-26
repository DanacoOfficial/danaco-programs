#!/usr/bin/env bash
# skill: apt
# danaco-id: danaco-id-1215
# program: apt
# plik: scripts/podsumuj-symulacje.sh
# Podsumowuje symulację aktualizacji (LC_ALL=C apt-get -s upgrade albo dist-upgrade): liczby, poprawki
# bezpieczeństwa, pakiety odroczone (phasing) i wstrzymane (kept back) oraz lista zmian wersji.
# Użycie: LC_ALL=C apt-get -s upgrade | podsumuj-symulacje.sh
set -euo pipefail
awk '
  /^Inst / {
    pakiet = $2; stara = "nowy"; nowa = ""; zrodlo = ""
    if ($3 ~ /^\[.*\]$/) stara = substr($3, 2, length($3) - 2)
    if (match($0, /\([^)]*\)/)) { n = split(substr($0, RSTART + 1, RLENGTH - 2), p, " "); nowa = p[1]; zrodlo = p[2]; sub(/,$/, "", zrodlo) }
    inst++
    if (stara == "nowy") nowe++
    if ($0 ~ /-security/) bezp++
    wiersz[inst] = sprintf("  %-32s %s -> %s  (%s)%s", pakiet, stara, nowa, zrodlo, ($0 ~ /-security/) ? "  [bezpieczeństwo]" : "")
    next
  }
  /^Remv / { usun++; next }
  /deferred due to phasing:$/ { sekcja = "odroczone"; next }
  /have been kept back:$/ { sekcja = "wstrzymane"; next }
  /^  / && sekcja != "" { for (i = 1; i <= NF; i++) lista[sekcja] = lista[sekcja] " " $i; ile[sekcja] += NF; next }
  { sekcja = "" }
  END {
    if (NR == 0) { print "brak wejścia: przekaż wynik LC_ALL=C apt-get -s upgrade"; exit 2 }
    printf "do zainstalowania: %d (nowe pakiety: %d)\n", inst, nowe
    printf "poprawki bezpieczeństwa: %d\n", bezp
    printf "do usunięcia: %d\n", usun
    printf "odroczone (phasing): %d%s\n", ile["odroczone"], lista["odroczone"] ? ":" lista["odroczone"] : ""
    printf "wstrzymane (kept back): %d%s\n", ile["wstrzymane"], lista["wstrzymane"] ? ":" lista["wstrzymane"] : ""
    for (i = 1; i <= inst; i++) print wiersz[i]
  }'

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `apt` · danaco-id-1215 · plik `scripts/podsumuj-symulacje.sh`
