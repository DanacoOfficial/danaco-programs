#!/usr/bin/env bash
# skill: inkscape · danaco-id: danaco-id-0572 · program: inkscape · plik: scripts/kontrola-svg.sh
# Audyt pliku SVG przed oddaniem klientowi / publikacją na WWW.
# Użycie: kontrola-svg.sh PLIK.svg   → tabela kontroli; kod 1, gdy jest BŁĄD (OSTRZ. nie blokuje).
# Sprawdza: viewBox, wymiary, <text> i kroje, osadzone rastry, odwołania zewnętrzne, skrypty
# i zdarzenia on*, foreignObject, filtry, rozszerzenia edytorów, precyzję liczb, rozmiar pliku.
set -uo pipefail
F=${1:?podaj plik SVG}; B=0
g()  { /usr/bin/grep -c -E "$1" "$F" 2>/dev/null || true; }
go() { /usr/bin/grep -o -E "$1" "$F" 2>/dev/null | wc -l; }
ok()   { printf 'OK     %s\n' "$*"; }
ost()  { printf 'OSTRZ. %s\n' "$*"; }
zle()  { printf 'BŁĄD   %s\n' "$*"; B=$((B+1)); }

xmllint --noout "$F" 2>/dev/null && ok "poprawny XML" || zle "niepoprawny XML (xmllint)"
[ "$(g '<svg[^>]*viewBox=')" -gt 0 ] && ok "viewBox obecny" || zle "brak viewBox – plik nie skaluje się w CSS/HTML"
t=$(go '<text'); if [ "$t" -eq 0 ]; then ok "0 elementów <text> (krzywe)"; else
  ost "$t elementów <text> – u odbiorcy bez kroju tekst się zmieni; przed oddaniem: --export-text-to-path"
  for f in $(/usr/bin/grep -o -E 'font-family(:|=")[^;"]*' "$F" | sed -E 's/font-family(:|=")//; s/'"'"'//g' | sort -u); do
    [ "$(fc-match "$f" : family | cut -d, -f1)" = "$f" ] && ok "  krój „$f” jest na serwerze" || zle "  krój „$f” BRAK na serwerze"
  done; fi
i=$(go '<image'); [ "$i" -eq 0 ] && ok "0 osadzonych rastrów" || ost "$i elementów <image> – to nie wektor (sprawdź rozdzielczość osadzonych bitmap)"
e=$(go '(xlink:)?href="(https?:|//)'); [ "$e" -eq 0 ] && ok "0 odwołań zewnętrznych" || zle "$e odwołań http(s) – plik zależy od sieci"
s=$(go '<script|\bon[a-z]+="'); [ "$s" -eq 0 ] && ok "brak skryptów i zdarzeń on*" || zle "$s skryptów/zdarzeń on* – niebezpieczne przy wgrywaniu na stronę"
fo=$(go '<foreignObject'); [ "$fo" -eq 0 ] || ost "$fo foreignObject – resvg/rsvg i wiele programów tego nie wyrenderuje"
fl=$(go '<filter'); [ "$fl" -eq 0 ] || ost "$fl filtrów – wolniejszy render, w PDF mogą zostać zrastrowane"
ed=$(go '(sodipodi|inkscape|sketch|figma|serif|illustrator):'); [ "$ed" -eq 0 ] && ok "brak metadanych edytorów" || ost "$ed atrybutów edytorów – dla WWW: --export-plain-svg + svgo"
dl=$(/usr/bin/grep -o -E '[0-9]+\.[0-9]{4,}' "$F" | wc -l); [ "$dl" -lt 20 ] || ost "$dl liczb z ≥ 4 miejscami po przecinku – svgo zmniejszy plik"
id=$(go ' id="'); ok "$id atrybutów id"
r=$(stat -c %s "$F"); [ "$r" -lt 50000 ] && ok "rozmiar $r B" || ost "rozmiar $r B – logo/ikona powinny mieć < 50 kB"
[ "$B" -eq 0 ] && { echo "WYNIK: bez błędów"; exit 0; } || { echo "WYNIK: $B błędów"; exit 1; }
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
