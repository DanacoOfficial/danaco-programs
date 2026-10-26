#!/bin/sh
# skill: danaco-search · danaco-id: danaco-id-1071 · program: danaco-search · plik: scripts/szukaj-jednorazowo.sh
# Wyszukiwanie bez zostawiania usługi w tle: gdy SearXNG nie działał przed wywołaniem, zostaje zatrzymany po nim.
set -u
przed=$(danaco-searxng status)
danaco-search "$@"
kod=$?
if [ "$przed" = "nie dziala" ]; then
  danaco-searxng stop >/dev/null
fi
exit "$kod"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
