---
skill: libreoffice
danaco-id: danaco-id-0413
program: libreoffice
plik: references/integracje.md
temat: "Współpraca LibreOffice z innymi programami serwera: unoserver, carbone-render, docxcompose, pandoc, pdfcpu, ocrmypdf, verapdf, diff-pdf, typografia-pl; potoki dokumentów"
---

# Integracje i potoki

Kiedy czytać ten plik: gdy zadanie przekracza jeden program (skan do archiwum, seria pism z numeracją, Markdown do
dokumentu w identyfikacji klienta) albo gdy trzeba wybrać sąsiedni program zamiast LibreOffice.

## Spis treści

1. Mapa programów
2. Potoki
3. Kolejność prac nad treścią
4. Granice odpowiedzialności

## 1. Mapa programów

| Potrzeba | Program | Uwaga |
|---|---|---|
| wiele konwersji w pętli | `unoserver` + `unoconvert` | serwer startuje raz (5–8 s), konwersja ok. 0,2 s; paczki tych programów opisują port, profil i zatrzymanie |
| jedna konwersja, PDF/A, PDF/UA | `libreoffice` (`konwertuj.sh`, `lo.py eksport`) | pełny silnik układu |
| dokument z szablonu i danych z pętlą, formaty `formatC`, `formatD` | `carbone-render` | PDF przez LibreOffice; kontrola `kontrola_wyniku.py` |
| seria pism z płaskich pól | `zamien-tekst.py` (ta paczka) | bez LibreOffice, 80 ms na plik |
| pętle w tabelach Worda | `docxtpl` w `python-dokumenty-2` | `{%tr for %}` |
| łączenie DOCX | `docxcompose` | pierwszy plik jest wzorcem; zawsze `-o` |
| biblioteki do własnych skryptów | `python-dokumenty-2` (python-docx, python-pptx, openpyxl, xlsxwriter, pypdf, pdfplumber, docxtpl), `python-biuro` (docxcompose, msoffcrypto, oletools) | LibreOffice UNO tylko w systemowym `/usr/bin/python3` |
| Markdown, HTML do DOCX, DOCX do Markdown | `pandoc` | wzorce z `assets/` przez `md-do-szablonu.py`; domyślny `reference.docx` pandoc ma krój Aptos i papier Letter |
| tekst z DOCX | `pandoc -t plain` | nie `--convert-to txt` |
| struktura dokumentu do Markdown | `docling`, `markitdown`, `tika` | bez układu strony |
| skład od zera, bez przekazywania pliku do edycji | `typst`, `weasyprint`, `quarto` | tam, gdzie nikt nie będzie edytował pliku |
| PDF: łączenie, dzielenie | `qpdf`, `pdfcpu` | zakładki: qpdf |
| PDF: stemple, numeracja, ramki druku, hasła, formularze | `pdfcpu` | polskie znaki wymagają fontu TrueType w stemplu |
| PDF: CMYK, kompresja, PDF/A z gotowego PDF | `gs` | wynik z LibreOffice jest już PDF/A, jeśli wyeksportowano z `--pdfa` |
| PDF: walidacja PDF/A i PDF/UA | `verapdf` | raport XML i `podsumuj-raport.py` |
| PDF: preflight pod drukarnię | `danaco-preflight` | spad, CMYK, rozdzielczość |
| skan do przeszukiwalnego PDF | `ocrmypdf -l pol` | wynik PDF/A-2b; mocniejsze silniki: `paddleocr`, `ocr-vlm` |
| porównanie wyglądu dwóch PDF | `diff-pdf` | kod 0/1/3; program wymaga ekranu (nakładka ustawia) |
| porównanie tekstu | `pandoc -t plain` i `diff -u` | wiersze zmienionych akapitów |
| podpis PAdES | `pyhanko` | po zapisie PDF nie zmieniaj pliku |
| pisownia i gramatyka | `languagetool`, `hunspell` | przed typografią |
| polska typografia | `typografia-pl` (silnik), `typografia-dokumentu.py` (DOCX i PPTX) | na końcu zmian treści |
| styl prozy i spójność terminów | `vale` | przed składem |
| dane do arkusza | `python-dane`, `duckdb` | wynik do XLSX przez xlsxwriter |
| ikony, krój, zasoby graficzne | dziedziny `grafika` i `danaco` | obrazy do dokumentu: ≥ 150 ppi |

## 2. Potoki

### Markdown do dokumentu w identyfikacji klienta, PDF/A i PDF/UA

```
md-do-szablonu.py tresc.md szablon-raport.docx dokument.docx
typografia-dokumentu.py dokument.docx dokument.docx
kontrola-struktury.py dokument.docx
lo.py spis dokument.docx dokument.docx                # gdy dokument > 8 stron
lo.py eksport dokument.docx dokument.pdf --pdfa 2 --ua
verapdf --flavour 2b … ; verapdf --flavour ua1 …
kontrola-wizualna.py dokument.docx
```

### Seria pism z numeracją i jednym plikiem zbiorczym

```
zamien-tekst.py (pętla)            -> docx/*.docx
konwertuj.sh pdf pdf docx/*.docx   -> pdf/*.pdf (jedna konwersja)
pdfcpu stamp add … pdf/*.pdf       -> numeracja "Strona %p z %P" z fontem Roboto-Regular
qpdf --empty --pages pdf/*.pdf -- zbiorczy.pdf
```

### Skan do archiwum

```
ocrmypdf -l pol --skip-text skan.pdf skan-ocr.pdf     # PDF/A-2b z warstwą tekstu
verapdf --flavour 2b skan-ocr.pdf
```

Skan dokumentu, który ma wrócić jako edytowalny DOCX, nie przechodzi przez LibreOffice: `docling` albo `paddleocr` czytają
strukturę, potem `md-do-szablonu.py` składa dokument we wzorcu.

### Poprawki klienta

```
lo.py porownaj stary.docx nowy.docx porownanie.docx
lo.py lista-zmian porownanie.docx
konwertuj.sh pdf v1 stary.docx ; konwertuj.sh pdf v2 nowy.docx
diff-pdf -v -s -m --output-diff=roznice.pdf v1/stary.pdf v2/nowy.pdf
lo.py zmiany porownanie.docx zaakceptowany.docx akceptuj
```

## 3. Kolejność prac nad treścią

1. Treść i struktura (koncepcja, nagłówki-wnioski).
2. Pisownia i gramatyka (`languagetool`).
3. Styl (`vale`, jeśli projekt ma reguły).
4. Układ i style (wzorzec z `assets/`).
5. Typografia (`typografia-dokumentu.py`) jako ostatnia zmiana treści.
6. Pola, spis, numery stron (`lo.py aktualizuj`, `spis`).
7. Kontrola (`kontrola-struktury.py`, `kontrola-wizualna.py`), poprawki, powtórzenie.
8. Eksport do PDF, walidacja, podpis (podpis ostatni).

Każdy późniejszy krok może zepsuć wynik wcześniejszego, więc kolejność jest ważna: typografia po pisowni, pola po
typografii, podpis po eksporcie.

## 4. Granice odpowiedzialności

| Ta paczka | Inna paczka |
|---|---|
| edycja i wygląd DOCX, XLSX, PPTX, PDF/A z dokumentów | `pdfcpu`: edycja PDF i formularze interaktywne |
| `konwertuj.sh`, `lo.py`, wzorce i kontrole | `unoserver`, `unoconvert`: usługa konwersji, port, profil |
| zamiana pól płaskich | `carbone-render`: formaty kwot i dat, pętle, PDF z szablonu |
| przelewanie treści do wzorca | `docxcompose`: łączenie plików DOCX |
| typografia w DOCX i PPTX | `typografia-pl`: silnik reguł i zwykły tekst |
| kontrola wizualna dokumentów | `diff-pdf`: porównanie dwóch PDF; `verapdf`: walidacja zgodności |
| skan do tekstu | `ocrmypdf`, `paddleocr`, `ocr-vlm` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `libreoffice` · danaco-id-0413 · plik `references/integracje.md`
