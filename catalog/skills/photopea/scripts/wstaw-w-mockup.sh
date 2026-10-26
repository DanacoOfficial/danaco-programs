#!/usr/bin/env bash
# skill: photopea
# danaco-id: danaco-id-0590
# program: photopea
# plik: scripts/wstaw-w-mockup.sh
# Wstawia projekt w prostokątną warstwę-cel mockupu PSD: odczytuje prostokąt celu, kadruje projekt
# do jego proporcji (wypełnij i przytnij środek), wkleja nad celem i eksportuje PNG.
# Kadrowanie jest konieczne, bo wklejona warstwa jest skalowana osobno w poziomie i w pionie.
# Użycie: wstaw-w-mockup.sh projekt.png mockup.psd "NAZWA WARSTWY" katalog nazwa
set -euo pipefail
[ $# -eq 5 ] || { echo "użycie: $0 projekt.png mockup.psd \"NAZWA WARSTWY\" katalog nazwa" >&2; exit 2; }
projekt=$1; psd=$2; cel=$3; wyj=$4; nazwa=$5
tu=$(cd "$(dirname "$0")" && pwd)
rob=$(mktemp -d)
trap 'rm -rf "$rob"' EXIT
bash "$tu/listuj-warstwy.sh" "$psd" > "$rob/warstwy.txt"
wiersz=$(grep -F -- "$cel :: " "$rob/warstwy.txt" | sed 's/^ *//' | grep -F -m 1 -- "$cel :: " || true)
[ -n "$wiersz" ] || { echo "brak warstwy \"$cel\" w $psd; dostępne warstwy:" >&2; cat "$rob/warstwy.txt" >&2; exit 1; }
read -r x0 y0 x1 y1 <<< "$(printf '%s\n' "$wiersz" | sed -E 's/.*\[(-?[0-9]+),(-?[0-9]+),(-?[0-9]+),(-?[0-9]+)\]$/\1 \2 \3 \4/')"
szer=$((x1 - x0)); wys=$((y1 - y0))
[ "$szer" -gt 0 ] && [ "$wys" -gt 0 ] || { echo "warstwa \"$cel\" ma pusty prostokąt (grupa?) — wskaż warstwę w środku" >&2; exit 1; }
echo "cel: ${szer}x${wys} px w punkcie $x0,$y0"
magick "$projekt" -resize "${szer}x${wys}^" -gravity center -extent "${szer}x${wys}" "$rob/projekt.png"
cel_js=$(printf '%s' "$cel" | sed 's/[\\"]/\\&/g')
cat > "$rob/wstaw.js" <<JS
function znajdz(warstwy, nazwa) {
  for (var i = 0; i < warstwy.length; i++) {
    var x = warstwy[i];
    if (x.name == nazwa) return x;
    if (x.layers) { var r = znajdz(x.layers, nazwa); if (r) return r; }
  }
  return null;
}
var mock = app.activeDocument, proj = app.documents[0];
var cel = znajdz(mock.layers, "$cel_js");
var b = cel.bounds, x0 = b[0].value, y0 = b[1].value, x1 = b[2].value, y1 = b[3].value;
app.activeDocument = proj; proj.selection.selectAll(); proj.selection.copy();
app.activeDocument = mock; mock.activeLayer = cel;
mock.paste();
var w = mock.activeLayer, wb = w.bounds;
w.resize((x1 - x0) / (wb[2].value - wb[0].value) * 100, (y1 - y0) / (wb[3].value - wb[1].value) * 100, AnchorPosition.TOPLEFT);
wb = w.bounds; w.translate(x0 - wb[0].value, y0 - wb[1].value);
wb = w.bounds; app.echoToOE("wklejone: " + [wb[0].value, wb[1].value, wb[2].value, wb[3].value].join(","));
mock.saveToOE("png");
JS
mkdir -p "$wyj"
photopea "$rob/projekt.png" "$psd" -f "$rob/wstaw.js" -o "$wyj" -n "$nazwa" > "$rob/log.txt" 2>&1 || true
grep '^\[photopea\]' "$rob/log.txt" | sed 's/^\[photopea\] //' || true
[ -s "$wyj/$nazwa.png" ] || { echo "Photopea nie zapisała $wyj/$nazwa.png:" >&2; cat "$rob/log.txt" >&2; exit 1; }
echo "zapisano: $wyj/$nazwa.png"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `photopea` · danaco-id-0590 · plik `scripts/wstaw-w-mockup.sh`
