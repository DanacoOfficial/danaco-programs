#!/usr/bin/env bash
# skill: caddy
# danaco-id: danaco-id-0254
# program: caddy
# plik: scripts/inline-csp.sh
#
# Wylicza, co w plikach HTML łamie ścisłe CSP (skrypty i style inline, atrybuty on*=, style=) oraz jakie obce źródła wołają strony.
# Użycie: inline-csp.sh KATALOG
set -u

if [ "$#" -ne 1 ] || [ ! -d "$1" ]; then
  echo "użycie: inline-csp.sh KATALOG" >&2
  exit 2
fi
katalog=$1
liczba() { grep -rEoh --include='*.html' "$1" "$katalog" | wc -l; }
echo "skrypty inline (script bez src):  $(grep -rEoh --include='*.html' '<script(>| [^>]*>)' "$katalog" | grep -vc 'src=')"
echo "bloki <style>:                    $(liczba '<style[ >]')"
echo "atrybuty style=:                  $(liczba ' style="')"
echo "obsługa zdarzeń onclick= itp.:    $(liczba ' on[a-z]+="')"
echo "obce źródła (do script/img/connect-src):"
grep -rEoh --include='*.html' --include='*.js' --include='*.css' '(src|href|url\(|fetch\()["'"'"']?https://[a-zA-Z0-9.-]+' "$katalog" \
  | grep -Eo 'https://[a-zA-Z0-9.-]+' | sort | uniq -c | sort -rn

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `caddy` · danaco-id-0254 · plik `scripts/inline-csp.sh`
