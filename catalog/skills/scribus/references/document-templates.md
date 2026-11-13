---
skill: scribus
danaco-id: danaco-id-0607
program: scribus
plik: references/document-templates.md
temat: "Parametry i klucze danych wzorów: wizytówka, plakat, ulotka, katalog, papier firmowy; jak je przerobić"
---

# Wzory dokumentów

## Kiedy czytać ten plik

Gdy zlecenie pasuje do jednego z wzorów i trzeba je przerobić na markę klienta. Dane (`assets/*.json`) zawierają
teksty i kolory CMYK w procentach; układ zmieniasz w skrypcie wzoru. Wszystkie wzory importują `skladlib.py`, eksportują
PDF/X-4 domyślnie (trzeci argument: `x4`, `x3`, `x1a`) i przerywają się, gdy tekst nie mieści się w ramce.

Uruchomienie: `bash $SKILL_DIR/scripts/sklad.sh $SKILL_DIR/scripts/<wzór>.py dane.json wynik.pdf [x4|x3|x1a] [a3|a2]`.

## wizytowka.py — 90 × 50 mm, 2 strony

| Klucz | Znaczenie |
|---|---|
| `firma`, `litera` | nazwa nad znakiem; litera znaku (230 pt, ucięta krawędzią) |
| `osoba`, `funkcja`, `telefon`, `email`, `www`, `adres` | rewers |
| `kolor_tla`, `kolor_znaku`, `kolor_tekstu` | CMYK w procentach |
| `litera_x`, `litera_y` | opcjonalnie: położenie litery, gdy inny kształt wymaga innego kadru |

Układ: awers kolor na spad, litera zakotwiczona prawym brzegiem poza cięciem, nazwa firmy na lewej siatce; rewers: dane po
lewej, mała litera w prawym górnym rogu. Marginesy 6 mm.

## plakat.py — A3 (spad 3 mm) lub A2 (spad 5 mm)

| Klucz | Znaczenie |
|---|---|
| `tytul` | wiersze rozdzielone `\n`; rośnie do granicy pola (58% wysokości) |
| `podtytul`, `termin`, `miejsce`, `szczegoly` (lista akapitów), `adres_www` | treść |
| `kolor_tla`, `kolor_tytulu`, `kolor_akcentu` | CMYK w procentach |
| `obraz` | opcjonalnie pas obrazu (pełna szerokość, 28% wysokości); przy plakacie typograficznym pomiń |

Rytm: tytuł na górze, linia akcentu na 66% wysokości, podtytuł (5,6 kolumny) i szczegóły (kolumny 8–12), data i miejsce, adres
przy dolnym marginesie. Rozmiary tekstu skalują się współczynnikiem szerokości strony (`k`).

## ulotka.py — A5, 2 strony

| Klucz | Znaczenie |
|---|---|
| `haslo` | tytuł awersu (`\n` łamie wiersze), rośnie do 40% wysokości |
| `lead`, `akapity` (lista), `punkty` (lista), `cena_lub_oferta`, `kontakt` (lista) | rewers |
| `kolor_tla`, `kolor_hasla`, `kolor_akcentu`, `kolor_tekstu` | CMYK w procentach |
| `obraz` | pełna szerokość od dolnej połowy do spadu; ≥ 1750 px szerokości i ≥ 1280 px wysokości (300 ppi) |

Układ: awers hasło i obraz do spadu; rewers lead, dwie kolumny (treść, punkty) rozdzielone linią, pas oferty i kontaktu na dole.

## katalog.py — A5, strony wielokrotności 4

| Klucz | Znaczenie |
|---|---|
| `tytul`, `podtytul` | okładka |
| `produkty[]` | `nazwa`, `numer`, `opis`, `cena`, `obraz` (plik, ≥ 1820 × 1450 px) |
| `kolor_tla`, `kolor_tytulu`, `kolor_akcentu`, `kolor_tekstu` | CMYK w procentach |

Każdy produkt ma stronę: obraz do spadu u góry, numer katalogowy, nazwa, opis, cena po prawej, stopka z numerem strony
(parzyste po lewej, nieparzyste po prawej). Brak pliku obrazu przerywa skład (nie wstawiamy zamienników). Strony dopełniające do
wielokrotności 4 zostają puste z numerem; zaplanuj na nich spis lub notatki.

## papier-firmowy.py — A4, DIN 5008 forma B

| Klucz | Znaczenie |
|---|---|
| `firma`, `nadawca` | nazwa (krój znaku) i wiersz nadawcy nad adresem (6,5 pt) |
| `adresat` (lista), `miejscowosc_data`, `temat`, `tresc` (lista), `podpis` | list |
| `stopka` | lista kolumn, każda to lista wierszy |
| `kolor_znaku`, `kolor_tekstu` | CMYK w procentach |

Pole adresowe (85 mm szerokości, od 53 mm od góry, nadawca nad nim) leży 25 mm od lewej krawędzi, pod oknem koperty DL, znaczniki składania na
105 i 210 mm, dziurkowania na 148,5 mm, margines lewy 25 mm.

## Własny dokument

Skopiuj najbliższy wzór, zmień dane i układ, zachowaj: `nowy_dokument` w mm, kolory z `kolory`, tekst przez style i
`ramka_tekstu`, tła przez `tlo_na_spad`, `eksport` na końcu, `uruchom(sklad, ...)` na dole skryptu. Funkcje pomocnicze:

| Funkcja | Zadanie |
|---|---|
| `nowy_dokument(szer, wys, margines, strony, spad)` | dokument w mm ze spadem, `strony` stron |
| `kolory({...})` | paleta CMYK w procentach |
| `styl_znakow`, `styl_akapitu` | style; interlinia stała w pt |
| `ramka_tekstu`, `ramka_akapitow` | tekst z typografią; kilka stylów w jednej ramce |
| `dopasuj_rozmiar(ramka, max, min, krok, interlinia, wiersze)` | rozmiar tytułu do ramki |
| `prostokat`, `linia`, `obraz`, `tlo_na_spad` | elementy i tła na spad |
| `przepelnienia()`, `eksport(plik, wersja, znaczniki, dpi)` | kontrola i eksport |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scribus` · danaco-id-0607 · plik `references/document-templates.md`
