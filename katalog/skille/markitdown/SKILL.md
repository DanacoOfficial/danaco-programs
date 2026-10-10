---
name: markitdown
description: "Zamienia dokumenty na Markdown dla modelu językowego (MarkItDown 0.1.8, offline): DOCX z nagłówkami i tabelami, XLSX arkusz po arkuszu, PPTX z notatkami prelegenta, HTML, CSV, wiadomości Outlook .msg i PDF z warstwą tekstu, także ze standardowego wejścia. Używaj zawsze, gdy treść załącznika, umowy, arkusza albo prezentacji ma trafić do analizy przez model, trzeba szybko przeczytać dokument biurowy jako tekst albo zrobić Markdown z wielu plików naraz, także gdy użytkownik nie wymienia markitdown. Tabele z PDF i wierny układ strony to docling albo camelot."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0417
  program: markitdown
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "0.1.8"
---

# markitdown

Szybki Markdown z dokumentów biurowych bez modeli układu. Dobry do wsadu tekstu dla modelu
językowego; nie do liczb, które pójdą do obliczeń — tabele z PDF tracą strukturę, a formuły XLSX
bez zapisanych wyników dają `NaN`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `markitdown` → nakładka w `/danaco-nexus/danaco-programs/bin` → środowisko `python-dokumenty-2` |
| wersja | `markitdown 0.1.8`, bez wtyczek (`--list-plugins`) |
| tryb | wyłącznie offline; `-d`/`--use-cu` (usługi Azure) nie mają skonfigurowanych punktów końcowych |
| czas | DOCX około 2 s (głównie start interpretera) |

## Przepisy

### DOCX: nagłówki zostają, nagłówek tabeli trafia do danych

```bash przepis
python-dokumenty-2 -c "
from docx import Document
d = Document(); d.add_heading('Raport kwartalny', 1); d.add_paragraph('Zażółć gęślą jaźń.')
t = d.add_table(rows=2, cols=2)
for i, w in enumerate([['Miesiąc', 'Kwota'], ['Styczeń', '100']]):
    for j, x in enumerate(w): t.cell(i, j).text = x
d.save('r.docx')"
markitdown r.docx -o r.md
cat r.md
# oczekiwane: # Raport kwartalny
# oczekiwane: |  |  |
# oczekiwane: | Miesiąc | Kwota |
```

Tabela z Worda bez oznaczonego wiersza nagłówka dostaje pusty nagłówek Markdown, a właściwe nazwy
kolumn lądują w pierwszym wierszu danych — popraw to przed dalszą obróbką.

### XLSX: formuły bez zapisanych wyników to NaN

```bash przepis
python-dokumenty-2 -c "
import openpyxl
wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Dane'
ws.append(['Produkt', 'Ilość', 'Wartość']); ws.append(['Śruba', 10, '=B2*2']); wb.save('a.xlsx')"
markitdown a.xlsx
# oczekiwane: ## Dane
# oczekiwane: | Śruba | 10 | NaN |
```

Plik zapisany programem (openpyxl, generator raportów) nie ma wyników formuł. Przelicz go
w LibreOffice (`libreoffice --headless --convert-to xlsx`) albo licz w Pythonie.

### PDF: tekst tak, tabela nie

```bash przepis
printf '#table(columns: 2, stroke: 0.5pt, [Miesiąc], [Kwota], [Styczeń], [100])\nTekst pod tabelą.\n' > t.typ
typst compile --ignore-system-fonts t.typ t.pdf
markitdown t.pdf
cat t.pdf | markitdown -x pdf | grep -c Styczeń
# oczekiwane: Miesiąc Kwota
# oczekiwane: Tekst pod tabelą.
# oczekiwane: 1
```

Z PDF wychodzi zwykły tekst — komórki sklejone spacjami, bez tabeli Markdown. Ze standardowego
wejścia podaj typ `-x pdf` (albo `-m application/pdf`). Skan bez warstwy tekstu daje pusty wynik —
najpierw `ocrmypdf`.

### PPTX z notatkami i HTML

```bash przepis
python-dokumenty-2 -c "
from pptx import Presentation
p = Presentation(); s = p.slides.add_slide(p.slide_layouts[1])
s.shapes.title.text = 'Plan sprzedaży'; s.placeholders[1].text = 'Wzrost o 12 procent'
s.notes_slide.notes_text_frame.text = 'Notatka prelegenta'; p.save('p.pptx')"
markitdown p.pptx
printf '<h1>Tytuł</h1><p>Akapit <b>ważny</b></p>' > s.html && markitdown s.html
# oczekiwane: <!-- Slide number: 1 -->
# oczekiwane: ### Notes:
# oczekiwane: Akapit **ważny**
```

## Wiele plików

```bash
for f in zalaczniki/*.{docx,xlsx,pptx,pdf,msg}; do
  [ -e "$f" ] && markitdown "$f" -o "md/$(basename "${f%.*}").md"
done
```

Wiadomości `.msg` dają sekcje `From`, `To`, `Subject`, `Content`; pola z dopełnieniem NUL zostawiają
długie ciągi spacji — przytnij je przed wysłaniem do modelu. Obrazy osadzone (`data:`) są domyślnie
skracane; `--keep-data-uris` zostawia pełny base64 i Markdown puchnie.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| tabela z PDF jako tekst | brak rozpoznawania układu | `docling`, `camelot` |
| `NaN` w kolumnie XLSX | formuła bez zapisanego wyniku | przelicz w LibreOffice |
| pusty nagłówek tabeli DOCX | brak wiersza nagłówka w Wordzie | popraw Markdown albo `pandoc -t gfm` |
| pusty wynik z PDF | skan | `ocrmypdf -l pol` |
| `UnsupportedFormatException` ze stdin | nieznany typ | `-x rozszerzenie` |
| ciągi spacji z `.msg` | pola z dopełnieniem | przytnij albo użyj `extract_msg` |

Kiedy co innego: dokument PDF ze strukturą, tabelami i kolejnością czytania — `docling`; tabele
z PDF do danych — `camelot`; tekst PDF z zachowaniem kolumn — `pdftotext -layout`; DOCX ze
śledzonymi zmianami i przypisami do GFM — `pandoc`; poczta `.msg` z załącznikami — `extract_msg`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `markitdown` · danaco-id-0417 · plik `SKILL.md`
