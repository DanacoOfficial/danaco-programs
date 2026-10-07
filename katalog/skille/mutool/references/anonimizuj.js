// Prawdziwe usunięcie (redakcja) wszystkich wystąpień fraz z PDF.
// Użycie: mutool run anonimizuj.js wejscie.pdf wyjscie.pdf "fraza1" ["fraza2" ...]
var we = scriptArgs[0], wy = scriptArgs[1], frazy = scriptArgs.slice(2);
var doc = Document.openDocument(we);
var licznik = 0;
for (var i = 0; i < doc.countPages(); i++) {
  var strona = doc.loadPage(i);
  for (var f = 0; f < frazy.length; f++) {
    var trafienia = strona.toStructuredText().search(frazy[f]);   // Page.search() zwraca tu pustą listę
    for (var t = 0; t < trafienia.length; t++) {
      var a = strona.createAnnotation("Redact");
      a.setQuadPoints(trafienia[t]);
      a.update();
      licznik++;
    }
  }
  strona.applyRedactions(true, 0);   // true = czarny prostokąt, 0 = obrazy pod spodem bez zmian
}
doc.save(wy, "garbage=deflate");
print("zredagowano: " + licznik);
