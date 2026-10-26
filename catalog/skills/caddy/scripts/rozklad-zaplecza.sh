#!/usr/bin/env bash
# skill: caddy
# danaco-id: danaco-id-0254
# program: caddy
# plik: scripts/rozklad-zaplecza.sh
#
# Wysyła N żądań i liczy, jak często padła każda treść odpowiedzi (równoważenie, wyłączenie zaplecza).
# Użycie: rozklad-zaplecza.sh URL [N] [opcje curl]
set -u

if [ "$#" -lt 1 ]; then
  echo "użycie: rozklad-zaplecza.sh URL [N] [opcje curl]" >&2
  exit 2
fi
url=$1; n=${2:-30}; shift; [ "$#" -gt 0 ] && shift
for _ in $(seq 1 "$n"); do
  curl -s -o - -w ' [%{http_code}]\n' --max-time 3 "$@" "$url"
done | sort | uniq -c | sort -rn

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `caddy` · danaco-id-0254 · plik `scripts/rozklad-zaplecza.sh`
