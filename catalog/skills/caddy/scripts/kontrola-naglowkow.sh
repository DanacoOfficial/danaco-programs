#!/usr/bin/env bash
# skill: caddy
# danaco-id: danaco-id-0254
# program: caddy
# plik: scripts/kontrola-naglowkow.sh
#
# Sprawdza nagłówki odpowiedzi GET (nie HEAD: przy kompresji HEAD podaje mylącą długość).
# Użycie: kontrola-naglowkow.sh URL [opcje curl]
# Kod wyjścia: 0 gdy wszystkie wymagane nagłówki są poprawne, 1 gdy czegoś brakuje.
set -u

if [ "$#" -lt 1 ]; then
  echo "użycie: kontrola-naglowkow.sh URL [opcje curl]" >&2
  exit 2
fi
url=$1; shift
naglowki=$(mktemp)
trap 'rm -f "$naglowki"' EXIT
curl -s -D "$naglowki" -o /dev/null -H 'Accept-Encoding: gzip' "$@" "$url" || { echo "brak odpowiedzi z $url" >&2; exit 2; }

braki=0; razem=0
sprawdz() {
  local nazwa=$1 wzor=$2 wartosc
  razem=$((razem + 1))
  wartosc=$(awk -v n="$nazwa" 'BEGIN{IGNORECASE=1} tolower($0) ~ "^" tolower(n) ":" {sub(/^[^:]*: */, ""); gsub("\r", ""); print; exit}' "$naglowki")
  if [ -n "$wartosc" ] && echo "$wartosc" | grep -Eqi -- "$wzor"; then
    printf 'OK    %-30s %s\n' "$nazwa" "$(echo "$wartosc" | cut -c1-70)"
  else
    printf 'BRAK  %-30s oczekiwano: %s\n' "$nazwa" "$wzor"; braki=$((braki + 1))
  fi
}

sprawdz strict-transport-security 'max-age=([0-9]{8,})'
sprawdz content-security-policy "default-src|frame-ancestors"
sprawdz x-content-type-options 'nosniff'
sprawdz referrer-policy '.'
sprawdz permissions-policy '.'
sprawdz cross-origin-opener-policy 'same-origin'
sprawdz vary 'accept-encoding'
if grep -qi '^server:' "$naglowki"; then
  razem=$((razem + 1)); braki=$((braki + 1)); echo "BRAK  server                         nagłówek Server powinien być usunięty"
fi
if grep -Eqi "content-security-policy:.*(unsafe-inline|unsafe-eval|script-src[^;]*\*)" "$naglowki"; then
  razem=$((razem + 1)); braki=$((braki + 1)); echo "BRAK  csp-bez-unsafe                 CSP zawiera unsafe-inline, unsafe-eval albo gwiazdkę w script-src"
fi
echo "wynik: $((razem - braki))/$razem"
[ "$braki" -eq 0 ]

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `caddy` · danaco-id-0254 · plik `scripts/kontrola-naglowkow.sh`
