#!/bin/sh
# skill: style-dictionary
# danaco-id: danaco-id-0610
# program: style-dictionary
# plik: scripts/motywy-css.sh
# Buduje zmienne CSS motywów z trzech warstw tokenów DTCG: tokens/baza (prymitywy) oraz
# tokens/<motyw>/ (semantyka). Motyw „jasny” trafia do :root razem z bazą, każdy inny do
# [data-theme="<motyw>"] i zawiera tylko semantykę; outputReferences zostawia łańcuch var().
# Użycie: motywy-css.sh <katalog-projektu> [--przyklad]
#   --przyklad zapisuje w katalogu wzorcowe tokeny (baza, jasny, ciemny) przed budową.
set -eu
[ $# -ge 1 ] || { echo "użycie: $0 <katalog-projektu> [--przyklad]" >&2; exit 2; }
cd "$1"
if [ "${2:-}" = "--przyklad" ]; then
  mkdir -p tokens/baza tokens/jasny tokens/ciemny
  cat > tokens/baza/kolor.json <<'JSON'
{ "kolor": { "$type": "color",
    "iris":  { "500": { "$value": "#7C5CFF" }, "700": { "$value": "#4B3BFF" } },
    "szary": { "50":  { "$value": "#F6F6FA" }, "900": { "$value": "#0B0D14" } } },
  "odstep": { "$type": "dimension", "1": { "$value": "4px" }, "4": { "$value": "16px" } } }
JSON
  cat > tokens/jasny/semantyka.json <<'JSON'
{ "tlo": { "strona": { "$value": "{kolor.szary.50}" } }, "tekst": { "glowny": { "$value": "{kolor.szary.900}" } },
  "akcent": { "$value": "{kolor.iris.700}" }, "przycisk": { "tlo": { "$value": "{akcent}" } } }
JSON
  cat > tokens/ciemny/semantyka.json <<'JSON'
{ "tlo": { "strona": { "$value": "{kolor.szary.900}" } }, "tekst": { "glowny": { "$value": "{kolor.szary.50}" } },
  "akcent": { "$value": "{kolor.iris.500}" }, "przycisk": { "tlo": { "$value": "{akcent}" } } }
JSON
fi
[ -d tokens/baza ] || { echo "brak katalogu tokens/baza w $1" >&2; exit 2; }
konfiguracja=$(mktemp "${TMPDIR:-/tmp}/sd-motyw.XXXXXX.mjs")
trap 'rm -f "$konfiguracja"' EXIT
cat > "$konfiguracja" <<'MJS'
const motyw = process.env.MOTYW;
export default {
  source: ['tokens/baza/**/*.json', `tokens/${motyw}/**/*.json`],
  platforms: { css: { transformGroup: 'css', buildPath: 'dist/', files: [{
    destination: `${motyw}.css`, format: 'css/variables',
    filter: (t) => motyw === 'jasny' || !t.filePath.includes('/baza/'),
    options: { selector: motyw === 'jasny' ? ':root' : `[data-theme="${motyw}"]`, outputReferences: true } }] } }
};
MJS
for katalog in tokens/*/; do
  motyw=$(basename "$katalog")
  [ "$motyw" = baza ] && continue
  MOTYW=$motyw style-dictionary build -c "$konfiguracja" -s
  echo "dist/$motyw.css: $(grep -c -- '--' "dist/$motyw.css") zmiennych"
done

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `style-dictionary` · danaco-id-0610 · plik `scripts/motywy-css.sh`
