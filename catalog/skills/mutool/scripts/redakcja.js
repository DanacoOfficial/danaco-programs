// skill: mutool · danaco-id: danaco-id-0420 · program: mutool · plik: scripts/redakcja.js
var argumenty = scriptArgs;
var tryb = argumenty[0];
var doc = Document.openDocument(argumenty[1]);
var wynik = argumenty[2];
var licznik = 0;

function zredagujFrazy(frazy) {
  for (var i = 0; i < doc.countPages(); i++) {
    var strona = doc.loadPage(i);
    for (var f = 0; f < frazy.length; f++) {
      var trafienia = strona.toStructuredText().search(frazy[f]);
      for (var t = 0; t < trafienia.length; t++) {
        var adnotacja = strona.createAnnotation("Redact");
        adnotacja.setQuadPoints(trafienia[t]);
        adnotacja.update();
        licznik++;
      }
    }
    strona.applyRedactions(true, 2);
  }
}

function zredagujObszar(numerStrony, prostokat, trybObrazow) {
  var strona = doc.loadPage(numerStrony - 1);
  var adnotacja = strona.createAnnotation("Redact");
  adnotacja.setRect(prostokat);
  adnotacja.update();
  strona.applyRedactions(true, trybObrazow);
  licznik++;
}

if (tryb === "frazy") {
  zredagujFrazy(argumenty.slice(3));
} else if (tryb === "obszar") {
  var prostokat = argumenty.slice(4, 8).map(parseFloat);
  zredagujObszar(parseInt(argumenty[3]), prostokat, parseInt(argumenty[8]));
} else {
  throw new Error("nieznany tryb: " + tryb + " (dozwolone: frazy, obszar)");
}
doc.save(wynik, "garbage=deflate");
print("zredagowano: " + licznik);

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `mutool` · danaco-id-0420 · plik `scripts/redakcja.js`
