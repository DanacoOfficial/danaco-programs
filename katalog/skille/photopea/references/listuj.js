// Wypisuje drzewo warstw aktywnego dokumentu (nazwa, typ, kind, prostokąt w px) przez app.echoToOE.
// Użycie: photopea plik.psd -f listuj.js -o /tmp_katalog -n x   (kod wyjścia 1 — skrypt nic nie zapisuje; to oczekiwane)
function px(b){ return [b[0].value, b[1].value, b[2].value, b[3].value].join(","); }
function w(l, ind){ for (var i=0;i<l.length;i++){ var x=l[i];
  app.echoToOE(ind + x.name + " :: " + x.typename + (x.kind!==undefined ? " kind=" + x.kind : "") +
               (x.visible ? "" : " [ukryta]") + " [" + px(x.bounds) + "]");
  if (x.layers) w(x.layers, ind + "  "); } }
w(app.activeDocument.layers, "");
app.echoToOE("DOKUMENT " + app.activeDocument.width + "x" + app.activeDocument.height);
