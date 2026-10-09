---
name: mutool
description: "MuPDF 1.27 (`mutool`) – szybkie operacje na PDF, XPS, EPUB i CBZ: prawdziwa redakcja/anonimizacja danych (mutool run + skrypt JS, także na skanach), rasteryzacja stron z wygładzaniem, tekst z pozycjami i krojami (stext.json), łączenie z zakresami stron, czyszczenie i zmniejszanie (clean z próbkowaniem obrazów), wyciąganie fontów i obrazów, ramki stron, audyt rozmiaru, kafelkowanie plakatu, spłaszczanie formularzy. Sięgaj po ten skill przy „zanonimizuj/zaczerń dane w PDF”, „usuń nazwisko/PESEL z dokumentu”, „podgląd strony PDF jako obraz”, „wyciągnij tekst z pozycjami”, „połącz wybrane strony”, „dlaczego PDF jest taki duży”, „wyciągnij obrazy z PDF”. CMYK z profilem ICC i PDF/A – gs; szyfrowanie i bezstratne scalanie – qpdf."
---

# mutool (MuPDF) — szybki silnik PDF z redakcją i skryptami

## 1. Kiedy mutool

MuPDF to lekki silnik renderowania i edycji PDF (także XPS, EPUB, CBZ). Operacje na typowym dokumencie
trwają milisekundy. Najważniejsza przewaga nad resztą narzędzi serwera: **`mutool run`** – skrypty
JavaScript z pełnym API dokumentu, w tym **redakcja**, czyli fizyczne usunięcie treści.

| Zadanie | Narzędzie |
|---|---|
| anonimizacja, usunięcie danych osobowych z PDF | **mutool run** (przepis 1) |
| podgląd strony, miniatura | **mutool draw** (lub `pdftoppm`) |
| tekst z pozycjami i krojami | **mutool draw -F stext.json** |
| zmniejszenie PDF szybko, bez zmiany kolorów | **mutool clean** z próbkowaniem |
| zmniejszenie z kontrolą JPEG, CMYK, PDF/A | `gs` |
| scalanie bez przepisywania treści, szyfrowanie | `qpdf` |
| spady, TrimBox, impozycja | `pdfcpu`, `pdfimpose` |
| tekst w układzie kolumn do czytania | `pdftotext -layout` |

## 2. Uruchamianie

- `mutool` 1.27.0 w `/danaco-nexus/danaco-programs/bin`. Wersja: `mutool -v` (`--version` kończy się kodem 1).
- Kompilacja bez obsługi ICC: przy rasteryzacji i `recolor` pojawia się `warning: ICC support is not
  available` – nie blokuje pracy, ale kolor nie jest zarządzany profilem.
- Składnia: większość podkomend przyjmuje `-o wyjście`; **`clean` przyjmuje wejście i wyjście
  pozycyjnie** (`mutool clean [opcje] we.pdf wy.pdf [strony]`), `-o` daje `unknown option`.

## 3. Redakcja – wiedza, która chroni przed wyciekiem

- **Czarny prostokąt narysowany na stronie nie usuwa tekstu.** Tekst pod spodem nadal kopiuje się,
  wyszukuje i wyciąga `pdftotext`. Redakcja musi usunąć znaki ze strumienia treści.
- Na **skanach** dane są pikselami obrazu. Redakcja z pozostawieniem obrazu (tryb 0) zostawia
  oryginalny skan w pliku – wystarczy wyciągnąć obraz `pdfimages`.
- Dane bywają też w metadanych (`Title`, `Author`), zakładkach, komentarzach, załącznikach i warstwie
  OCR. Sprawdź je po redakcji.
- Kontrola skuteczności: `pdftotext` i `mutool grep` nie znajdują frazy, a obraz strony pokazuje
  czarne pola tam, gdzie trzeba.

### Przepis 1. Usunięcie wszystkich wystąpień fraz (dokument z tekstem)

`references/anonimizuj.js`:
```javascript
var we = scriptArgs[0], wy = scriptArgs[1], frazy = scriptArgs.slice(2);
var doc = Document.openDocument(we), licznik = 0;
for (var i = 0; i < doc.countPages(); i++) {
  var strona = doc.loadPage(i);
  for (var f = 0; f < frazy.length; f++) {
    var trafienia = strona.toStructuredText().search(frazy[f]);
    for (var t = 0; t < trafienia.length; t++) {
      var a = strona.createAnnotation("Redact"); a.setQuadPoints(trafienia[t]); a.update(); licznik++;
    }
  }
  strona.applyRedactions(true, 0);   // true = czarne pole; 0/1/2 = obrazy: bez zmian / usuń / zamaż piksele
}
doc.save(wy, "garbage=deflate");
print("zredagowano: " + licznik);
```
```bash
mutool run references/anonimizuj.js oferta.pdf oferta-anon.pdf "Danaco" "2 450,00 zł"
mutool grep "Danaco" oferta-anon.pdf; echo $?            # 1 = nie znaleziono
pdftotext oferta-anon.pdf - | grep -c "2 450"            # 0
```
Sprawdzone 01.10.2026: `zredagowano: 2`, 0,01 s; `mutool grep` kod 1, `pdftotext` bez frazy; na
obrazie strony czarne pola w nagłówku i w komórce tabeli, reszta tabeli nietknięta. **Pułapka:**
`strona.search()` zwracało pustą listę mimo obecności tekstu; działa `toStructuredText().search()`.
Wyszukiwanie dotyczy dokładnego ciągu – NIP, PESEL, numery kont wyszukuj w różnych zapisach (ze
spacjami i bez) albo znajdź je wyrażeniem regularnym w tekście (`mutool draw -F txt`) i przekaż
skryptowi konkretne wystąpienia.

### Przepis 2. Redakcja obszaru na skanie

`references/obszar.js` (prostokąt w punktach PDF, trzeci argument = tryb obrazów):
```bash
mutool run references/obszar.js skan.pdf skan-anon.pdf 2
```
Sprawdzone 01.10.2026 na skanie oferty:

| Tryb | Co zostaje w pliku | Ocena |
|---|---|---|
| 0 | cały oryginalny obraz, czarne pole tylko na wierzchu | **wyciek** – `pdfimages` odda nazwę firmy |
| 1 | obraz usunięty w całości (`pdfimages`: 0 obrazów) | bezpieczne, ale znika cała strona skanu |
| 2 | obraz z wybielonymi pikselami pod polem (2421 pikseli zmienionych) | **właściwy wybór dla skanów** |

Współrzędne: punkty od lewego górnego rogu strony (A4 = 595×842). Znajdziesz je w `stext.json`
skanu po OCR (`ocrmypdf`) albo mierząc na podglądzie (piksel × 72 / DPI).

## 4. Pozostałe przepisy

### Przepis 3. Podgląd strony (z wygładzaniem)
```bash
mutool draw -q -r 150 -o strona_%02d.png dokument.pdf          # wszystkie strony
mutool draw -q -w 400 -o miniatura.png dokument.pdf 1          # strona 1, szerokość 400 px
mutool draw -q -r 300 -c gray -o ocr_%02d.png skan.pdf          # do OCR
```
Wygładzanie jest domyślnie włączone (`-A 8`); `-A 0` tylko do porównań pikselowych. A4 przy 150 dpi
= 1241×1754 px (24 ms na stronę w teście). Bez `-q` program wypisuje postęp na stderr.

### Przepis 4. Tekst z pozycjami i krojami
```bash
mutool draw -F txt -o - dokument.pdf 1              # zwykły tekst strony 1
mutool draw -F stext.json -o strona.json dokument.pdf 1
```
Sprawdzone: w `stext.json` każdy wiersz ma `text`, `bbox` (`x, y, w, h` w punktach) i `font` (`name:
VWJQAX+DejaVuSans-Bold`, `weight: bold`, `size: 14`). Rozmiar i grubość kroju pozwalają odtworzyć
hierarchię nagłówków albo znaleźć pola formularza po położeniu. Pole `family` bywa zgadywane źle
(`serif` dla DejaVu Sans) – opieraj się na `name`.

### Przepis 5. Łączenie z zakresami stron
```bash
mutool merge -o pakiet.pdf oferta.pdf 2-3 regulamin.pdf 1 zalaczniki.pdf
```
Sprawdzone: `Pages: 3`. Po pliku można podać strony (`1-3,5`, `N` = ostatnia). Zakładki źródeł nie
przechodzą – do scalania z zachowaniem struktury `qpdf --empty --pages …`.

### Przepis 6. Zmniejszenie PDF ze zdjęciami (szybko)
```bash
mutool clean -gggz -Z --color-image-subsample-method bicubic --color-image-subsample-dpi 200 \
  --color-image-recompress-method jpeg:85 katalog.pdf katalog-maly.pdf
```
Sprawdzone 01.10.2026 (katalog 2,74 MB, zdjęcia 271–452 ppi): **0,26 s**, 1,25 MB, zdjęcia 200 ppi,
SSIM strony 0,99. Dla porównania `gs` z 200 ppi i JPEG q85: 547 KB, SSIM 0,97, ok. 1 s (skill `gs`).
Wybór: mutool – szybko i z wyższą jakością; gs – mniejszy plik. Samo `clean -gggz` bez opcji obrazów
nie zmniejsza zdjęć (2 742 927 B z 2 743 329 B). `clean` bez `-z` rozpakowuje strumienie i plik
**rośnie** – do inspekcji `-d`, do dostawy `-z`. `-l` (linearyzacja) nie jest już obsługiwane – użyj
`qpdf --linearize`.

### Przepis 7. Dlaczego plik jest duży
```bash
mutool audit -o audyt.html dokument.pdf      # udział fontów, obrazów, treści w rozmiarze
pdfimages -list dokument.pdf                 # rozdzielczość i kompresja każdego obrazu
mutool info dokument.pdf                     # fonty (osadzone, podzbiór), obrazy, ramki
```
Typowe przyczyny: zdjęcia > 300 ppi, obrazy bez kompresji, pełne (niepodzbiorowe) fonty, wielokrotnie
osadzony ten sam obraz po scalaniu (`clean -ggg` łączy duplikaty).

### Przepis 8. Wyciągnięcie zasobów
```bash
mkdir zasoby && cd zasoby && mutool extract ../dokument.pdf     # font-NNNN.ttf, image-NNNN.png/jpg
```
Pliki trafiają do bieżącego katalogu. Fonty bywają podzbiorami (tylko użyte znaki) – nie nadają się
do dalszego składu.

### Przepis 9. Ramki stron przed drukiem
```bash
mutool pages dokument.pdf | grep -E 'MediaBox|TrimBox|BleedBox'
```
Gdy `TrimBox` = `MediaBox`, dokument nie ma spadów – mutool ich nie doda; spady przygotowuje się w
źródle (skład), a ramki ustawia `pdfcpu boxes add`.

### Przepis 10. Inne
| Polecenie | Zastosowanie |
|---|---|
| `mutool poster -x 2 -y 2 a1.pdf kafelki.pdf` | plakat na 4 arkusze (bez zakładek klejenia) |
| `mutool bake formularz.pdf plaski.pdf` | spłaszczenie pól formularza do treści (przed wysyłką, archiwum) |
| `mutool recolor -c gray -o szary.pdf we.pdf` | szarość bez zarządzania kolorem |
| `mutool show we.pdf trailer` / `xref` / `N` | surowe obiekty – diagnoza uszkodzeń |
| `mutool clean -D -p HASŁO we.pdf wy.pdf` | zdjęcie szyfrowania przy znanym haśle |
| `mutool grep "fraza" *.pdf` | szukanie w wielu PDF (kod 1 = brak trafień) |
| `mutool convert -F txt -o wy.txt we.epub` | tekst z EPUB/XPS/CBZ |

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „zaczernione” dane nadal w `pdftotext` | czarny prostokąt zamiast redakcji | przepis 1 |
| dane ze skanu da się odzyskać po redakcji | `applyRedactions(true, 0)` zostawia obraz | tryb 2 (przepis 2) |
| `zredagowano: 0` mimo widocznego tekstu | `Page.search()` | `toStructuredText().search()`; sprawdź dokładny zapis frazy |
| `unknown option -o` w `clean` | `clean` ma argumenty pozycyjne | `mutool clean we.pdf wy.pdf` |
| plik po `clean` większy | brak `-z` | `-gggz` |
| `clean` nie zmniejsza zdjęć | brak opcji próbkowania | przepis 6 |
| `warning: ICC support is not available` | MuPDF bez lcms | ignoruj; kolor do druku przez `gs` |
| `mutool --version` kod 1 | brak takiej opcji | `mutool -v` |

## 6. Kontrola wyniku

- Redakcja: `mutool grep` (kod 1), `pdftotext … | grep -c` (0), `pdfimages -list` (tryb obrazów),
  `pdfinfo` (metadane bez danych osobowych), podgląd strony.
- Zmniejszanie: rozmiar, `pdfimages -list` (ppi), porównanie podglądu z oryginałem.
- Scalanie: `mutool info wynik.pdf | grep Pages` = suma oczekiwanych stron.
- Kod wyjścia 0 przy każdej operacji w skrypcie.

## 7. Łączenie z innymi programami

- `ocrmypdf` (warstwa tekstu na skanie) → `mutool draw -F stext.json` (położenie danych) →
  przepis 2 (redakcja obszarów, tryb 2).
- `docling`/`pdftotext` (znalezienie danych osobowych) → przepis 1.
- `mutool draw` → `tesseract`/`paddleocr` (OCR stron) albo `magick compare` (porównanie wersji).
- `mutool clean` → `qpdf --linearize` (szybkie otwieranie w przeglądarce).

## 8. Licencja

MuPDF – AGPL-3.0 (wersja komercyjna u Artifex). Użycie narzędzia na serwerze do przetwarzania plików
nie nakłada obowiązków na dokumenty; wbudowanie biblioteki w rozpowszechniany produkt – AGPL lub
licencja komercyjna.
