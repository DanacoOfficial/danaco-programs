#!/usr/bin/env bash
# skill: photopea
# danaco-id: danaco-id-0590
# program: photopea
# plik: scripts/listuj-warstwy.sh
# Wypisuje drzewo warstw aktywnego (ostatniego) pliku: nazwa, typ, kind, [ukryta], prostokąt [x0,y0,x1,y1] w px.
# Użycie: listuj-warstwy.sh plik.psd
set -euo pipefail
[ $# -ge 1 ] || { echo "użycie: $0 plik.psd" >&2; exit 2; }
rob=$(mktemp -d)
trap 'rm -rf "$rob"' EXIT
cat > "$rob/listuj.js" <<'JS'
function px(b) { return [b[0].value, b[1].value, b[2].value, b[3].value].join(","); }
function wypisz(lista, wciecie) {
  for (var i = 0; i < lista.length; i++) {
    var x = lista[i];
    app.echoToOE(wciecie + x.name + " :: " + x.typename + (x.kind !== undefined ? " kind=" + x.kind : "") +
                 (x.visible ? "" : " [ukryta]") + " [" + px(x.bounds) + "]");
    if (x.layers) wypisz(x.layers, wciecie + "  ");
  }
}
wypisz(app.activeDocument.layers, "");
app.echoToOE("DOKUMENT " + app.activeDocument.width + "x" + app.activeDocument.height);
JS
photopea "$@" -f "$rob/listuj.js" -o "$rob/wynik" -n x > "$rob/log.txt" 2>&1 || true
if ! grep '^\[photopea\]' "$rob/log.txt" | sed 's/^\[photopea\] //'; then
  echo "Photopea nie zwróciła listy warstw:" >&2
  cat "$rob/log.txt" >&2
  exit 1
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `photopea` · danaco-id-0590 · plik `scripts/listuj-warstwy.sh`
