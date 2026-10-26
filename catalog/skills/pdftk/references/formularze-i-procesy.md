---
skill: pdftk
danaco-id: danaco-id-0431
program: pdftk
plik: references/formularze-i-procesy.md
temat: "Formularze PDF krok po kroku, FDF i XFDF, łańcuchy pism i skanów z innymi programami, kontrola wyniku"
---

# pdftk: formularze i procesy

Kiedy czytać ten plik: gdy wypełniasz serię formularzy z danych (CSV, baza), przygotowujesz pismo
na papierze firmowym do podpisu albo składasz skan dwustronny, i gdy trzeba sprawdzić wynik przed
wysłaniem.

## Formularz z danych — kolejność

1. `pdftk formularz.pdf dump_data_fields_utf8` — nazwy pól, typy, wartości pól wyboru.
2. Dane jako JSON (klucze = `FieldName`, pole wyboru = `/` + wartość z `FieldStateOption`).
3. `python-dokumenty-2 $SKILL_DIR/scripts/wypelnij-formularz.py formularz.pdf dane.json wynik.pdf --plaski`
   — skrypt sprawdza nazwy pól (kod 1 i lista dostępnych przy literówce).
4. Kontrola: `pdftotext wynik.pdf -` zawiera wartości z polskimi znakami; przy wersji niespłaszczonej
   `pdftk wynik.pdf dump_data_fields_utf8` pokazuje `FieldValue`.

Seria: pętla po wierszach CSV w powłoce albo w Pythonie, jeden plik JSON na wiersz, nazwa pliku
wyjściowego z identyfikatora (bez `/` — zamień na `-`).

## FDF czy XFDF

| Format | Zalety | Wady |
|---|---|---|
| XFDF (XML, UTF-8) | czytelny, łatwy do wygenerowania, polskie znaki w wartościach | — |
| FDF (`generate_fdf`) | szkielet ze wszystkimi polami | kodowanie wartości (`\376\377` UTF-16) uciążliwe przy ręcznej edycji |

Format danych nie wpływa na glify: o polskich literach w wyglądzie pól decyduje krój. Nakładka `bin/pdftk` dopisuje
do `fill_form` opcję `replacement_font` z DejaVu Sans, więc pola mają polskie litery (z `flatten` i bez). Przy własnym
kroju podaj `replacement_font plik.ttf` sam; `need_appearances` zostawia rysowanie przeglądarce i działa tylko, gdy
formularz ma osadzony krój z polskimi znakami (Word, LibreOffice).

## Pismo na papierze firmowym do podpisu

1. Treść: `typst` albo `pandoc` (marginesy pod nagłówek i stopkę papieru, jak `assets/pismo.typ`).
2. `pdftk pismo.pdf background papier.pdf output pismo-firmowe.pdf`.
3. `pdftk … update_info_utf8 info.txt` — tytuł i autor.
4. Podpis PAdES na końcu (`pyhanko`) — każda operacja pdftk po podpisie go unieważnia.

## Skan dwustronny

1. Dwa przebiegi podajnika: strony nieparzyste, potem parzyste (zwykle w odwrotnej kolejności).
2. `pdftk A=nieparzyste.pdf B=parzyste.pdf shuffle A Bend-1 output dwustronny.pdf`.
3. Strony do góry nogami: `pdftk dwustronny.pdf rotate 2-endsouth output …` tylko dla parzystych
   (`evensouth`).
4. OCR: `ocrmypdf -l pol dwustronny.pdf wynik.pdf`.

## Kontrola przed wysłaniem

- `pdfinfo` — tytuł, liczba stron, szyfrowanie.
- `pdftotext -layout` — treść i wartości pól z polskimi znakami.
- `pdftoppm -r 80 -png -f 1 -l 1 wynik.pdf podglad` — oględziny papieru firmowego i pól.
- `pdftk wynik.pdf dump_data_utf8` — zakładki wskazują właściwe strony.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pdftk` · danaco-id-0431 · plik `references/formularze-i-procesy.md`
