#!/bin/sh
# skill: mmdc
# danaco-id: danaco-id-0582
# program: mmdc
# plik: scripts/przygotuj-konfiguracje.sh
# Użycie: przygotuj-konfiguracje.sh KATALOG
# Zapisuje w KATALOGU dwa pliki konfiguracji dla mmdc:
#   pcfg.json          flaga --no-sandbox dla Chromium; w piaskownicy agenta (run_program)
#                      Chromium bez niej nie startuje; podawana jako mmdc -p pcfg.json
#   motyw-marki.json   motyw ciemny bez etykiet HTML, więc SVG nie ma elementów foreignObject
#                      i otwiera się poprawnie poza przeglądarką; podawany jako mmdc -c motyw-marki.json
# Pliki są nadpisywane przy każdym wywołaniu.
set -e
katalog="$1"
if [ -z "$katalog" ]; then
  echo "Użycie: przygotuj-konfiguracje.sh KATALOG" >&2
  exit 2
fi
mkdir -p "$katalog"
cat > "$katalog/pcfg.json" <<'KONIEC'
{"args":["--no-sandbox"]}
KONIEC
cat > "$katalog/motyw-marki.json" <<'KONIEC'
{
  "htmlLabels": false,
  "flowchart": {"htmlLabels": false},
  "theme": "base",
  "themeVariables": {
    "primaryColor": "#1d1b4b",
    "primaryTextColor": "#E8E6F0",
    "primaryBorderColor": "#7C5CFF",
    "lineColor": "#7C5CFF",
    "edgeLabelBackground": "#0B0D14",
    "tertiaryTextColor": "#E8E6F0",
    "fontFamily": "Noto Sans"
  }
}
KONIEC
ls -l "$katalog/pcfg.json" "$katalog/motyw-marki.json"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mmdc` · danaco-id-0582 · plik `scripts/przygotuj-konfiguracje.sh`
