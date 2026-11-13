---
skill: scribus
danaco-id: danaco-id-0607
program: scribus
plik: references/common-agent-mistakes.md
temat: "Czego model zwykle nie robi albo robi źle w składzie Scribusa i jak to naprawić (złe i dobre)"
---

# Błędy typowe agenta w składzie

## Kiedy czytać ten plik

Przed pierwszym składem w sesji i gdy wynik „jest poprawny, ale nie wygląda dobrze”.

| Błąd | Skutek | Zamiast tego |
|---|---|---|
| kolejność od układu: tytuł, obraz, tekst, stopka | druk bez idei | najpierw zdanie koncepcji i jedna dominująca forma (`concept-and-grid.md`) |
| tytuł 24–30 pt „żeby się mieścił” | brak hierarchii | `dopasuj_rozmiar(ramka, max_pt, wiersze=N)`: tytuł rośnie do granicy ramki |
| tło bez wystawania o spad | białe obrzeże po cięciu | `tlo_na_spad`, obraz od −3 mm; preflight `--spad-min 3` |
| rozmiar `PAPER_A4` z milimetrami | strona 2,83× za duża, bez błędu | krotka w mm, `skladlib.nowy_dokument` |
| ręczne `setFontSize` na każdej ramce | niespójne rozmiary, kosztowna poprawa | style znaków i akapitu |
| `setText` bez korekty tekstu | „w” i „a” kończą wiersze, „zł” osobno | `ramka_tekstu` (wywołuje `typografia.popraw`) |
| ciągły tekst bez dzielenia w wąskiej kolumnie | rwane prawy margines, szpary | `dziel=True` przy kolumnie poniżej 60 mm |
| kolory przez `defineColorCMYK` z procentami | kolor za blady (0–255) | `defineColorCMYKFloat`, `skladlib.kolory` |
| czerń 100/100/100/100 dla tekstu | pasowanie, TAC 400% | 0/0/0/100 |
| ścieżki względne w skrypcie | brak pliku, kod 0 | `SKLAD_KATALOG`, `sklad.sh` |
| ramka tekstu za niska | tekst ucięty bez ostrzeżenia | `eksport` przerywa przy przepełnieniu; wysokość = wiersze × interlinia + 1 mm |
| tytuł z łamaniem w środku wyrazu | „Naczyni / a” | `wiersze=` w `dopasuj_rozmiar`; Scribus łamie po znakach i nie zgłasza przepełnienia |
| zdjęcie 800 px w ramce 150 mm | 135 ppi, miękki druk | px ≥ mm × 11,8; sprawdź `pdfimages -list`, preflight |
| zdjęcie RGB w pliku | RGB w PDF/X, zmiana barw | konwersja `tificc` lub `magick` z profilem przed składem |
| tekst 6 pt na kolorowym tle | nieczytelne po pasowaniu | ≥ 8 pt, jasny na ciemnym, jedna farba |
| oddanie bez obejrzenia podglądu | błędy widoczne od pierwszego spojrzenia | `kontrola-wyniku.sh` i Read na PNG |
| pliki `_v2`, `_final` obok siebie | chaos | jeden skrypt, jedne dane; wynik nadpisujesz |
| pomijanie wzorców | przeciętne układy | `wzorce-przegladaj arkusz -k druk` przed pracą |

## Złe → dobre: tytuł plakatu

Złe: `createText` na pełną szerokość, `setFontSize(40)`, tytuł zajmuje trzecią część szerokości, pod nim 60% pustego tła
bez przyczyny.

Dobre: ramka na 58% wysokości, `dopasuj_rozmiar(tytul, 500, 20, 2, interlinia=0.9, wiersze=2)`: „Żniwa / słów” rośnie
do granicy ramki i wypełnia szerokość; poniżej linia akcentu i dane na siatce 12 kolumn.

## Złe → dobre: wizytówka

Złe: logo i 6 linii tekstu na jednej stronie, 6 pt, wszystko wyśrodkowane.

Dobre: awers to kolor i znak (litera 230 pt ucięta spadem), rewers to dane: osoba i funkcja na górze, kontakt przy
dolnym marginesie, jedna lewa krawędź (`wizytowka.py`). Cała informacja zmieści się w 3 poziomach hierarchii.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scribus` · danaco-id-0607 · plik `references/common-agent-mistakes.md`
