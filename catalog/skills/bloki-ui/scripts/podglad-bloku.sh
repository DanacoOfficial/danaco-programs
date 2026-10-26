#!/usr/bin/env bash
# skill: bloki-ui
# danaco-id: danaco-id-1063
# program: bloki-ui
# plik: scripts/podglad-bloku.sh
# Podgląd bloku HTML z Tailwind 4: buduje arkusz CSS z tokenów (domyślnie assets/tokeny.css), składa stronę z fragmentu,
# robi zrzuty w 375, 768 i 1280 px i mierzy kontrast, przepełnienia, cele dotyku i fokus (pomiar-strony.mjs).
# Użycie: podglad-bloku.sh BLOK.html [--tokeny PLIK.css] [--katalog WYNIKI] [--nazwa PRZEDROSTEK]
#        [--szerokosci 375,768,1280] [--ciemny] [--klasa-ciemna dark] [--strona]
# --strona traktuje plik jak całą stronę (sprawdza też jeden h1); bez niej plik jest sekcją.
# Kod wyjścia: 0 brak błędów pomiaru, 1 są błędy, 2 błąd uruchomienia.
set -euo pipefail

skill=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
tokeny="$skill/assets/tokeny.css"
katalog=podglad
nazwa=""
szerokosci="375,768,1280"
dodatkowe=()
sekcja="--sekcja"
blok=""
while [ "$#" -gt 0 ]; do
  case "$1" in
    --tokeny) tokeny=$2; shift 2 ;;
    --katalog) katalog=$2; shift 2 ;;
    --nazwa) nazwa=$2; shift 2 ;;
    --szerokosci) szerokosci=$2; shift 2 ;;
    --ciemny) dodatkowe+=(--ciemny); shift ;;
    --klasa-ciemna) dodatkowe+=(--klasa-ciemna "$2"); shift 2 ;;
    --strona) sekcja=""; shift ;;
    -*) echo "Nieznana opcja: $1" >&2; exit 2 ;;
    *) blok=$1; shift ;;
  esac
done
if [ -z "$blok" ] || [ ! -f "$blok" ]; then
  echo "Użycie: $0 BLOK.html [--tokeny PLIK.css] [--katalog WYNIKI] [--nazwa X] [--szerokosci 375,768,1280] [--ciemny] [--strona]" >&2
  exit 2
fi
[ -n "$nazwa" ] || nazwa=$(basename "$blok" .html)
mkdir -p "$katalog"
katalog=$(cd "$katalog" && pwd)
tokeny=$(realpath "$tokeny")
blok=$(realpath "$blok")

robocze=$(mktemp -d "${TMPDIR:-/tmp}/podglad-bloku.XXXXXX")
trap 'rm -rf "$robocze"' EXIT
cp "$blok" "$robocze/blok.html"
cp "$tokeny" "$robocze/wejscie.css"
printf '\n@source "./blok.html";\n' >> "$robocze/wejscie.css"
(cd "$robocze" && tailwindcss -i wejscie.css -o style.css 2> budowa.log) || { cat "$robocze/budowa.log" >&2; exit 2; }

if grep -qi '<html' "$robocze/blok.html"; then
  cp "$robocze/blok.html" "$robocze/index.html"
  sed -i 's#</head>#<link rel="stylesheet" href="style.css"></head>#' "$robocze/index.html"
else
  {
    printf '<!doctype html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
    printf '<title>Podgląd bloku</title><link rel="stylesheet" href="style.css"></head><body>'
    cat "$robocze/blok.html"
    printf '</body></html>'
  } > "$robocze/index.html"
fi
cp "$robocze/style.css" "$katalog/$nazwa.css"

# shellcheck disable=SC2086
node "$skill/scripts/pomiar-strony.mjs" "file://$robocze/index.html" --katalog "$katalog" --nazwa "$nazwa" \
  --szerokosci "$szerokosci" $sekcja "${dodatkowe[@]}"
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `bloki-ui` · danaco-id-1063 · plik `scripts/podglad-bloku.sh`
