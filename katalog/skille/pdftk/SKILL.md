---
name: pdftk
description: "pdftk-java 3.3.3: operacje na gotowych PDF — składanie stron z wielu plików (uchwyty A= B=), rozbijanie na strony, obrót, przeplatanie skanów dwustronnych, papier firmowy i nakładki (background, stamp), metadane i zakładki z polskimi znakami (update_info_utf8), formularze AcroForm (lista pól, szkielet FDF, fill_form, flatten), załączniki i hasła. Paczka daje skrypt wypełniania formularza z JSON z zachowaniem polskich liter. Używaj zawsze, gdy trzeba nałożyć papier firmowy na pismo, ustawić tytuł i zakładki PDF, wypełnić i spłaszczyć formularz PDF, złożyć PDF ze stron kilku plików albo rozbić go na strony. Naprawa, AES-256 i linearyzacja to qpdf, numeracja i znaki wodne pdfcpu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0431
  program: pdftk
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "3.3.3"
---

# pdftk

pdftk składa operację z jednego wywołania: wejścia (z uchwytami i hasłami), jedna operacja,
`output` i opcje wyjścia. Każde wywołanie przepisuje plik — rób wszystkie operacje przed podpisem
cyfrowym. Nakładka `bin/pdftk` przy `fill_form` dopisuje `replacement_font` z osadzonym krojem DejaVu Sans,
dzięki czemu pola mają polskie litery; opcję wyłączysz zmienną `PDFTK_BEZ_CZCIONKI=1` albo własnym `replacement_font`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `pdftk` → `bin/pdftk` (pdftk-java 3.3.3 na JDK 21 z `kod/java`, start ok. 0,2 s) |
| wersja | `pdftk --version` → `pdftk port to java 3.3.3` |
| pomocnicze | `pdfinfo`, `pdftotext` (kontrola), `typst` (wzorce w `assets/`), `python-dokumenty-2` (pypdf) |
| szyfrowanie | najwyżej AES-128 (`R = 4`); AES-256 — `qpdf`, `pdfcpu` |

Kiedy co innego: łączenie z zachowaniem struktury, naprawa, AES-256, linearyzacja — `qpdf`;
numeracja stron, znaki wodne tekstowe, spady — `pdfcpu`; wiele PDF w pętli z logiką — `python-dokumenty-2`;
podpis PAdES — `pyhanko`.

## Składnia

```
pdftk WEJŚCIA [input_pw HASŁA] OPERACJA [ARGUMENTY] output WYJŚCIE [OPCJE]
pdftk A=oferta.pdf B=cennik.pdf cat A1-2 B1 A3-end output pakiet.pdf
```

Zakresy: `1-5`, `3-end`, `r1` (ostatnia), `even`, `odd`; obrót przy zakresie: `east` (90° w prawo),
`south`, `west`. Operacje są jednym słowem (`dump_data_fields_utf8`); `output -` pisze na stdout.
Pełna lista: `references/operacje-i-opcje.md`.

## Przepisy

### Papier firmowy pod treścią pisma

```bash przepis
cp "$SKILL_DIR/assets/papier.typ" "$SKILL_DIR/assets/pismo.typ" .
typst compile --ignore-system-fonts papier.typ papier.pdf
typst compile --ignore-system-fonts pismo.typ pismo.pdf
pdftk pismo.pdf background papier.pdf output firmowe.pdf
pdftotext -f 2 -l 2 firmowe.pdf - | grep -E 'Źródlana|NIP|druga'
# oczekiwane: Danaco · ul. Źródlana 7, Warszawa
# oczekiwane: Strona druga oferty.
# oczekiwane: NIP 000-000-00-00
```

`background` kładzie pierwszą stronę papieru pod każdą stroną pisma, `multibackground` — stronę N
pod stroną N, `stamp` i `multistamp` — na wierzchu. Pismo musi mieć przezroczyste tło i marginesy
na nagłówek i stopkę; skan zasłoni papier, więc dla skanów użyj `stamp`.

### Tytuł dokumentu i zakładki z polskimi znakami

```bash przepis
printf '= Oferta\n#pagebreak()\nStrona druga.\n' > o.typ
typst compile --ignore-system-fonts o.typ oferta.pdf
printf 'InfoBegin\nInfoKey: Title\nInfoValue: Oferta – przegląd klimatyzacji\nBookmarkBegin\nBookmarkTitle: Wstęp i zażółć\nBookmarkLevel: 1\nBookmarkPageNumber: 1\n' > info.txt
pdftk oferta.pdf update_info_utf8 info.txt output opisana.pdf
pdfinfo opisana.pdf | grep Title
pdftk opisana.pdf dump_data_utf8 | grep -E 'BookmarkTitle|NumberOfPages'
# oczekiwane: Title:           Oferta – przegląd klimatyzacji
# oczekiwane: BookmarkTitle: Wstęp i zażółć
# oczekiwane: NumberOfPages: 2
```

Wariant bez `_utf8` psuje polskie znaki. Tytuł pokazuje przeglądarka zamiast nazwy pliku i wymaga go
PDF/UA — ustawiaj go w każdym PDF dla klienta. Po `cat` numery stron w zakładkach są nieaktualne —
popraw je drugim `update_info_utf8`.

### Składanie, obrót i rozbijanie

```bash przepis
printf '= A1\n#pagebreak()\n= A2\n' > a.typ && typst compile --ignore-system-fonts a.typ a.pdf
printf '= B1\n' > b.typ && typst compile --ignore-system-fonts b.typ b.pdf
pdftk A=a.pdf B=b.pdf cat B1 A2 A1east output zlozone.pdf
pdftotext zlozone.pdf - | tr -d '\f' | grep -E '^[AB][12]$' | tr '\n' ' '; echo
pdfinfo -f 3 -l 3 zlozone.pdf | grep -o 'rot:.*'
pdftk zlozone.pdf burst output strona_%02d.pdf && ls strona_*.pdf doc_data.txt | tr '\n' ' '
# oczekiwane: B1 A2 A1
# oczekiwane: rot:   90
# oczekiwane: strona_03.pdf
# oczekiwane: doc_data.txt
```

`burst` zostawia `doc_data.txt` z metadanymi — usuń go, jeśli nie jest potrzebny. Skan dwustronny
z dwóch przebiegów podajnika: `pdftk A=nieparzyste.pdf B=parzyste.pdf shuffle A Bend-1 output dwustronny.pdf`.

### Formularz: pola, fill_form i polskie znaki

```bash przepis
/danaco-nexus/danaco-programs/dokumenty/unoserver/srodowisko/bin/python "$SKILL_DIR/scripts/formularz-probny.py" f.pdf
pdftk f.pdf dump_data_fields_utf8 | grep -E 'FieldName|FieldStateOption'
cp "$SKILL_DIR/assets/dane.xfdf" .
pdftk f.pdf fill_form dane.xfdf output pdftk.pdf flatten
pdftotext pdftk.pdf - | grep -E 'Żaneta|Gdańsk' | sed 's/^/pdftk: /'
printf '{"imie": "Żaneta Łęcka", "miasto": "Gdańsk", "zgoda": "/Yes"}' > dane.json
python-dokumenty-2 "$SKILL_DIR/scripts/wypelnij-formularz.py" f.pdf dane.json dobry.pdf --plaski
pdftotext dobry.pdf - | grep -E 'Żaneta|Gdańsk' | sed 's/^/skrypt: /'
# oczekiwane: FieldName: zgoda
# oczekiwane: FieldStateOption: Yes
# oczekiwane: pdftk: Żaneta Łęcka
# oczekiwane: pdftk: Gdańsk
# oczekiwane: skrypt: Żaneta Łęcka
# oczekiwane: skrypt: Gdańsk
```

Formularz zwykle używa kroju Helvetica (WinAnsi) bez polskich glifów: sam `fill_form` zapisywał wartości, ale rysował je jako „Gdask”, „aneta Łcka”, a `need_appearances` nie pomagało (poppler: „couldn't find a font for character”). Nakładka `bin/pdftk` dopisuje więc do `fill_form` opcję `replacement_font` z `zasoby/kroje/systemowe/truetype/dejavu/DejaVuSans.ttf` i `pdftotext` daje „Żółć gęślą jaźń” (naprawione 2026-10-12, działa z `flatten` i bez). Skrypt `wypelnij-formularz.py` zostaje dla formularzy wymagających kontroli nazw pól i dla innego kroju: ustawia wartości przez pypdf, a wygląd tworzy `pdftk … flatten`. Wartość pola wyboru
odczytaj z `FieldStateOption` (`Yes`, `On`, `1`, `Tak` zależnie od formularza). `flatten` zamienia pola
w treść — wersja do wysyłki i archiwum.

### Hasło i otwieranie zaszyfrowanego pliku

```bash przepis
printf '= Umowa\n' > u.typ && typst compile --ignore-system-fonts u.typ u.pdf
pdftk u.pdf output z.pdf owner_pw wlasciciel user_pw czytelnik allow printing 2> w.txt
pdftk z.pdf dump_data > e.txt 2>&1 || grep -o 'Failed to open input PDF file' e.txt
pdftk z.pdf input_pw czytelnik dump_data 2>/dev/null | grep NumberOfPages
# oczekiwane: Failed to open input PDF file
# oczekiwane: NumberOfPages: 1
```

Hasło w argumentach widać w `ps` (pdftk ostrzega) — w skryptach słowo `PROMPT` (hasło ze stdin)
albo zmienna z pliku 600. Do AES-256 użyj `qpdf --encrypt … 256`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak ż, ł, ś, ń w wypełnionym formularzu | wywołanie z `PDFTK_BEZ_CZCIONKI=1` albo własnym `replacement_font`, bez kroju z polskimi glifami | zwykłe `fill_form` przez nakładkę (DejaVu Sans) albo `scripts/wypelnij-formularz.py --plaski` |
| polskie znaki zepsute w metadanych | `update_info`, `dump_data` bez `_utf8` | warianty `_utf8` |
| pole wyboru się nie zaznacza | wartość inna niż `FieldStateOption` | odczytaj dopuszczalne wartości |
| `expecting "output" keyword` | `dump_data fields` ze spacją, brak `output` | `dump_data_fields_utf8`, kolejność argumentów |
| `Failed to open input PDF file` | plik z hasłem | `input_pw HASŁO` po pliku wejściowym |
| papier firmowy niewidoczny | nieprzezroczyste tło strony (skan) | `stamp` zamiast `background` |
| podpis cyfrowy nieważny | pdftk przepisał plik | operacje przed podpisem |
| formularz XFA się nie wypełnia | dynamiczny formularz XFA | pdftk obsługuje tylko AcroForm |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/wypelnij-formularz.py` | wypełnienie formularza z JSON z polskimi znakami, kontrola nazw pól, spłaszczenie |
| `scripts/formularz-probny.py` | formularz AcroForm do prób (pola tekstowe i pole wyboru) |
| `assets/papier.typ`, `assets/pismo.typ` | wzorce papieru firmowego i pisma A4 z marginesami pod nagłówek i stopkę |
| `assets/dane.xfdf` | wzorzec danych XFDF dla `fill_form` |
| `references/operacje-i-opcje.md` | pełna lista operacji, zakresów i opcji wyjścia, uprawnienia przy szyfrowaniu |
| `references/formularze-i-procesy.md` | formularze krok po kroku, FDF i XFDF, łańcuchy z typst, pyhanko i skanowaniem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pdftk` · danaco-id-0431 · plik `SKILL.md`
