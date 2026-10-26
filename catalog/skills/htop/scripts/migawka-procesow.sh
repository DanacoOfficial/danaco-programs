#!/bin/sh
# skill: htop
# danaco-id: danaco-id-0281
# program: htop
# plik: scripts/migawka-procesow.sh
#
# Migawka stanu serwera bez trybu interaktywnego: obciążenie, procesy zużywające CPU i pamięć, dostępna pamięć.
# Zastępuje htop tam, gdzie nie ma terminala. Użycie: migawka-procesow.sh [LICZBA_WIERSZY]

wiersze="${1:-5}"
naglowek=$((wiersze + 1))

echo "== obciazenie =="
echo "watki: $(nproc)"
cat /proc/loadavg

echo "== CPU (srednia od startu procesu) =="
ps -eo pid,user,pcpu,etime,comm --sort=-pcpu | head -n "$naglowek"

echo "== pamiec (RSS w KiB) =="
ps -eo pid,user,rss,comm --sort=-rss | head -n "$naglowek"

echo "== dostepna pamiec =="
LC_ALL=C free -m | awk '/^Mem/ {print "dostepne MB:", $7}'

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `htop` · danaco-id-0281 · plik `scripts/migawka-procesow.sh`
