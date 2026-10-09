#!/usr/bin/env bash
# skill: sensors
# danaco-id: danaco-id-1214
# program: sensors
# plik: scripts/temperatury.sh
# Temperatury wszystkich czujników jako TSV z oceną względem progów high/crit układu albo progu podanego
# dla czujników bez progów (k10temp). Źródło: sensors -j, a gdy programu nie ma — /sys/class/hwmon.
# Użycie: temperatury.sh [auto|sensors|sysfs] [PROG_BEZ_PROGOW_C] ; kod 0 = brak przekroczeń, 1 = są
set -euo pipefail
zrodlo="${1:-auto}"
prog="${2:-90}"
[[ "$prog" =~ ^[0-9]+$ ]] || { echo "BŁĄD: próg musi być liczbą stopni" >&2; exit 2; }
if [ "$zrodlo" = auto ]; then
  if command -v sensors > /dev/null 2>&1; then zrodlo=sensors; else zrodlo=sysfs; fi
fi

dane_sensors() {
  sensors -j 2>/dev/null | jq -r 'to_entries[] | .key as $u | .value | to_entries[]
    | select(.value | type == "object") | .key as $c | .value
    | (keys[] | select(test("^temp[0-9]+_input$"))) as $k | ($k | sub("_input$"; "")) as $t
    | [$u, $c, .[$k], (.[$t + "_max"] // ""), (.[$t + "_crit"] // "")] | @tsv'
}

dane_sysfs() {
  local h t baza etykieta wartosc
  for h in /sys/class/hwmon/hwmon*; do
    for t in "$h"/temp*_input; do
      [ -r "$t" ] || continue
      baza="${t%_input}"
      etykieta="$(cat "${baza}_label" 2>/dev/null || basename "$baza")"
      wartosc="$(cat "$t" 2>/dev/null)" || continue
      printf '%s-%s\t%s\t%s\t%s\t%s\n' "$(cat "$h/name")" "$(basename "$h")" "$etykieta" \
        "$(awk -v v="$wartosc" 'BEGIN { printf "%.3f", v / 1000 }')" \
        "$(awk -v f="${baza}_max" 'BEGIN { if ((getline v < f) > 0) printf "%.3f", v / 1000 }')" \
        "$(awk -v f="${baza}_crit" 'BEGIN { if ((getline v < f) > 0) printf "%.3f", v / 1000 }')"
    done
  done
}

case "$zrodlo" in
  sensors) wiersze="$(dane_sensors)" ;;
  sysfs) wiersze="$(dane_sysfs)" ;;
  *) echo "BŁĄD: źródło to auto, sensors albo sysfs" >&2; exit 2 ;;
esac
[ -n "$wiersze" ] || { echo "BŁĄD: brak czujników temperatury ($zrodlo)" >&2; exit 2; }
echo -e "uklad\tczujnik\ttemp_c\thigh_c\tcrit_c\tocena"
printf '%s\n' "$wiersze" | LC_ALL=C awk -F'\t' -v prog="$prog" -v OFS='\t' '
  { high = ($4 != "" && $4 + 0 < 200) ? $4 + 0 : ""; crit = ($5 != "" && $5 + 0 < 200) ? $5 + 0 : ""
    ocena = "OK"
    if (crit != "" && $3 + 0 >= crit) ocena = "KRYTYCZNA"
    else if (high != "" && $3 + 0 >= high) ocena = "WYSOKA"
    else if (high == "" && crit == "" && $3 + 0 >= prog) ocena = "WYSOKA"
    if (ocena != "OK") zle = 1
    printf "%s\t%s\t%.1f\t%s\t%s\t%s\n", $1, $2, $3, high, crit, ocena }
  END { exit zle ? 1 : 0 }'

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `sensors` · danaco-id-1214 · plik `scripts/temperatury.sh`
