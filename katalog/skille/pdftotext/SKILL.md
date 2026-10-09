---
name: pdftotext
description: "Wyciąganie tekstu, metadanych, czcionek, obrazów i pojedynczych stron z plików PDF (pakiet Poppler: pdftotext, pdfinfo, pdftoppm, pdfimages, pdffonts, pdfseparate, pdfunite). Sięgaj po ten skill, gdy trzeba szybko wydobyć czysty tekst z PDF do analizy/wyszukiwania, zachować układ kolumn (`-layout`), pobrać współrzędne słów (`-tsv`/`-bbox`), sprawdzić liczbę stron/ metadane/szyfrowanie, wyrenderować strony jako PNG, wyciągnąć osadzone obrazy, sprawdzić osadzenie czcionek albo rozdzielić/połączyć strony. Wyzwalacze: „tekst z PDF\", „ile stron ma PDF\", „PDF do PNG\", „czy czcionki osadzone\", „PDF zaszyfrowany hasłem\". Nie do skanów bez warstwy tekstu (najpierw OCR — `tesseract`) ani do edycji struktury/szyfrowania (`qpdf`)."
---

# pdftotext i Poppler — tekst z PDF we właściwej kolejności, z diagnozą pliku

Poppler 26.01.0 (pakiet systemowy, `/usr/bin`): `pdftotext`, `pdfinfo`, `pdffonts`, `pdfimages`,
`pdftoppm`, `pdfseparate`, `pdfunite`. Wersja: `pdftotext -v` (`--version` zwraca kod 1). Bez sieci,
bez stanu; `pdftotext` ok. 7 ms/stronę. Sprawdzone 02.10.2026 na danaco-nexus na PDF z dwiema
kolumnami, tabelą, nagłówkiem i stopką strony oraz na skanach (pliki próbne w `$TMPDIR`).

PDF nie przechowuje „tekstu” — tylko glify na pozycjach. Kolejność czytania, akapity, tabele i
przeniesienia `pdftotext` odtwarza heurystycznie; jakość wyniku zależy od wybranego trybu i od
tego, czy plik w ogóle ma warstwę tekstową z poprawną mapą znaków.

## 1. Najpierw diagnoza: czy z tego pliku da się wyciągnąć tekst

```bash
/danaco-nexus/danaco-programs/katalog/skille/pdftotext/references/diagnoza_pdf.sh plik.pdf [hasło]
```
Wypisuje strony, producenta, szyfrowanie, rozmiar strony; kroje (nieosadzone, bez mapy Unicode);
znaki na stronę, strony bez tekstu, odsetek zwykłych znaków i znaków zastępczych/prywatnych;
obrazy z ppi — i zalecenie. Sprawdzone:

| Plik | Wynik | Zalecenie |
|---|---|---|
| raport z WeasyPrint | 1444 znaki/stronę, 98% zwykłych | TEKST |
| obraz z ImageMagick zapisany jako PDF | 0 znaków, brak krojów, obraz 72 ppi | SKAN → OCR |
| PDF z warstwą OCR Tesseracta | 67 znaków/stronę, 100% | TEKST (warstwa OCR) |

Rozstrzygnięcia:
- **SKAN** (strony bez tekstu) → `ocrmypdf -l pol --deskew` (skill `ocrmypdf`) albo `pdftoppm -r 300` +
  `tesseract -l pol`; 72 ppi to za mało na OCR — poproś o lepszy skan (300 ppi).
- **ZŁE ZNAKI** (kroje bez mapy Unicode, znaki `�` lub z obszaru prywatnego — typowe dla starych
  PDF-ów z polskimi znakami i „zabezpieczonych” generatorów) → tekst będzie śmieciem w każdym
  trybie; OCR strony mimo obecnej warstwy tekstu (`ocrmypdf --force-ocr`).
- **MIESZANY** → `ocrmypdf --skip-text` doda tekst tylko stronom-skanom.
- Szyfrowany: `pdfinfo` → `Encrypted: yes`; hasło użytkownika `-upw`, właściciela `-opw`.

## 2. Wybór trybu — zmierzone

Raport A4: dwie kolumny wyjustowane z dzieleniem wyrazów, akapity 1–4 w lewej i 5–8 w prawej
kolumnie, tabela 4 × 4, nagłówek i stopka strony:

| Tryb | Kolejność akapitów | Tabela | Nagłówek/stopka |
|---|---|---|---|
| domyślny | **1 5 2 6 3 7 4 8 — przeplata kolumny** | każda komórka w osobnym wierszu | nagłówek na początku |
| `-layout` | 1 5 2 6… (kolumny obok siebie w jednym wierszu) | **wiersze tabeli zachowane, kolumny wyrównane** | na miejscu |
| `-raw` (kolejność strumienia PDF) | **1 2 3 4 5 6 7 8** | wiersze zachowane, kolumny rozdzielone spacjami | na końcu strony |

Wnioski:
- Domyślny tryb przy kolumnach o wyrównanych akapitach **przeplata kolumny** — tekst wygląda
  poprawnie zdanie po zdaniu, ale kolejność jest zła. Zawsze sprawdź kolejność na znanym fragmencie
  (numery akapitów, nagłówki rozdziałów).
- `-raw` oddaje kolejność, w jakiej generator zapisał tekst — dla PDF-ów z edytorów, LaTeX-a,
  WeasyPrint zwykle logiczną; dla PDF-ów składanych ręcznie (DTP, skany z OCR) bywa dowolna.
- `-layout` — do tabel, formularzy, faktur, wyciągów (kolumny liczb), gdzie liczy się położenie.
- Tekst ciągły do wyszukiwania/LLM z dokumentu wielokolumnowego: `-raw`; jeśli kolejność zła —
  przytnij kolumny osobno (`-x -y -W -H`) albo użyj `docling` (skill `python-dokumenty`), który
  rozpoznaje układ.

**Przycięcie nagłówka i stopki** (pt przy domyślnym `-r 72`; A4 = 595 × 842):
```bash
pdftotext -raw -x 0 -y 60 -W 596 -H 720 raport.pdf -    # sprawdzone: „Raport roczny…” i „Strona 1” znikają
```
Granice znajdziesz w `-tsv` (kolumny `left top width height` w pt) albo `-bbox-layout`.

**Przeniesienia wyrazów** zostają jako `Przedsię‐` + nowy wiersz (znak U+2010):
```python
import re
t = re.sub(r"(\w)[‐­-]\n(\w)", r"\1\2", t)          # scal przeniesienia (uwaga: także „biało-\nczerwony”)
t = re.sub(r"(?<!\n)\n(?!\n)", " ", t)               # wiersze → akapity (bez -layout)
```

## 3. Przepisy

```bash
pdfinfo plik.pdf                                   # strony, rozmiar, producent, szyfrowanie
pdftotext -raw -nopgbrk plik.pdf wynik.txt         # tekst ciągły, bez znaków \f między stronami
pdftotext -layout -f 3 -l 5 plik.pdf -             # strony 3–5 z układem
pdftotext -tsv plik.pdf slowa.tsv                  # każde słowo z page/block/line/left/top/width/height
pdftotext -bbox-layout plik.pdf uklad.html         # bloki, wiersze, słowa ze współrzędnymi (XHTML)
pdffonts plik.pdf                                  # emb (osadzony), sub (podzbiór), uni (mapa Unicode)
pdfimages -list plik.pdf                           # obrazy: wymiary, kolor, x-ppi/y-ppi
pdfimages -all -f 2 -l 2 plik.pdf obraz            # obrazy w oryginalnym formacie (bez ponownego kodowania)
pdftoppm -r 150 -png -f 1 -l 1 plik.pdf podglad    # podgląd; 300 ppi do OCR
pdfseparate -f 2 -l 4 plik.pdf strona-%d.pdf; pdfunite a.pdf b.pdf razem.pdf
```

Wsadowo z kontrolą, które pliki są skanami:
```bash
for f in *.pdf; do
  n=$(pdftotext -raw "$f" - 2>/dev/null | tr -d '[:space:]' | wc -m)
  [ "$n" -lt 100 ] && echo "SKAN: $f" || pdftotext -raw -nopgbrk "$f" "${f%.pdf}.txt"
done
```

Tabela z `-tsv` do CSV: grupuj słowa po `page, block, line`, kolumny wyznacz z `left` (progi z
nagłówka tabeli). Przy tabelach z liniami — `camelot` (skill `python-biuro`) albo `docling`.

## 4. Kontrola jakości wyciągniętego tekstu

1. Liczba znaków na stronę ≈ oczekiwana (strona tekstu A4: 1500–3500); strony z < 50 — skany.
2. Kolejność: znane punkty kontrolne (numery rozdziałów, akapitów) w dobrej kolejności.
3. Polskie znaki: `grep -c '[ąęłńóśźżć]'` > 0 w polskim dokumencie; `�` lub dziwne litery
   w miejscu ogonków = zła mapa znaków → OCR.
4. Przeniesienia scalone (`grep -c '‐$'` = 0), brak powtarzanych nagłówków/stopek co stronę.
5. Liczby z tabel zgodne z PDF (sprawdź 3–5 wartości ręcznie albo sumy kontrolne).

## 5. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pusty wynik | skan bez warstwy tekstowej | OCR (sekcja 1) |
| zdania z obu kolumn na przemian | domyślny tryb przy kolumnach | `-raw` albo przycięcie kolumn |
| komórki tabeli jedna pod drugą | domyślny tryb | `-layout` |
| `Incorrect password` | PDF zaszyfrowany | `-upw` / `-opw` |
| śmieci zamiast polskich liter | krój bez mapy Unicode | `pdffonts` (kolumna `uni`), OCR |
| znaki `\f` w tekście | separator stron | `-nopgbrk` |
| nagłówek i stopka w środku tekstu | elementy strony | przycięcie `-y`/`-H` |
| `-x -y -W -H` daje pusto | współrzędne przy innym `-r` | jednostki = piksele przy `-r` (domyślnie 72 = pt) |
| `--version` kończy się kodem 1 | Poppler używa `-v` | `pdftotext -v` |
| `pdftoppm` zapełnia dysk | 300 ppi × setki stron | `-f/-l`, pliki w `$TMPDIR`, sprzątanie |

## 6. Łączenie z innymi programami

`ocrmypdf`, `tesseract`, `paddleocr` (OCR), `python-dokumenty` (docling — struktura dokumentu),
`dokumenty-narzedzia` (pypdfium2 — 20× szybszy render, ten sam problem kolejności), `qpdf`/`pdfcpu`
(struktura, szyfrowanie), `verapdf` (PDF/A), `languagetool` (korekta wyciągniętego tekstu).

Licencja: Poppler — GPL-2.0/GPL-3.0; wyniki (tekst, obrazy) nie podlegają licencji narzędzia.
