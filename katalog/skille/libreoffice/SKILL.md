---
name: libreoffice
description: "Konwertuje dokumenty biurowe bez okna pełnym silnikiem LibreOffice 26.2 (--headless --convert-to): DOCX, DOC, ODT, RTF, HTML do PDF i PDF/A-2b z tagami, XLSX i ODS do CSV albo PDF, CSV z polskim separatorem do XLSX, PPTX i ODP do PDF, także wsadowo; wierny układ Worda, Calca i Impressa. Używaj zawsze, gdy pada: zamień DOCX na PDF, umowa lub oferta do PDF, arkusz do CSV, CSV ze średnikiem do Excela, prezentacja do PDF, PDF/A z dokumentu Word, konwersja wielu plików Office naraz. Konwersje w pętli przez usługę robi unoconvert, Markdown do DOCX pandoc, tekst z DOCX pandoc albo pdftotext."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (pakiet systemowy, tryb --headless, bez sieci); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0413
  program: libreoffice
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "26.2.6.3"
---

# libreoffice

`libreoffice --headless` to pełny silnik LibreOffice (Writer, Calc, Impress, Draw) bez interfejsu,
sterowany opcją `--convert-to`. PDF z DOCX, XLSX albo PPTX wygląda jak dokument otwarty w edytorze
(kroje, tabele, style) — tego nie da pandoc. Cena: każdy start to cały pakiet biurowy, a niektóre
filtry potrafią się zawiesić i zapełniać dysk.

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/libreoffice` → `/usr/bin/libreoffice` (pakiet systemowy) |
| alias | `soffice` — to samo polecenie |
| wersja | LibreOffice 26.2.6.3 |
| czas | DOCX → PDF: 0,4–1,4 s; wiele plików w jednym wywołaniu — start silnika raz |
| stderr | długi ślad `liblangtag … language-subtag-registry.xml` przy każdym wywołaniu — nieszkodliwy |

## Kiedy co innego

| Zadanie | Program |
|---|---|
| dziesiątki konwersji w pętli | `unoconvert` przez usługę `unoserver` (bez startu silnika na plik) |
| Markdown, HTML, LaTeX ↔ DOCX i inne | `pandoc` |
| tekst z DOCX | `pandoc plik.docx -t plain` (nie `--convert-to txt`, zawiesza się) |
| tekst z PDF | `pdftotext -layout` |
| treść i struktura dokumentu do Markdown | `docling`, `tika` |
| skład od zera | `typst`, `weasyprint` |
| dokument z szablonu DOCX z polami danych | `carbone-render` |
| łączenie kilku DOCX | `docxcompose` |

## Zasady każdego wywołania

- `--headless --norestore` zawsze; wynik do `--outdir` w katalogu projektu.
- **Własny profil** `-env:UserInstallation=file://<katalog zadania>/profil`. Kilka wywołań na
  wspólnym profilu gubi pliki (w próbie 1 z 3 równoległych konwersji skończyła się kodem 1 bez
  wyniku).
- **`timeout -k 3 N`**, nie samo `timeout N`: po SIGTERM `soffice.bin` zostaje zombie, a `oosplash`
  wisi, więc `timeout` czeka bez końca; `-k 3` dobija proces po 3 s.
- **Sukces = kod 0 i plik wynikowy.** Brak pliku wejściowego daje „Error: source file could not be
  loaded” i kod 1; ostrzeżenia na stderr niczego nie znaczą.
- Wiele plików w jednym poleceniu (`--convert-to pdf --outdir pdf *.docx`) — taniej niż pętla.
  Pliki o tej samej nazwie bazowej (`a.html`, `a.docx`) w jednym `--outdir` nadpisują się
  („Overwriting”).

`scripts/konwertuj.sh` łączy te zasady: profil tymczasowy, `timeout -k 3`, sprzątanie `lu*.tmp`
i `.~lock.*`, kontrolę każdego wyniku.

## Przepisy

### DOCX i PPTX → PDF wsadowo z kontrolą wyników

```bash przepis
printf '# Umowa\n\nZażółć gęślą jaźń – test.\n' > umowa.md
pandoc umowa.md -o umowa.docx
printf '## Slajd pierwszy\n\nTreść\n\n## Slajd drugi\n\nWięcej\n' > prez.md
pandoc prez.md -o prez.pptx
bash "$SKILL_DIR/scripts/konwertuj.sh" pdf pdf umowa.docx prez.pptx brak.docx || echo "kod=$?"
pdftotext pdf/umowa.pdf - | grep Zażółć
pdfinfo pdf/prez.pdf | grep -E 'Pages|Page size'
# oczekiwane: ok: pdf/umowa.pdf
# oczekiwane: brak wyniku: brak.pdf
# oczekiwane: kod=1
# oczekiwane: Zażółć gęślą jaźń – test.
# oczekiwane: Pages:           2
# oczekiwane: 720 x 405
# limit: 300
```

### CSV ze średnikiem: domyślny import psuje kolumny

```bash przepis
printf 'Produkt;Ilość;Cena\nKubek;2;39,99\n' > dane.csv
bash "$SKILL_DIR/scripts/konwertuj.sh" xlsx zle dane.csv > /dev/null
unzip -p zle/dane.xlsx xl/sharedStrings.xml | grep -o 'Kubek;2;39<'
LO_INFILTER="CSV:59,34,76,1,,1045" bash "$SKILL_DIR/scripts/konwertuj.sh" xlsx dobre dane.csv
bash "$SKILL_DIR/scripts/konwertuj.sh" 'csv:Text - txt - csv (StarCalc):59,34,76,1,,1045' wyj dobre/dane.xlsx > /dev/null
cat wyj/dane.csv
# oczekiwane: Kubek;2;39<
# oczekiwane: ok: dobre/dane.xlsx
# oczekiwane: Kubek;2;39,99
# limit: 300
```

Bez filtra importu Calc tnie wiersz na przecinku: w jednej komórce ląduje „Kubek;2;39”, w drugiej
„99”. Parametry filtra: `59` — separator `;`, `34` — cudzysłów `"`, `76` — UTF-8, `1` — od
pierwszego wiersza, puste — format kolumn domyślny, `1045` — język polski (przecinek dziesiętny).
Format komórki nie przechodzi przez CSV: „4,50” wraca jako „4,5”.

### PDF/A-2b z tagami przez opcje eksportu

```bash przepis
printf '# Pismo\n\nTreść pisma do archiwum.\n' > pismo.md
pandoc pismo.md -o pismo.docx
bash "$SKILL_DIR/scripts/konwertuj.sh" 'pdf:writer_pdf_Export:{"SelectPdfVersion":{"type":"long","value":"2"},"UseTaggedPDF":{"type":"boolean","value":"true"}}' pdfa pismo.docx
pdfinfo pdfa/pismo.pdf | grep Tagged
grep -a -o 'pdfaid:part>2' pdfa/pismo.pdf
# oczekiwane: ok: pdfa/pismo.pdf
# oczekiwane: Tagged:          yes
# oczekiwane: pdfaid:part>2
# limit: 300
```

Opcje JSON odpowiadają oknu „Eksportuj jako PDF”: `SelectPdfVersion` (1 — PDF/A-1b, 2 — PDF/A-2b,
3 — PDF/A-3b), `UseTaggedPDF`, `PageRange` (`{"type":"string","value":"1-2"}`), `Quality`,
`ReduceImageResolution`. Zgodność potwierdzaj walidatorem `verapdf`, nie tylko metadanymi.

### Prezentacja: `--convert-to png` daje tylko pierwszy slajd

```bash przepis
printf '## Jeden\n\nA\n\n## Dwa\n\nB\n' > p.md
pandoc p.md -o p.pptx
bash "$SKILL_DIR/scripts/konwertuj.sh" png png p.pptx
ls png | wc -l
bash "$SKILL_DIR/scripts/konwertuj.sh" pdf pdf p.pptx > /dev/null
pdftoppm -png -r 40 pdf/p.pdf slajd
ls slajd-*.png | wc -l
# oczekiwane: ok: png/p.png
# oczekiwane: 1
# oczekiwane: 2
# limit: 300
```

Wszystkie slajdy jako obrazy: przez PDF i `pdftoppm` — miniatury, podglądy do akceptacji klienta,
klatki do wideo.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| proces wisi przy 98% CPU, `lu*.tmp` rośnie do gigabajtów | `--convert-to txt:Text` (także `Text (encoded)`) dla DOCX | nie używaj; tekst przez `pandoc -t plain` albo PDF i `pdftotext` |
| `timeout` nie kończy procesu | zombie `soffice.bin`, wiszący `oosplash` | `timeout -k 3 N`, potem usuń `lu*.tmp` i `.~lock.*` |
| plik zniknął przy pracy równoległej | wspólny profil użytkownika | osobny `-env:UserInstallation` na zadanie |
| CSV w jednej kolumnie albo liczby pocięte | domyślny separator `,` | `--infilter="CSV:59,34,76,1,,1045"` |
| „Overwriting: …” | ta sama nazwa bazowa w jednym `--outdir` | osobne katalogi wyników |
| kod 1, „source file could not be loaded” | brak pliku albo zła ścieżka | sprawdzaj kod i istnienie wyniku |
| inny krój w PDF niż w Wordzie | krój źródła nieobecny na serwerze | osadź kroje w DOCX albo zmień krój; sprawdź `pdffonts` |
| długi ślad `liblangtag` na stderr | brak rejestru znaczników językowych | nieszkodliwy; przekieruj stderr |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/konwertuj.sh` | każda konwersja: profil tymczasowy, limit czasu z SIGKILL, sprzątanie, kontrola wyników; `LO_INFILTER` dla CSV |

Weryfikacja wyniku: `pdfinfo` (strony, rozmiar), `pdftotext -layout` (polskie znaki), `pdffonts`
(kroje), podgląd `pdftoppm -png -r 60 -f 1 -l 1`. Dalsza obróbka PDF: `qpdf`, `gs` (CMYK do druku),
`verapdf` (PDF/A).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `libreoffice` · danaco-id-0413 · plik `SKILL.md`
