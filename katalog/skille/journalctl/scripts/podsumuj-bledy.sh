#!/usr/bin/env bash
# skill: journalctl
# danaco-id: danaco-id-1201
# program: journalctl
# plik: scripts/podsumuj-bledy.sh
# Zlicza wpisy z wyjścia journalctl -o json według źródła i priorytetu, od najczęstszych.
# Źródło: pole UNIT (jednostka, której dotyczy komunikat systemd), potem usługa _SYSTEMD_UNIT, potem identyfikator.
# Użycie: journalctl -p err -b -o json --no-pager | podsumuj-bledy.sh [ILE_WIERSZY]
set -euo pipefail
ile="${1:-20}"
zrodla=$(jq -r '
  [ (.UNIT
     // (if ((._SYSTEMD_UNIT // "") | test("\\.service$")) then ._SYSTEMD_UNIT else null end)
     // .SYSLOG_IDENTIFIER // ._COMM // "nieznane"),
    (.PRIORITY // "?") ] | @tsv')
if [ -z "$zrodla" ]; then
  echo "brak wpisów na wejściu"
  exit 0
fi
printf '%s\n' "$zrodla" | sort | uniq -c | sort -k1,1nr | awk -v ile="$ile" '
  BEGIN { split("emerg alert crit err warning notice info debug", nazwy, " ") }
  NR <= ile {
    p = $NF
    poziom = (p ~ /^[0-7]$/) ? nazwy[p + 1] : p
    printf "%6d  %-8s %s\n", $1, poziom, $2
  }'

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `journalctl` · danaco-id-1201 · plik `scripts/podsumuj-bledy.sh`
