#!/usr/bin/env bash
# skill: sar
# danaco-id: danaco-id-1202
# program: sar
# plik: scripts/szczyty-cpu.sh
# Wypisuje N przedziałów z największą zajętością procesora (100 - %idle) z pliku danych sysstat.
# Użycie: szczyty-cpu.sh PLIK_SA [N] ; PLIK_SA to np. /var/log/sysstat/sa09 albo plik z sar -o
set -euo pipefail
plik="${1:?podaj plik danych sysstat (np. /var/log/sysstat/sa09)}"
ile="${2:-5}"
[ -r "$plik" ] || { echo "BŁĄD: nie można odczytać $plik" >&2; exit 2; }
[[ "$ile" =~ ^[0-9]+$ ]] || { echo "BŁĄD: N musi być liczbą" >&2; exit 2; }
echo -e "data\tczas\tzajetosc\tuser\tnice\tsystem\tiowait"
LC_ALL=C sadf -j "$plik" -- -u | jq -r --argjson n "$ile" '
  [.sysstat.hosts[0].statistics[]
   | select(."cpu-load" != null)
   | . as $s | ."cpu-load"[] | select(.cpu == "all")
   | {d: $s.timestamp.date, t: $s.timestamp.time, z: (100 - .idle), u: .user, n: .nice, s: .system, w: .iowait}]
  | sort_by(-.z) | .[:$n][]
  | [.d, .t, (.z * 100 | round / 100), .u, .n, .s, .w] | @tsv'

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `sar` · danaco-id-1202 · plik `scripts/szczyty-cpu.sh`
