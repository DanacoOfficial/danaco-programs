// Użycie: photopea mockup.psd -f zmien_tlo.js -o wynik -n nazwa   (nazwy warstw "Bg"/"Rechteck 1" i kolor — dostosuj do pliku)
// Zmiana tła mockupu: ukryj warstwę wypełnienia "Bg" i dodaj pod spodem nową warstwę w kolorze marki.
function znajdz(w, n){ for (var i=0;i<w.length;i++){ if (w[i].name==n) return w[i]; if (w[i].layers){ var r=znajdz(w[i].layers,n); if(r) return r; } } return null; }
var d = app.activeDocument, bg = znajdz(d.layers, "Bg");
var nowa = d.artLayers.add(); nowa.name = "Tlo marki";
var c = new SolidColor(); c.rgb.hexValue = "E8E6F0";
d.selection.selectAll(); d.selection.fill(c); d.selection.deselect();
nowa.move(d.layers[d.layers.length-1], ElementPlacement.PLACEAFTER);   // na sam dół
bg.visible = false;
var r = znajdz(d.layers, "Rechteck 1"); if (r) r.visible = false;
d.saveToOE("png");
