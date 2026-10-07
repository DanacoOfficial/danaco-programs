// Użycie: photopea projekt.png mockup.psd -f wstaw_projekt.js -o wynik -n nazwa   (projekt PIERWSZY, mockup OSTATNI = aktywny)
// Proporcje projektu = proporcje warstwy-celu (inaczej obraz zostanie rozciągnięty) — przytnij wcześniej magickiem.
// Wstawia projekt (pierwszy otwarty plik) w prostokąt warstwy-celu mockupu (ostatni plik = aktywny).
var CEL = "PUT YOUR SCREEN HERE";
function znajdz(warstwy, nazwa){ for (var i=0;i<warstwy.length;i++){ var x=warstwy[i]; if (x.name==nazwa) return x; if (x.layers){ var r=znajdz(x.layers,nazwa); if(r) return r; } } return null; }
var mock = app.activeDocument, proj = app.documents[0];
var cel = znajdz(mock.layers, CEL);
if (!cel) { app.echoToOE("BRAK warstwy " + CEL); }
var b = cel.bounds, x0=b[0].value, y0=b[1].value, x1=b[2].value, y1=b[3].value;
app.echoToOE("cel: " + [x0,y0,x1,y1].join(","));
app.activeDocument = proj; proj.selection.selectAll(); proj.selection.copy();
app.activeDocument = mock; mock.activeLayer = cel;
mock.paste();                                   // wklejona warstwa nad celem
var w = mock.activeLayer, wb = w.bounds;
var sx = (x1-x0)/(wb[2].value-wb[0].value)*100, sy = (y1-y0)/(wb[3].value-wb[1].value)*100;
w.resize(sx, sy, AnchorPosition.TOPLEFT);
wb = w.bounds; w.translate(x0 - wb[0].value, y0 - wb[1].value);
wb = w.bounds; app.echoToOE("wklejone: " + [wb[0].value,wb[1].value,wb[2].value,wb[3].value].join(","));
mock.saveToOE("png");
