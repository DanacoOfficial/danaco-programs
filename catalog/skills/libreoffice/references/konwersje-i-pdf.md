---
skill: libreoffice
danaco-id: danaco-id-0413
program: libreoffice
plik: references/konwersje-i-pdf.md
temat: "Konwersje między formatami Office i ODF, starsze formaty, PDF z opcjami, PDF/A i PDF/UA z walidacją, kroje i wierność układu"
---

# Konwersje i PDF

Kiedy czytać ten plik: przy zmianie formatu pliku (DOC do DOCX, DOCX do ODT, XLS do XLSX), przy eksporcie do PDF
z wymaganiami (archiwum, e-urząd, dostępność, rozmiar) i gdy wynik konwersji wygląda inaczej niż źródło.

## Spis treści

1. Macierz konwersji
2. Utrata przy konwersji (zmierzona)
3. PDF: opcje eksportu
4. PDF/A i PDF/UA
5. Wierność układu
6. Przepis: PDF/A i PDF/UA z walidacją

## 1. Macierz konwersji

Polecenie podstawowe (z własnym profilem i limitem czasu zapewnia `scripts/konwertuj.sh`):

```
konwertuj.sh FORMAT KATALOG_WYNIKOW PLIK…        # np. konwertuj.sh docx wyniki stare.doc
```

| Z | Na | Uwagi |
|---|---|---|
| DOC, RTF, ODT, DOCX | PDF, DOCX, ODT, RTF, HTML | HTML tworzy też plik PNG z obrazem obok; styl tabeli i tytuł obrazu giną (rozdz. 2) |
| XLS, ODS, XLSX | PDF, XLSX, ODS, CSV | CSV: tylko pierwszy arkusz; separator i kodowanie wg filtra (`SKILL.md`, przepis CSV) |
| PPT, ODP, PPTX | PDF, PPTX, ODP | PNG tylko pierwszy slajd; wszystkie slajdy przez PDF i `pdftoppm` |
| CSV | XLSX | filtr importu `CSV:59,34,76,1,,1045` dla średnika, UTF-8 i polskich liczb |
| PDF | edytowalny dokument | nie LibreOffice (`docling`, `pdftotext`); PDF otwarty w Draw to obrazy i fragmenty tekstu |
| DOCX, XLSX z hasłem otwarcia | odczyt | `msoffcrypto` w `python-biuro`; hasło podaje właściciel pliku |
| pliki z makrami (DOCM, XLSM) | DOCX, XLSX | skrypty `lo.py` otwierają z wyłączonym wykonywaniem makr; makra zostają w pliku źródłowym, nie w wyniku |

Zasada: pliki starszych formatów (DOC, XLS, PPT) konwertuj do OOXML przed edycją, bo python-docx, openpyxl
i python-pptx ich nie czytają.

## 2. Utrata przy konwersji (zmierzona)

Wzorzec raportu (`szablon-raport.docx`) przepuszczony tam i z powrotem:

| Droga | Style akapitów | Styl tabeli | Opis obrazu | Pola (SEQ, numery) |
|---|---|---|---|---|
| DOCX → DOC → DOCX | zachowane | **utracony** (zostają ramki bezpośrednio na komórkach) | **utracony** | zachowane |
| DOCX → ODT → DOCX | zachowane | **utracony** | zachowany | zachowane |
| DOCX → DOCX przez LibreOffice | zachowane | zachowany | zachowany (tytuł scalony z opisem) | zachowane |
| XLSX → XLSX przez LibreOffice | zachowane | n/d | n/d | formuły i paski danych zachowane |

Wniosek: styl tabeli i tekst alternatywny trzeba sprawdzić po każdej konwersji przez format pośredni
(`kontrola-struktury.py` zgłasza `tabela-bez-stylu` i `obraz-bez-opisu`). Starego formatu używaj tylko wtedy, gdy
odbiorca go wymaga, a plik końcowy buduj w OOXML.

## 3. PDF: opcje eksportu

`--convert-to` przyjmuje filtr z opcjami w JSON; `lo.py eksport` buduje je z flag.

| Opcja (JSON) | Flaga `lo.py eksport` | Działanie |
|---|---|---|
| `SelectPdfVersion` (1, 2, 3) | `--pdfa 1\|2\|3` | PDF/A-1b, 2b, 3b |
| `UseTaggedPDF` (true) | `--tagi` | struktura znaczników (nagłówki, akapity, tabele) |
| `PDFUACompliance` (true) | `--ua` | dostępność PDF/UA (włącza znaczniki) |
| `PageRange` (`"1-2"`) | `--strony 1-2` | zakres stron |
| `Quality` (0–100) | JSON | jakość obrazów JPEG |
| `ReduceImageResolution` (true), `MaxImageResolution` (ppi) | JSON | zmniejszenie obrazów dla mniejszego pliku |

Przykład z JSON: `--convert-to 'pdf:writer_pdf_Export:{"SelectPdfVersion":{"type":"long","value":"2"},
"UseTaggedPDF":{"type":"boolean","value":"true"}}'`. Dla arkusza filtr to `calc_pdf_Export`, dla prezentacji
`impress_pdf_Export`; `lo.py` wybiera właściwy sam.

Rozmiar pliku: pliki z dużymi obrazami zmniejszysz `ReduceImageResolution` albo `gs` (`ps2pdf`); sprawdź,
czy obraz po zmniejszeniu ma nadal ≥ 150 ppi przy rozmiarze w dokumencie.

## 4. PDF/A i PDF/UA

| Cel | Eksport | Walidacja |
|---|---|---|
| archiwum, e-urząd, sąd | `lo.py eksport WE WY.pdf --pdfa 2` | `verapdf --flavour 2b` |
| dostępność (EAA, administracja) | `lo.py eksport WE WY.pdf --ua` | `verapdf --flavour ua1` |
| oba | `--pdfa 2 --ua` | oba profile osobno |
| starszy system wymaga PDF/A-1 | `--pdfa 1` | `verapdf --flavour 1b` |
| załącznik w PDF (np. XML e-faktury) | `--pdfa 3` | `verapdf --flavour 3b` |

Zmierzone na wzorcach z `assets/` (LibreOffice 26.2, veraPDF 1.30): PDF/A-2b zgodny dla raportu, zestawienia
i prezentacji; PDF/UA-1 zgodny dla raportu, pisma i umowy; oba profile naraz zgodne dla raportu. Dokument bez opisu
obrazu kończy się niezgodnością PDF/UA, klauzula 7.3-1 („Figure tags shall include an alternative representation”).

Zasady:

- Dostępność zaczyna się w źródle: tytuł dokumentu (właściwość), język (`pl-PL`), nagłówki w stylach Heading,
  opis każdego obrazu, nagłówek w tabelach, kolejność czytania zgodna z kolejnością w pliku.
- PDF/A wymaga osadzenia wszystkich krojów: kroje zainstalowane tu są osadzane, krój spoza listy podmieniony na
  zastępczy jest osadzony jako zastępczy (patrz rozdz. 5).
- Walidacja to dowód; sama opcja eksportu nim nie jest. Plik niezgodny wróć do źródła (opis obrazu, tytuł), nie
  naprawiaj PDF.
- Po łączeniu lub obróbce PDF (`qpdf`, `pdfcpu`) waliduj od nowa.

## 5. Wierność układu

Układ PDF z LibreOffice zgadza się z układem w Wordzie, o ile krój jest ten sam lub ma zamiennik o tych samych
wymiarach liter. Kroje: Calibri → Carlito, Cambria → Caladea, Arial → Arimo lub Liberation Sans, Times New Roman →
Tinos lub Liberation Serif, Courier New → Cousine lub Liberation Mono. Pozostałe (Aptos, Segoe UI, Georgia, Verdana,
Tahoma, Garamond, krój firmowy) są zastępowane krojem o innych wymiarach: zmierzono 7 stron zamiast 6 przy tym
samym tekście, a Aptos wrócił jako Noto Serif (z szeryfami).

| Zagadnienie | Zachowanie | Obrona |
|---|---|---|
| krój bez zamiennika | zmiana łamania i liczby stron | krój z listy w pliku edytowalnym; w PDF dowolny zainstalowany |
| zmiany śledzone w pliku | do PDF idzie tekst wstawiony i usunięty naraz | `lo.py zmiany … akceptuj` przed eksportem |
| pola (spis, numery stron) | wartość z ostatniej aktualizacji | `lo.py aktualizuj` przed eksportem |
| obrazy z plików zewnętrznych | brak obrazu, jeśli ścieżka nie istnieje | osadzaj obrazy w dokumencie |
| nieobsługiwane efekty Worda (WordArt, SmartArt, część kształtów) | uproszczenie lub brak | sprawdź PDF wzrokiem; efekt zastąp obrazem lub zwykłym kształtem |
| rozmiar strony | taki jak w dokumencie | A4 jawnie |

Kontrola po konwersji: `pdfinfo` (strony, rozmiar), `pdffonts` (osadzenie, krój), `pdftotext -layout` (tekst
i polskie znaki), strony PNG (`kontrola-wizualna.py PLIK.pdf`).

## 6. Przepis: PDF/A i PDF/UA z walidacją

```bash przepis
cp "$SKILL_DIR/assets/szablon-raport.docx" raport.docx
/usr/bin/python3 -I "$SKILL_DIR/scripts/lo.py" eksport raport.docx raport.pdf --pdfa 2 --ua
verapdf --flavour 2b --format text raport.pdf | cut -c1-4
verapdf --flavour ua1 --format text raport.pdf | cut -c1-4
pdffonts raport.pdf | awk 'NR>2 && $(NF-4)!="yes" {n++} END {print "nieosadzone:", n+0}'
# oczekiwane: PASS
# oczekiwane: nieosadzone: 0
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `libreoffice` · danaco-id-0413 · plik `references/konwersje-i-pdf.md`
