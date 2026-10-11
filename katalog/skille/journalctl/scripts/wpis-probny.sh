#!/usr/bin/env bash
# skill: journalctl
# danaco-id: danaco-id-1201
# program: journalctl
# plik: scripts/wpis-probny.sh
# Zapisuje wpisy próbne z własnym identyfikatorem i czeka, aż journalctl je pokaże (zapis jest asynchroniczny).
# Użycie: wpis-probny.sh IDENTYFIKATOR PRIORYTET TEKST [TEKST...]
set -euo pipefail
ident="${1:?podaj identyfikator wpisu (SYSLOG_IDENTIFIER)}"
prio="${2:?podaj priorytet: emerg, alert, crit, err, warning, notice, info albo debug}"
shift 2
if [ "$#" -eq 0 ]; then
  echo "BŁĄD: podaj co najmniej jeden tekst wpisu" >&2
  exit 2
fi
przed=$(journalctl -q --no-pager -t "$ident" -o cat | wc -l)
printf '%s\n' "$@" | systemd-cat -t "$ident" -p "$prio"
for _ in $(seq 1 20); do
  ile=$(journalctl -q --no-pager -t "$ident" -o cat | wc -l)
  if [ "$ile" -ge $((przed + $#)) ]; then
    echo "widoczne wpisy z identyfikatorem $ident: $ile"
    exit 0
  fi
  sleep 0.5
done
echo "BŁĄD: wpisy $ident nie pojawiły się w dzienniku w ciągu 10 s" >&2
exit 1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `journalctl` · danaco-id-1201 · plik `scripts/wpis-probny.sh`
