---
skill: pdfcpu
danaco-id: danaco-id-0429
program: pdfcpu
plik: references/diagnoza.md
temat: "Objaw, przyczyna, naprawa: komunikaty błędów i dziwne wyniki pdfcpu"
---

# Diagnoza

Kiedy czytać ten plik: gdy `pdfcpu` zwróciło błąd albo wynik wygląda inaczej, niż oczekiwano.

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `refusing to overwrite existing file`, kod 1 | plik wyjściowy istnieje | `--force` albo nowa nazwa |
| `writing wynik.pdf...`, potem błąd i brak pliku | komunikat pojawia się przed operacją | czytaj ostatni wiersz błędu, nie pierwszy |
| `validate: … missing root dict` | plik nie jest PDF albo jest ucięty | nowa kopia; `qpdf --check` |
| strict: `invalid date` | pedantyczna kontrola dat z typst i img2pdf | relaxed jako kontrola |
| `ambiguous parameter prefix` | skrót klucza w opisie | pełny klucz (`scale:`) |
| `parsing "3mm": invalid syntax` | jednostka w opisie | `-u mm` i same liczby |
| brak ż, ł, ć w stemplu lub znaku wodnym | font standardowy | `fontname:Roboto-Regular` (`fonts list`) |
| `mode must be one of` | `-mode text` zamiast `-m text` | `-m` |
| `unknown shorthand flag: 'u' in -upw` | hasło jako opcja krótka | `--upw` |
| plik nie otwiera się po szyfrowaniu | brak hasła użytkownika albo zły klucz | `info --upw …`; test otwarcia po `encrypt` |
| klient nie może wydrukować | `--perm` domyślnie `none` | `--perm print` |
| `form fill` kończy się kodem 0, wartości brak | nazwy pól z innego wzorca | `form list`, własny `form export` |
| `form fill` nie ustawia wartości | wartość w złym typie (tekst zamiast `true`, opcja spoza `options`) | wartości według tabeli typów w `formularze-acroform.md`; kontrola `--pole` |
| pole z polskim tekstem puste lub z krzakami w zrzucie | kodowanie `WinAnsiEncoding` pola | `wypal-formularz.py` |
| puste pola tekstowe niewidoczne na zrzucie | `create` nie rysuje pustego pola | podkreślenia we wzorcu; dane sprawdzaj `form list` |
| w `create` wszystkie pola w lewym dolnym rogu | `position` zamiast `anchor` i `dx`, `dy` | `"anchor": "bl", "dx": …, "dy": …` |
| `create`: `field … width <= 0` | pole wyboru lub przyciski bez `width` | `width` i `height` |
| `create`: `radiobuttongroups.buttons: missing label` | przyciski radiowe bez etykiety | `buttons.label` z `value` i `width` |
| `create`: cannot unmarshal number 0.75 into … Border.Width | szerokość ramki to liczba całkowita | `"width": 1` |
| `split` lub `extract`: `no such file or directory` | brak katalogu docelowego | `mkdir -p` |
| numeracja „Strona 3 z 4” w dłuższym dokumencie | numeracja przed zmianą liczby stron | stempluj na końcu |
| format netto 204 × 291 zamiast A4 | TrimBox na dokumencie bez spadu | dokument 216 × 303, potem `trim:3` |
| n-up w rozmiarze pierwszej strony | brak `form:` | `form:A4` |
| `merge` w złej kolejności | kolejność argumentów | jawna lista plików |
| pola po `multifill -m merge` mają przedrostek `6.` | kolejne instancje formularza | szukaj po `form list`, nie po równości nazw |
| zakładki źródeł znikły po `merge` | domyślny tryb zakładek | `--bookmark-mode preserve` albo `qpdf` |
| `optimize` nie zmniejsza pliku | pliki z `create` są już zwarte; rozmiar to zdjęcia | `mutool clean -gggz` z próbkowaniem albo `gs` |
| podwójna numeracja strony po stemplu | źródło ma własną stopkę z numerem (np. z libreoffice) | `kontrola-pdf.py`, zrzut stopki; stempluj tylko pliki bez numerów albo wyłącz numerację w źródle |

Gdy objaw nie pasuje: `pdfcpu validate plik.pdf`, `pdfcpu info plik.pdf`, `pdfcpu version`, potem zrzut przez
`kontrola-pdf.py` i porównanie z plikiem źródłowym.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pdfcpu` · danaco-id-0429 · plik `references/diagnoza.md`
