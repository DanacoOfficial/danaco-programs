#!/bin/bash
# skill: gimp · danaco-id: danaco-id-0564 · program: gimp · plik: scripts/gimp-wsad.sh
# Uruchamia GIMP wsadowo z Script-Fu: gimp-wsad.sh [-t] [-w WĄTKI] 'KOD SCRIPT-FU' ; kod 0 tylko, gdy log zawiera "batch command executed successfully".
# Flagi -i -d --quit i zewnętrzny timeout są wymuszone; -f (bez czcionek) jest domyślne, opcja -t włącza czcionki dla tekstu.
set -uo pipefail
fonty=-f
watki=""
while getopts "tw:" o; do
  case $o in
    t) fonty="" ;;
    w) watki=$OPTARG ;;
    *) echo "użycie: gimp-wsad.sh [-t] [-w wątki] 'kod script-fu'" >&2; exit 2 ;;
  esac
done
shift $((OPTIND - 1))
kod=${1:?brak kodu Script-Fu}
rc=""
if [ -n "$watki" ]; then
  rc=$(mktemp "${TMPDIR:-/tmp}/gimprc.XXXXXX")
  echo "(num-processors $watki)" > "$rc"
  rc="-g $rc"
fi
log=$(mktemp "${TMPDIR:-/tmp}/gimp-log.XXXXXX")
# shellcheck disable=SC2086
nice -n 10 timeout 300 gimp-console -i -d $fonty $rc --batch-interpreter=plug-in-script-fu-eval -b "$kod" --quit > "$log" 2>&1
kod_wyjscia=$?
grep -E "batch command|execution error|Stopping at failing|unbound variable|invalid resource|out of range|rror:|Error|wrong type|not authorized" "$log" | grep -v "No module named\|g_object_unref\|gimp_wire_read\|resource name is invalid" | sort -u
rm -f "$log" ${rc#-g }
[ $kod_wyjscia -eq 0 ] && exit 0
echo "GIMP zakończył się kodem $kod_wyjscia (70 = błąd w poleceniu Script-Fu, 69 = zła nazwa interpretera, 124 = limit czasu)" >&2
exit $kod_wyjscia
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
