#!/usr/bin/env bash
# skill: caddy
# danaco-id: danaco-id-0254
# program: caddy
# plik: scripts/pomiar-kompresji.sh
#
# Mierzy ten sam adres w czterech kodowaniach: rozmiar po drodze, czas, nagłówek Content-Encoding.
# Użycie: pomiar-kompresji.sh URL [opcje curl, np. --cacert plik --resolve host:port:127.0.0.1]
set -u
export LC_ALL=C

if [ "$#" -lt 1 ]; then
  echo "użycie: pomiar-kompresji.sh URL [opcje curl]" >&2
  exit 2
fi
url=$1; shift
printf '%-9s %-9s %10s %9s\n' kodowanie otrzymane bajty czas_ms
for kodowanie in identity gzip br zstd; do
  naglowki=$(mktemp)
  linia=$(curl -s -D "$naglowki" -o /dev/null -w '%{size_download} %{time_total}' -H "Accept-Encoding: $kodowanie" "$@" "$url")
  zwrocone=$(awk 'tolower($1) == "content-encoding:" {gsub("\r", ""); print $2}' "$naglowki")
  rm -f "$naglowki"
  printf '%-9s %-9s %10s %9.1f\n' "$kodowanie" "${zwrocone:-brak}" "${linia% *}" "$(echo "${linia#* } * 1000" | bc -l)"
done

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `caddy` · danaco-id-0254 · plik `scripts/pomiar-kompresji.sh`
