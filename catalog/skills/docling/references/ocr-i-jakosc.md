---
skill: docling
danaco-id: danaco-id-0392
program: docling
plik: references/ocr-i-jakosc.md
temat: "Silniki OCR w docling na skanach, ograniczenia rozpoznawania układu i kontrola jakości wyniku"
---

# OCR, ograniczenia i kontrola jakości

## Kiedy czytać ten plik

Gdy dokument jest skanem albo ma zepsutą warstwę tekstu, gdy wynik ma błędy w kwotach, zgubione
tabele lub złą kolejność, i przed oddaniem wyniku konwersji dalej (klient, RAG, arkusz).

## Silniki OCR na skanie (próba z 01.10.2026)

Skan oferty 150 dpi, obrót 1,2°, szum, JPEG jakości 70:

| Silnik | Czas | Wynik |
|---|---|---|
| `rapidocr` (domyślny, PP-OCRv6) | 7 s | tabela poprawna; `zł` → `zt` w 2 z 3 komórek; jeden punkt listy przed akapitem wstępu |
| `tesseract --ocr-lang pol` | 9 s | tekst poprawny, tabela rozbita (`&#124;`, `z1 ani`) |
| `easyocr --ocr-lang pl,en` | 10 s | błędy liter (`podstawovy`, `2ł`), pusta komórka ceny, zgubione punkty listy |

Na skanie 200 dpi bez szumu (próba 10.10.2026) RapidOCR dał wynik identyczny z PDF z warstwą tekstu.
Zostaw RapidOCR; obraz popraw przed OCR (`magick skan.png -deskew 40% -normalize wynik.png`), a po OCR
zawsze szukaj typowych pomyłek w kwotach: `grep -n -E '\bzt\b|2ł|z/|[0-9]O[0-9]' wynik.md`.

## Ograniczenia rozpoznawania (sprawdzone)

- Tabela bez linii (sama typografia) nie jest wykrywana — trafia do Markdown jako jeden akapit
  liczb. Takie tabele: `camelot -flavor stream` albo `pdftotext -layout`.
- Tabela ze scalonymi nagłówkami jest poprawna, ale nagłówki są spłaszczane (`I półrocze - Q1`;
  w DataFrame `I półrocze.Q1`).
- Typografia jest normalizowana: półpauza i pauza wychodzą jako `-`, pogrubienia znikają. Wierny
  tekst z formatowaniem daje DOCX lub HTML źródłowy przez `pandoc`.
- Poziomy nagłówków z PDF są spłaszczane: w Markdown wszystkie `##`, w API `level` = 1 także dla
  podsekcji (próba 10.10.2026 na PDF z typst). Hierarchię odtwarzaj z numeracji nagłówków albo z
  dokumentu źródłowego; DOCX zachowuje poziomy lepiej.
- Liczby w tabelach zostają tekstem (`10 500`, `1 200,00 zł`) — przed obliczeniami usuń spacje,
  zamień przecinek na kropkę i porównaj sumy z wierszem „Razem”.

## Kontrola jakości wyniku

| Sprawdzenie | Jak | Próg |
|---|---|---|
| kompletność tekstu | `pdftotext -layout we.pdf - \| wc -w` kontra `wc -w wynik.md` | różnica poniżej 5% (bez nagłówków stron) |
| tabele | `grep -c '^\|-' wynik.md` kontra liczba tabel w dokumencie; wiersze i sumy | 100% wierszy |
| kwoty po OCR | `grep` na `zt`, `2ł`, `O` zamiast `0` | 0 trafień |
| tabele bez linii | długie akapity z samymi liczbami w `.md` | przenieś na `camelot` |
| kolejność czytania | początek każdej strony przy dwóch kolumnach i ramkach | zgodna z oryginałem |

## Zasoby

OCR dokumentu 12 stron zajmuje ok. 2,1 GB RAM. Czas: 12 stron 24 s z OCR i 13 s z `--no-ocr`
(próba 01.10.2026 przy wolnym serwerze); przy obciążeniu kilkakrotnie dłużej. Jedno ciężkie zadanie
naraz, `nice`, `timeout`, `OMP_NUM_THREADS` równe `--num-threads`; duży dokument dziel `--page-range`
albo zmniejsz `--page-batch-size`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `docling` · danaco-id-0392 · plik `references/ocr-i-jakosc.md`
