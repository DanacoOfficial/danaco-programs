---
name: tesseract
description: "tesseract 5.5.0 (LSTM, CPU, modele pol, eng, osd oraz deu, fra, rus, ukr z katalogu tessdata programu) rozpoznaje tekst na obrazach PNG, JPG i TIFF: czysty tekst, TSV z położeniem i pewnością każdego słowa, hOCR, ALTO albo PDF z niewidoczną warstwą tekstu, a także orientację strony. Używaj zawsze, gdy pada: odczytaj tekst ze skanu, zdjęcia albo zrzutu ekranu, OCR faktury po polsku, odczytaj NIP lub kwotę z wycinka, pozycje słów do formularza, sprawdź orientację strony, zmierz jakość OCR (CER). Skan PDF do przeszukiwalnego PDF to ocrmypdf, trudne zdjęcia i układy paddleocr, pismo odręczne kraken lub ocr-vlm, PDF z tekstem cyfrowym pdftotext."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0457
  program: tesseract
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "5.5.0"
---

# tesseract

Jakość OCR zależy od obrazu bardziej niż od opcji: 300 dpi w odcieniach szarości, prosta strona,
jedna kolumna i język `pol`. Strona A4 w 300 dpi to ok. 0,2–0,4 s.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `tesseract` (pakiet systemowy), Leptonica 1.86.0 |
| wersja | tesseract 5.5.0 |
| modele | `pol`, `eng`, `osd` w `/usr/share/tesseract-ocr/5/tessdata` (bez `TESSDATA_PREFIX`) |
| dodatkowe języki | `deu`, `fra`, `rus`, `ukr` w `/danaco-nexus/danaco-programs/documents/tesseract/tessdata` (razem z `pol`, `eng`, `osd`); wskazanie: `TESSDATA_PREFIX` albo `--tessdata-dir` |
| wejście | obrazy; PDF nie — strony najpierw `pdftoppm -r 300 -gray` albo od razu `ocrmypdf` |

Kiedy co innego: PDF ze skanu do przeszukiwalnego PDF (prostowanie, PDF/A) — `ocrmypdf`; zdjęcia,
paragony, trudne układy — `paddleocr`, `rapidocr`; pismo odręczne — `kraken`, `ocr-vlm`; struktura
dokumentu z tabelami — `docling`; PDF z tekstem cyfrowym — `pdftotext` (bez OCR).

## Wywołanie i tryby

`tesseract OBRAZ WYJŚCIE [opcje] [formaty]` — `WYJŚCIE` to nazwa bez rozszerzenia (`wynik` →
`wynik.txt`), `-` wypisuje na stdout. Formaty: `txt` (domyślnie), `tsv`, `hocr`, `alto`, `pdf`,
kilka naraz w jednym przebiegu.

| `--psm` | Kiedy |
|---|---|
| 3 | domyślny: automatyczny układ strony |
| 4 | jedna kolumna tekstu o różnej wielkości |
| 6 | jeden jednolity blok tekstu |
| 7 | jeden wiersz (pole formularza, kwota, NIP) |
| 11 | tekst rozrzucony bez kolejności (paragony, etykiety) |
| 0 | tylko orientacja i pismo (z `-l osd`) |

## Przepisy

### Język pol a eng

```bash przepis
printf '#set page(width: 16cm, height: auto, margin: 8mm)\n#set text(size: 14pt, lang: "pl")\nZażółć gęślą jaźń.\n\nFaktura nr 12/2026 — kwota 1234,56 zł.\n' > t.typ
typst compile --ignore-system-fonts t.typ t.png --ppi 300
tesseract t.png - -l pol 2>/dev/null > pol.txt; cat pol.txt
tesseract t.png - -l eng 2>/dev/null | head -1
printf 'Zażółć gęślą jaźń.\nFaktura nr 12/2026 — kwota 1234,56 zł.\n' > wzorzec.txt
python3 $SKILL_DIR/scripts/cer.py wzorzec.txt pol.txt
# oczekiwane: Zażółć gęślą jaźń.
# oczekiwane: Faktura nr 12/2026 — kwota 1234,56 zł.
# oczekiwane: Zazotc gesla jazn.
# oczekiwane: CER 0.00%
```

Bez `-l pol` Tesseract używa `eng` i gubi wszystkie polskie litery (tu CER 17,5%, WER 40%).
`scripts/cer.py` mierzy CER, WER i zgubione polskie litery względem wzorca przepisanego ręcznie.

### Pozycje i pewność słów (TSV), kilka formatów naraz

```bash przepis
printf '#set page(width: 16cm, height: auto, margin: 8mm)\n#set text(size: 14pt)\nZażółć gęślą jaźń.\n' > t.typ
typst compile --ignore-system-fonts t.typ t.png --ppi 300
tesseract t.png wynik -l pol txt tsv pdf 2>/dev/null; ls wynik.*
awk -F'\t' 'NR > 1 && $12 != "" && $11 >= 0 { printf "%s %d\n", $12, $11 }' wynik.tsv | head -1
pdftotext wynik.pdf - | head -1
# oczekiwane: wynik.pdf
# oczekiwane: wynik.tsv
# oczekiwane: Zażółć 9
# oczekiwane: Zażółć gęślą jaźń.
```

Kolumny TSV: poziom, strona, blok, akapit, wiersz, słowo, `left top width height`, `conf` (0–100,
−1 dla elementów struktury), tekst. Pewność nie wykrywa zgubionych wierszy — na słabym skanie średnia
`conf` 93 przy CER 15% — więc kontroluj też liczbę słów względem oczekiwanej.

### Pole liczbowe w jednym wierszu

```bash przepis
printf '#set page(width: 8cm, height: auto, margin: 3mm)\n#set text(size: 20pt)\n526-104-08-28\n' > n.typ
typst compile --ignore-system-fonts n.typ n.png --ppi 300
# opcja-spoza-pomocy: --psm — tesseract --help-extra
tesseract n.png - --psm 7 -c tessedit_char_whitelist=0123456789- 2>/dev/null
tesseract n.png - --psm 7 -l pol -c tessedit_char_whitelist=0123456789- 2>/dev/null
# oczekiwane: 926-104-08-28
# oczekiwane: 526-104-08-28
```

Nawet dla samych cyfr model `eng` pomylił 5 z 9. Pola liczbowe czytaj z `-l pol`, `--psm 7`
i listą dozwolonych znaków, a wynik sprawdzaj regułą (suma kontrolna NIP, format kwoty).

### Dodatkowe języki: niemiecki, francuski, rosyjski i ukraiński

```bash przepis
printf '#set page(width: 16cm, height: auto, margin: 8mm)\n#set text(size: 14pt)\nПривіт, світе! Привет, мир.\n\nGrüße aus München, voilà: café.\n' > j.typ
typst compile --ignore-system-fonts j.typ j.png --ppi 300
export TESSDATA_PREFIX=/danaco-nexus/danaco-programs/documents/tesseract/tessdata
tesseract --list-langs 2>&1 | tr '\n' ' '; echo
tesseract j.png - -l ukr 2>/dev/null | head -1
for j in rus fra deu; do tesseract j.png - -l $j 2>/dev/null; done | grep -o -E 'Привет, мир\.|voilà: café\.|Grüße aus München'
tesseract j.png wynik -l pol+deu pdf 2>/dev/null; ls wynik.pdf
(cd $TESSDATA_PREFIX && sha256sum -c SHA256SUMS | grep -c OK)
# oczekiwane: deu eng fra osd pol rus ukr
# oczekiwane: Привіт, світе! Привет, мир.
# oczekiwane: Привет, мир.
# oczekiwane: voilà: café.
# oczekiwane: Grüße aus München
# oczekiwane: wynik.pdf
# oczekiwane: 7
```

Katalog `tessdata` zawiera siedem zestawów danych i dowiązania do `configs`, `tessconfigs` i `pdf.ttf`, więc formaty
`pdf`, `tsv`, `hocr` i `alto` działają tak samo jak z katalogiem systemowym. Język `ukr` zna litery `і`, `ї`, `є`
i `ґ`, a `rus` ich nie ma — wybieraj język według tekstu. Tabela plików, łączenie języków i pakiet tesseract.js:
`references/languages.md`.

### Orientacja strony

```bash przepis
printf '#set page(width: auto, height: auto, margin: 8mm)\n#set text(size: 14pt, lang: "pl")\n#rotate(90deg, reflow: true)[#block(width: 14cm)[Umowa współpracy zawarta w dniu dziesiątego października pomiędzy stronami. Strony ustalają zakres prac, terminy oraz wynagrodzenie płatne przelewem w terminie czternastu dni.]]\n' > r.typ
typst compile --ignore-system-fonts r.typ r.png --ppi 300
# opcja-spoza-pomocy: --psm — tesseract --help-extra
tesseract r.png - -l osd --psm 0 2>/dev/null | grep -E 'Orientation in degrees|Rotate'
tesseract r.png - -l pol --psm 0 > osd.txt 2>&1 || grep -o 'OSD requires a model for the legacy engine' osd.txt
# oczekiwane: Orientation in degrees: 90
# oczekiwane: Rotate: 270
# oczekiwane: OSD requires a model for the legacy engine
```

`Rotate` podaje kąt obrotu zgodnie z ruchem wskazówek zegara, który prostuje stronę; po obróceniu
obrazu uruchom zwykły OCR. `--psm 0` działa tylko z `-l osd`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak polskich liter, błędne cyfry | domyślny `-l eng` | `-l pol` (mieszany tekst: `pol+eng`) |
| `wynik.txt.txt` | rozszerzenie w nazwie wyjścia | nazwa bez rozszerzenia albo `-` |
| zgubione wiersze przy wysokiej pewności reszty | przekrzywienie, niska rozdzielczość | 300 dpi, prostowanie (`references/przygotowanie-obrazu.md`) |
| wiersze dwóch kolumn sklejone | analiza układu łączy kolumny | wytnij kolumny przed OCR albo `paddleocr`, `docling` |
| `Invalid resolution 0 dpi` | obraz bez metadanych DPI | `--dpi 300` |
| `OSD requires a model for the legacy engine` | `--psm 0` z `-l pol` | `-l osd` |
| `0.0.` zamiast `o.o.` | podobne kształty | słownik lub reguła po OCR |
| `Error opening data file … rus.traineddata` | brak ścieżki do katalogu z dodatkowymi językami | `TESSDATA_PREFIX=/danaco-nexus/danaco-programs/documents/tesseract/tessdata` |

## Pliki paczki

- `scripts/cer.py` — CER, WER i zgubione polskie litery względem wzorca; użyj przed masowym OCR, żeby wybrać najlepsze przygotowanie obrazu.
- `references/languages.md` — sięgnij przy tekście niemieckim, francuskim, rosyjskim albo ukraińskim, łączeniu języków (`pol+deu`) i pakiecie tesseract.js w Bun: tabela plików danych, wskazanie katalogu, przykład kodu.
- `references/przygotowanie-obrazu.md` — sięgnij przy słabych skanach: zmierzony wpływ rozdzielczości, szumu, przekrzywienia, progowania i kolumn oraz przepis przygotowania obrazu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tesseract` · danaco-id-0457 · plik `SKILL.md`
