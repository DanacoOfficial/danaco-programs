---
skill: pdfcpu
danaco-id: danaco-id-0429
program: pdfcpu
plik: references/integracje.md
temat: "Potoki z libreoffice, qpdf, mutool, pdftk, verapdf, ocrmypdf, gs i typst"
---

# Integracje

Kiedy czytać ten plik: gdy zadanie przekracza `pdfcpu` albo zaczyna się przed nim (dokument Office, skan) lub kończy
po nim (zgodność z archiwum, zmniejszenie, redakcja).

## 1. Potok codziennej pracy z plikami

```
DOCX/XLSX/PPTX/ODT --libreoffice--> PDF --pdfcpu--> łączenie, numeracja, znaki, formularze, hasło --> kontrola zrzutem
skan (obraz, PDF bez tekstu) --ocrmypdf--> PDF z warstwą tekstu --pdfcpu--> dalej jak wyżej
```

| Etap | Program | Uwaga |
|---|---|---|
| dokument Office do PDF | `libreoffice` (skrypt `konwertuj.sh` w jego paczce) | własny profil, `timeout -k 3`; kroje z metrycznym zamiennikiem (Calibri, Cambria, Arial, Times New Roman) |
| numer strony już w stopce źródła | wyłącz w źródle albo nie stempluj | podwójna numeracja (przykład 3 w `przyklady-rozpracowane.md`) |
| skan | `ocrmypdf` | najpierw OCR, potem stemple; stempel nie zakłóca warstwy tekstu |
| łączenie, strony, stemple, formularze, ramki, hasło | `pdfcpu` | |
| łączenie z zachowaniem zakładek źródeł, linearyzacja, naprawa | `qpdf` | `qpdf --empty --pages a.pdf b.pdf -- razem.pdf` |
| zrzut strony, redakcja danych, spłaszczanie | `mutool` | redakcja przez `mutool run`, nie przez prostokąt |
| zmniejszenie, CMYK, PDF/A z profilem | `gs` | zmniejszaj przed szyfrowaniem |
| zgodność PDF/A, PDF/UA | `verapdf` | `pdfcpu validate` tego nie sprawdza |
| papier firmowy pod treść, tytuł i zakładki z polskimi znakami, formularze zbudowane w innym narzędziu | `pdftk` | `background`, `update_info_utf8`; dla formularza z `pdfcpu` i polskimi znakami: wypalenie z tej paczki |
| skład dokumentu do PDF (typst, LaTeX) | `typst` | spad w składzie (216 × 303 mm), potem `boxes add` |

## 2. Przekazywanie plików

- Wynik jednego programu jest wejściem następnego; nazwij etapy (`etap1.pdf`, `etap2.pdf`), nie nadpisuj źródła.
- Katalogi robocze w `$TMPDIR` lub w katalogu projektu; po zakończeniu wynik do projektu (`$TMPDIR` jest czyszczony).
- `qpdf` działa pod profilem AppArmor: pliki z rozszerzeniem `.pdf` w katalogach roboczych (kopia do `$TMPDIR`, gdy
  `Permission denied`).

## 3. Kiedy przejść z pdfcpu na inny program

| Sytuacja | Program |
|---|---|
| wymagana zgodność PDF/A lub PDF/UA | `gs` do konwersji, `verapdf` do kontroli |
| zdjęcia za duże | `gs` albo `mutool clean` z próbkowaniem |
| redakcja danych osobowych | `mutool` |
| plik uszkodzony, `validate` nie przechodzi | `qpdf` (naprawa), `mutool clean` |
| zakładki źródeł mają przetrwać scalanie | `qpdf` |
| impozycja na arkusze drukarskie | `pdfimpose` |
| porównanie wersji PDF | `diff-pdf` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pdfcpu` · danaco-id-0429 · plik `references/integracje.md`
