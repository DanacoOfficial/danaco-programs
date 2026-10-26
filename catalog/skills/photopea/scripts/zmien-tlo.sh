#!/usr/bin/env bash
# skill: photopea
# danaco-id: danaco-id-0590
# program: photopea
# plik: scripts/zmien-tlo.sh
# Zmienia tło mockupu: nowa warstwa w kolorze na spodzie, wskazane warstwy tła ukryte, eksport PNG.
# Bezpośrednia zmiana koloru warstwy wypełnienia (Color Fill) w Photopea nie działa, stąd nowa warstwa.
# Użycie: zmien-tlo.sh mockup.psd RRGGBB "Warstwa tla|Druga warstwa" katalog nazwa
set -euo pipefail
[ $# -eq 5 ] || { echo "użycie: $0 mockup.psd RRGGBB \"Warstwa|Warstwa\" katalog nazwa" >&2; exit 2; }
psd=$1; kolor=${2#\#}; tla=$3; wyj=$4; nazwa=$5
[[ $kolor =~ ^[0-9A-Fa-f]{6}$ ]] || { echo "kolor w zapisie RRGGBB, np. E8E6F0" >&2; exit 2; }
rob=$(mktemp -d)
trap 'rm -rf "$rob"' EXIT
tla_js=$(printf '%s' "$tla" | sed 's/[\\"]/\\&/g')
cat > "$rob/tlo.js" <<JS
function znajdz(w, n) {
  for (var i = 0; i < w.length; i++) {
    if (w[i].name == n) return w[i];
    if (w[i].layers) { var r = znajdz(w[i].layers, n); if (r) return r; }
  }
  return null;
}
var d = app.activeDocument;
var nowa = d.artLayers.add(); nowa.name = "Tlo marki";
var c = new SolidColor(); c.rgb.hexValue = "$kolor";
d.selection.selectAll(); d.selection.fill(c); d.selection.deselect();
nowa.move(d.layers[d.layers.length - 1], ElementPlacement.PLACEAFTER);
var tla = "$tla_js".split("|");
for (var i = 0; i < tla.length; i++) {
  var t = znajdz(d.layers, tla[i]);
  if (t) { t.visible = false; app.echoToOE("ukryta: " + tla[i]); } else { app.echoToOE("brak warstwy: " + tla[i]); }
}
d.saveToOE("png");
JS
mkdir -p "$wyj"
photopea "$psd" -f "$rob/tlo.js" -o "$wyj" -n "$nazwa" > "$rob/log.txt" 2>&1 || true
grep '^\[photopea\]' "$rob/log.txt" | sed 's/^\[photopea\] //' || true
[ -s "$wyj/$nazwa.png" ] || { echo "Photopea nie zapisała $wyj/$nazwa.png:" >&2; cat "$rob/log.txt" >&2; exit 1; }
echo "zapisano: $wyj/$nazwa.png"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `photopea` · danaco-id-0590 · plik `scripts/zmien-tlo.sh`
