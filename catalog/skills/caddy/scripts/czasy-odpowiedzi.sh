#!/usr/bin/env bash
# skill: caddy
# danaco-id: danaco-id-0254
# program: caddy
# plik: scripts/czasy-odpowiedzi.sh
#
# Mierzy czas odpowiedzi adresu w N kolejnych żądaniach: mediana, 95. percentyl i rozmiar. Pierwsze żądanie jest rozgrzewkowe.
# Użycie: czasy-odpowiedzi.sh URL [N] [opcje curl, np. -H 'Accept-Encoding: br' --cacert plik]
set -u
export LC_ALL=C

if [ "$#" -lt 1 ]; then
  echo "użycie: czasy-odpowiedzi.sh URL [N] [opcje curl]" >&2
  exit 2
fi
url=$1; n=${2:-50}; shift; [ "$#" -gt 0 ] && shift
curl -s -o /dev/null "$@" "$url" || { echo "brak odpowiedzi z $url" >&2; exit 2; }
for _ in $(seq 1 "$n"); do
  curl -s -o /dev/null -w '%{time_total} %{size_download}\n' "$@" "$url"
done | sort -n | awk '{t[NR]=$1; b=$2} END {printf "żądań: %d  mediana: %.1f ms  p95: %.1f ms  rozmiar: %d B\n", NR, t[int((NR+1)*0.5)]*1000, t[int(NR*0.95)]*1000, b}'

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `caddy` · danaco-id-0254 · plik `scripts/czasy-odpowiedzi.sh`
