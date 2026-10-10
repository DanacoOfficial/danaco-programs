---
name: unoconvert
description: "unoconvert 3.7 zleca konwersję działającemu unoserver (LibreOffice 26.2): DOCX, ODT, RTF, PPTX, XLSX, CSV i HTML do PDF, PDF/A, PDF/UA i między formatami biurowymi w ułamku sekundy, z plików albo ze stdin na stdout, z opcjami filtra eksportu (wersja PDF, znakowanie, separator CSV) i filtrem wejścia. Używaj zawsze, gdy pada: zamień dokumenty Word na PDF, PDF/A z DOCX do archiwum, dostępny PDF z Worda, arkusz do CSV ze średnikiem, prezentacja do PDF, konwersja setek plików biurowych, dlaczego PDF z Worda wygląda inaczej. Bez uruchomionego unoserver nie zadziała; jeden plik bez serwera skonwertuje libreoffice."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0466
  program: unoconvert
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "3.7"
---

# unoconvert

Klient XML-RPC unoservera. Ścieżki plików przy serwerze lokalnym czyta sam serwer, więc wynik
zależy od krojów, profilu i wersji LibreOffice po stronie serwera. Każde wywołanie owijaj
w `timeout` — bez serwera program nie kończy się błędem, tylko czeka.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `unoconvert` → środowisko `dokumenty/unoserver/srodowisko` |
| wersje | unoconvert 3.7, LibreOffice 26.2.6.3 w unoserver |
| serwer | `P=$(sh $SKILL_DIR/scripts/serwer-uno.sh start KATALOG)`, na koniec `… stop KATALOG` |
| czas | ok. 0,2 s na dokument przy działającym serwerze |

Kiedy co innego: start i zatrzymanie serwera, kilka serwerów — `unoserver`; jeden plik bez serwera —
`libreoffice --headless --convert-to`; dokument z szablonu i danych — `carbone-render`; Markdown —
`pandoc`; PDF do edytowalnego dokumentu — `docling`.

## Opcje

| Opcja | Działanie |
|---|---|
| `WE WY` | pliki; `-` to stdin albo stdout (wtedy wymagane `--convert-to`) |
| `--convert-to pdf/docx/odt/xlsx/csv/…` | format wyniku, gdy nie wynika z rozszerzenia |
| `--filter-option nazwa=wartość` | opcja filtra eksportu, powtarzalna; dla CSV lista pozycyjna `59,34,76` |
| `--input-filter "HTML (StarWriter)"` | filtr wejścia, gdy autodetekcja wybiera zły typ dokumentu |
| `--output-filter writer_pdf_Export` | jawny filtr eksportu |
| `--update-index` | odświeżenie spisów treści przed eksportem (wolniej) |
| `--port`, `--host`, `--password` | serwer i hasło dokumentu |

## Przepisy

### DOCX do PDF i kroje zamienne

```bash przepis
P=$(sh $SKILL_DIR/scripts/serwer-uno.sh start serwer)
printf '<html><head><meta charset="utf-8"><title>Umowa</title></head><body><h1>Umowa współpracy</h1><p style="font-family:Calibri">Zażółć gęślą jaźń.</p><table border="1"><tr><td>Kwota</td><td>1 249,50 zł</td></tr></table></body></html>' > u.html
timeout 60 unoconvert --quiet --port "$P" --input-filter "HTML (StarWriter)" --convert-to docx u.html umowa.docx
timeout 60 unoconvert --quiet --port "$P" umowa.docx umowa.pdf
pdffonts umowa.pdf | grep -o 'Carlito-Regular'; pdftotext umowa.pdf - | grep -E 'Zażółć|1 249,50'
sh $SKILL_DIR/scripts/serwer-uno.sh stop serwer
# oczekiwane: Carlito-Regular
# oczekiwane: Zażółć gęślą jaźń.
# oczekiwane: 1 249,50 zł
# oczekiwane: zatrzymany
# limit: 300
```

Calibri zastępuje Carlito o identycznych metrykach (układ wierszy i stron bez zmian), Cambria —
Caladea, Arial i Times New Roman — Liberation. Kroje bez zamiennika (Aptos, firmowe) dostają krój
o innych metrykach: inne łamanie i liczba stron. HTML bez filtra wejścia otwiera się jako dokument
WWW, którego nie da się zapisać do DOCX (`Could not find an export filter from com.sun.star.text.WebDocument`).

### PDF/A-2b i PDF/UA

```bash przepis
P=$(sh $SKILL_DIR/scripts/serwer-uno.sh start serwer)
printf '<html><head><meta charset="utf-8"><title>Umowa</title></head><body><h1>Umowa</h1><p>Treść.</p></body></html>' > u.html
timeout 60 unoconvert --quiet --port "$P" --input-filter "HTML (StarWriter)" --convert-to docx u.html umowa.docx
timeout 60 unoconvert --quiet --port "$P" --filter-option SelectPdfVersion=2 umowa.docx archiwum.pdf
timeout 60 unoconvert --quiet --port "$P" --filter-option SelectPdfVersion=2 --filter-option UseTaggedPDF=true --filter-option PDFUACompliance=true umowa.docx dostepny.pdf
sh $SKILL_DIR/scripts/serwer-uno.sh stop serwer
verapdf --flavour 2b --format text archiwum.pdf | cut -c1-4
verapdf --flavour ua1 --format text dostepny.pdf | cut -c1-4
# oczekiwane: zatrzymany
# oczekiwane: PASS
# limit: 300
```

`SelectPdfVersion`: 1 = PDF/A-1b, 2 = PDF/A-2b, 3 = PDF/A-3b. PDF/UA wymaga tytułu dokumentu
(w Wordzie: Plik → Właściwości); bez niego veraPDF zgłasza regułę 7.1-9 (`dc:title`).

### Arkusz do CSV ze średnikiem i strumienie

```bash przepis
P=$(sh $SKILL_DIR/scripts/serwer-uno.sh start serwer)
printf 'nr,kwota,miasto\nFV/1,1000.50,Łódź\n' > dane.csv
timeout 60 unoconvert --quiet --port "$P" --convert-to xlsx dane.csv dane.xlsx
timeout 60 unoconvert --quiet --port "$P" --convert-to csv --filter-option 59,34,76 dane.xlsx eksport.csv; cat eksport.csv
cat dane.xlsx | timeout 60 unoconvert --quiet --port "$P" --convert-to pdf - - | head -c 5; echo
sh $SKILL_DIR/scripts/serwer-uno.sh stop serwer
# oczekiwane: nr;kwota;miasto
# oczekiwane: FV/1;1000.50;Łódź
# oczekiwane: %PDF-
# oczekiwane: zatrzymany
# limit: 300
```

`59,34,76` to separator `;`, cudzysłów `"` i kodowanie UTF-8. Opcji filtra wejścia nie ma, więc
CSV na wejściu musi mieć przecinki — plik ze średnikami wczyta się do jednej kolumny. Eksport
CSV bierze pierwszy arkusz, wartości po przeliczeniu formuł.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| polecenie wisi, `timeout` daje kod 124 | brak serwera albo zły port | `serwer-uno.sh start`, ten sam port |
| `Fault 1 … does not exist` | serwer nie widzi pliku (zła ścieżka) | sprawdź plik; przy zdalnym serwerze `- -` |
| PDF ma więcej stron niż w Wordzie | krój bez zamiennika metrycznego | dostarcz krój albo zmień go w źródle |
| w PDF widać poprawki i dwie wersje kwot | śledzone zmiany w DOCX | zaakceptuj zmiany przed konwersją |
| `Could not find an export filter from …WebDocument` | HTML otwarty jako dokument WWW | `--input-filter "HTML (StarWriter)"` |
| CSV w jednej kolumnie | średniki na wejściu | przecinki na wejściu, średniki tylko w eksporcie |

## Pliki paczki

- `scripts/serwer-uno.sh` — własny unoserver na wolnych portach (start z czekaniem na gotowość, zatrzymanie po PID); użyj przed pierwszą konwersją i po ostatniej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `unoconvert` · danaco-id-0466 · plik `SKILL.md`
