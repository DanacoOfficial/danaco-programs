---
name: pdftotext
description: "Wyciąga tekst z PDF z warstwą tekstu (Poppler 26.01): tekst ciągły, układ kolumn i tabel (-layout), kolejność strumienia (-raw), zakres stron, wycinek strony i pozycje słów (-tsv, -bbox-layout), a obok pdfinfo, pdffonts, pdfimages i pdftoppm do diagnozy pliku. Używaj zawsze, gdy trzeba wydobyć tekst faktury, umowy albo raportu PDF do analizy, wyszukiwania lub modelu językowego, sprawdzić, czy PDF to skan, ile ma stron i czy kroje są osadzone. Skan bez warstwy tekstu najpierw przez ocrmypdf albo tesseract, dokument do Markdown ze strukturą przez docling, tabele do danych przez camelot."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie pdftotext (/usr/bin, pakiet poppler-utils); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0432
  program: pdftotext
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "26.01.0"
---

# pdftotext — tekst z PDF we właściwej kolejności

PDF nie przechowuje akapitów, tylko glify na pozycjach. `pdftotext` odtwarza kolejność czytania heurystycznie,
więc wynik zależy od trybu i od tego, czy plik ma warstwę tekstu z poprawną mapą znaków Unicode. Najpierw
diagnoza, potem wybór trybu, na końcu kontrola.

## 1. Kiedy pdftotext, a kiedy inny program

| Zadanie | Program |
|---|---|
| tekst z PDF wygenerowanego programem (umowa, faktura, raport) | `pdftotext` |
| skan bez warstwy tekstu | `ocrmypdf -l pol`, potem `pdftotext`; pojedyncze obrazy `tesseract` |
| dokument do Markdown z nagłówkami i tabelami | `docling`, `markitdown` |
| tabele z PDF do CSV | `camelot`, `docling` |
| tekst z DOCX, XLSX, e-maili i egzotycznych formatów | `tika`, `markitdown` |
| struktura PDF, hasła, łączenie | `qpdf` |
| render strony w Pythonie, 20× szybszy | `pypdfium2` |

## 2. Polecenia pakietu Poppler

Wersja: `pdftotext -v` (26.01.0; `--version` kończy się kodem 1). Bez sieci, około 7 ms na stronę.

| Polecenie | Do czego |
|---|---|
| `pdftotext [opcje] plik.pdf -` | tekst na standardowe wyjście (bez `-` zapisze `plik.txt` obok PDF) |
| `pdfinfo plik.pdf` | strony, rozmiar strony, producent, szyfrowanie |
| `pdffonts plik.pdf` | kroje: `emb` osadzony, `uni` mapa Unicode |
| `pdfimages -list plik.pdf` | obrazy z wymiarami i ppi |
| `pdftoppm -r 300 -png plik.pdf str` | strony jako PNG (do OCR 300 ppi) |
| `pdfseparate`, `pdfunite` | rozdzielenie i połączenie stron |

## 3. Wybór trybu

| Tryb | Kiedy |
|---|---|
| domyślny | tekst ciągły z prostego dokumentu; sprawdź kolejność w dokumentach wielokolumnowych |
| `-layout` | tabele, faktury, wyciągi, formularze: kolumny wyrównane spacjami |
| `-raw` | kolejność, w jakiej generator zapisał tekst; zwykle logiczna dla PDF z edytorów, LaTeX, typst, WeasyPrint |
| `-tsv` | każde słowo z numerem strony, bloku, wiersza i współrzędnymi (pt) |
| `-bbox-layout` | XHTML z blokami, wierszami i słowami ze współrzędnymi |
| `-x -y -W -H` | wycinek strony (pt przy domyślnym `-r 72`), na przykład bez nagłówka i stopki |
| `-f N -l M` | zakres stron |
| `-nopgbrk` | bez znaku `\f` między stronami |
| `-upw`, `-opw` | hasło użytkownika albo właściciela |

Przy kolumnach o wyrównanych akapitach tryb domyślny potrafi przeplatać kolumny zdanie po zdaniu. Zawsze sprawdź
kolejność na znanym fragmencie (numery rozdziałów, akapitów); przy złej kolejności użyj `-raw`, przytnij kolumny
osobno albo sięgnij po `docling`, który rozpoznaje układ.

## 4. Przepisy

### Przepis 1: tabela z zachowaniem kolumn

```bash przepis
cat > f.typ <<'TYP'
#set text(lang: "pl")
= Faktura 12/2026
#table(columns: 3, [Towar], [Ilość], [Cena], [Usługa A], [2], [1500,00 zł], [Usługa B], [1], [800,00 zł])
TYP
typst compile f.typ faktura.pdf
pdftotext -layout faktura.pdf - | grep 'Usługa A'
# oczekiwane: 1500,00 zł
```

### Przepis 2: diagnoza, czy PDF to skan

```bash przepis
printf '#set text(lang: "pl")\n= Umowa\nZażółć gęślą jaźń. Wykonawca przygotuje dokumentację techniczną w terminie trzydziestu dni.\n' > u.typ
typst compile u.typ umowa.pdf
pdftoppm -r 100 -png umowa.pdf obraz
convert obraz-1.png skan.pdf
bash $SKILL_DIR/scripts/diagnoza-pdf.sh umowa.pdf | tail -1
bash $SKILL_DIR/scripts/diagnoza-pdf.sh skan.pdf | tail -1
# oczekiwane: ZALECENIE: TEKST
# oczekiwane: ZALECENIE: SKAN
```

Skrypt sprawdza strony bez tekstu, kroje bez mapy Unicode i znaki zastępcze. Pusty wynik `pdftotext` na skanie
nie jest błędem programu (kod 0), dlatego diagnoza poprzedza wyciąganie tekstu.

### Przepis 3: zakres stron i pozycje słów

```bash przepis
printf '= Strona pierwsza\n#pagebreak()\n= Strona druga\nKwota: 2300,00 zł\n' > s.typ
typst compile s.typ dwie.pdf
pdftotext -f 2 -l 2 dwie.pdf -
pdftotext -tsv -f 2 -l 2 dwie.pdf - | awk -F'\t' '$12=="Kwota:" {print "strona=" $2, "lewo=" int($7)}'
# oczekiwane: Strona druga
# oczekiwane: strona=2 lewo=70
```

Kolumny `-tsv`: `level page_num par_num block_num line_num word_num left top width height conf text`.

### Przepis 4: wycięcie nagłówka i stopki

```bash przepis
cat > n.typ <<'TYP'
#set page(header: [Nagłówek firmowy], footer: [Strona 1])
Treść właściwa dokumentu.
TYP
typst compile n.typ n.pdf
pdftotext -x 0 -y 60 -W 596 -H 720 n.pdf - | tr -s '\n'
# oczekiwane: Treść właściwa dokumentu.
```

Granice wycinka znajdziesz w `-tsv` (kolumny `left`, `top`). Jednostki to punkty przy domyślnym `-r 72`.

### Przepis 5: kroje i polskie znaki

```bash przepis
printf '#set text(lang: "pl")\nŻółć gęślą jaźń.\n' > z.typ
typst compile z.typ z.pdf
pdffonts z.pdf | awk 'NR>2 {print "emb=" $(NF-4), "uni=" $(NF-2)}' | sort -u
pdftotext z.pdf - | grep -c '[ąęłńóśźżć]'
# oczekiwane: emb=yes uni=yes
# oczekiwane: 1
```

`uni=no` albo znaki `�` w wyniku oznaczają złą mapę znaków: tekst będzie śmieciem w każdym trybie, pomoże tylko
OCR (`ocrmypdf --force-ocr`).

## 5. Kontrola wyciągniętego tekstu

1. Liczba znaków na stronę zgodna z oczekiwaniem (strona tekstu A4: 1500–3500); strony poniżej 50 znaków to skany.
2. Kolejność: znane punkty kontrolne (numery rozdziałów, akapitów) w dobrej kolejności.
3. Polskie znaki obecne; `�` albo dziwne litery zamiast ogonków to zła mapa znaków.
4. Przeniesienia wyrazów (`Przedsię‐` + nowy wiersz, znak U+2010) scalone, nagłówki i stopki usunięte.
5. Liczby z tabel porównane z PDF w 3–5 miejscach.

## 6. Błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pusty wynik, kod 0 | skan bez warstwy tekstu | OCR (`ocrmypdf -l pol`) |
| zdania z obu kolumn na przemian | tryb domyślny przy kolumnach | `-raw` albo wycinki kolumn |
| komórki tabeli jedna pod drugą | tryb domyślny | `-layout` |
| `Incorrect password` | PDF zaszyfrowany | `-upw HASŁO` |
| śmieci zamiast polskich liter | krój bez mapy Unicode | `pdffonts` (kolumna `uni`), OCR |
| `\f` w tekście | separator stron | `-nopgbrk` |
| plik `.txt` pojawił się obok PDF | brak `-` jako wyjścia | podaj `-` albo nazwę wyjścia |
| `pdftoppm` zapełnia dysk | 300 ppi × setki stron | `-f`/`-l`, pliki w `$TMPDIR` |

## 7. Pliki paczki

- `scripts/diagnoza-pdf.sh` — uruchom przed wyciąganiem tekstu z nieznanego PDF (także z hasłem jako drugim
  argumentem): wypisze strony, kroje, znaki na stronę, obrazy i zalecenie TEKST, SKAN, ZLE ZNAKI albo MIESZANY.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pdftotext` · danaco-id-0432 · plik `SKILL.md`
