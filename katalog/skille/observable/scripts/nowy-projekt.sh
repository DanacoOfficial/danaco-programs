#!/bin/bash
# skill: observable
# danaco-id: danaco-id-0156
# program: observable
# plik: scripts/nowy-projekt.sh
# Użycie: bash nowy-projekt.sh KATALOG TYTUL DANE.csv [BAZA]
# Zakłada projekt Observable Framework bez kreatora (observable create jest interaktywny): observablehq.config.js,
# src/index.md z wykresem Plot oraz ładowarkę src/data/miasta.csv.py z assets/. DANE.csv musi mieć kolumny miasto i
# kwota; trafia do src/data/zamowienia.csv. BAZA to opcjonalna ścieżka bazowa (na przykład /raporty/) dla hostowania
# pod podkatalogiem. Katalog docelowy nie może istnieć.
set -eu

katalog="${1:?podaj katalog nowego projektu}"
tytul="${2:?podaj tytul raportu}"
dane="${3:?podaj plik CSV z kolumnami miasto i kwota}"
baza="${4:-}"

[ ! -e "$katalog" ] || { echo "katalog juz istnieje: $katalog" >&2; exit 2; }
[ -f "$dane" ] || { echo "brak pliku danych: $dane" >&2; exit 2; }
case "$tytul" in
    *\"*) echo "tytul nie moze zawierac cudzyslowu" >&2; exit 2 ;;
esac

szablony="$(cd "$(dirname "$0")/../assets" && pwd)"
mkdir -p "$katalog/src/data"
cp "$szablony/miasta.csv.py" "$katalog/src/data/miasta.csv.py"
cp "$dane" "$katalog/src/data/zamowienia.csv"

{
    echo "export default {"
    echo "  title: \"$tytul\","
    echo "  root: \"src\","
    if [ -n "$baza" ]; then
        echo "  base: \"$baza\","
    fi
    echo "};"
} > "$katalog/observablehq.config.js"

cat > "$katalog/src/index.md" <<'STRONA'
---
title: Sprzedaż
---
# Sprzedaż według miast

```js
const dane = FileAttachment("data/miasta.csv").csv({typed: true});
```

```js
resize((width) => Plot.plot({width, marginLeft: 80, x: {label: "Przychód (zł)"},
  marks: [Plot.barX(dane, {y: "miasto", x: "przychod", sort: {y: "-x"}})]}))
```

Razem: ${d3.format(",.2f")(d3.sum(dane, d => d.przychod)).replace(/,/g, " ").replace(".", ",")} zł
STRONA
echo projekt-gotowy

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `observable` · danaco-id-0156 · plik `scripts/nowy-projekt.sh`
