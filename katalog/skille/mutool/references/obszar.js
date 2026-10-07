// Redakcja prostokątnego obszaru strony 1 (np. na skanie). Użycie: mutool run obszar.js we.pdf wy.pdf TRYB_OBRAZÓW
// Redakcja prostokąta (x0,y0,x1,y1 w punktach) na stronie skanu; tryb obrazów: 0 bez zmian, 1 usuń obraz, 2 zamaż piksele
var doc = Document.openDocument(scriptArgs[0]);
var tryb = parseInt(scriptArgs[2]);
var p = doc.loadPage(0);
var a = p.createAnnotation("Redact");
a.setRect([180, 50, 260, 75]);
a.update();
p.applyRedactions(true, tryb);
doc.save(scriptArgs[1], "garbage=deflate");
