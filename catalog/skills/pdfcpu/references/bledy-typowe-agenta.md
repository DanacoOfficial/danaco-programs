---
skill: pdfcpu
danaco-id: danaco-id-0429
program: pdfcpu
plik: references/bledy-typowe-agenta.md
temat: "Czego agent zwykle nie robi albo robi źle przy PDF i jak to naprawić"
---

# Błędy typowe agenta przy pracy z PDF

Kiedy czytać ten plik: gdy wynik „zapisał się”, kod wyjścia jest 0, a nie masz dowodu, że plik jest dobry; tu są błędy, które
powtarzają się najczęściej, z poprawką.

| # | Błąd | Skutek | Poprawka |
|---|---|---|---|
| 1 | uznaje kod 0 i komunikat „filling…” za dowód wypełnienia | pole puste lub z krzakami, nikt nie sprawdził | `kontrola-pdf.py --pole nazwa=wartość` i zrzut |
| 2 | wypełnia formularz z polskimi imionami i oddaje plik bez oglądania | w czytniku bez własnego przerysowania pola puste albo z krzakami (pomiar: `formularze-acroform.md`) | po `fill` `wypal-formularz.py`, zrzut, dwa pliki (z polami i wypalony) |
| 3 | pisze JSON do `form fill` ręcznie od zera | zły typ wartości (tekst w polu wyboru, opcja spoza listy) | zaczyna od `form export` i zmienia wartości |
| 4 | zakłada, że nazwy pól znają się z opisu zlecenia | `fill` nic nie zmienia, bez błędu | `form list` na pliku klienta przed pierwszym `fill` |
| 5 | stempel bez `fontname:` | „zażółć” staje się „za ó”, bez ostrzeżenia | `fontname:Roboto-Regular` w każdym stemplu z polskim tekstem |
| 6 | numeruje strony, potem dodaje lub usuwa strony | „Strona 3 z 4” w dokumencie o 6 stronach | numeracja po ostatniej zmianie liczby stron |
| 7 | używa `watermark` na dokumencie z tłem lub zdjęciami | znak niewidoczny | `stamp` z `op:0.25` |
| 8 | wpisuje jednostki w opisie (`"3mm"`) albo skraca klucze (`sc:`) | błąd składni | `-u mm`, pełne klucze |
| 9 | `trim:3` na zwykłym A4 | format netto 204 × 291 mm | dokument 216 × 303, potem `trim:3` |
| 10 | n-up bez `form:` | arkusz w rozmiarze pierwszej strony | `form:A4` |
| 11 | szyfruje bez `--perm print` | klient nie wydrukuje oferty | `--perm print` i test otwarcia |
| 12 | ufa samemu hasłu właściciela | treść dostępna dla każdego | hasło użytkownika |
| 13 | nadpisuje plik źródłowy | brak drogi powrotu, `--force` bez namysłu | wynik pod nową nazwą, źródło nietknięte |
| 14 | `crop` jako sposób usunięcia danych | treść zostaje w pliku | `mutool` (redakcja) albo `pages remove` |
| 15 | łączy bez sprawdzenia rozmiarów stron | skok formatu w dokumencie | `info` źródeł, `resize` albo `nup form:A4` |
| 16 | `validate -m strict` jako jedyna kontrola | fałszywy błąd `invalid date` w plikach z typst | relaxed jako kontrola, strict informacyjnie |
| 17 | `form lock` jako zabezpieczenie danych | flaga, którą część programów ignoruje | wypalenie albo hasło, zależnie od celu |
| 18 | ogląda tylko stronę 1 | błąd na stronie 7 zostaje | `arkusz.png` i strona o największej gęstości |
| 19 | wpisuje hasło w polecenie zapisane w raporcie | wyciek do historii | hasło ze zmiennej środowiskowej |
| 20 | wynik formularza z `create` ocenia po zrzucie z pustymi polami | „formularz jest pusty” | `create` nie rysuje pustych pól tekstowych; sprawdź `form list` i dodaj podkreślenia we wzorcu |
| 21 | stempluje numer na PDF z własną stopką | dwa numery strony, jeden pod drugim (zmierzone na raporcie z libreoffice) | zrzut stopki przed stemplowaniem; numeracja w jednym miejscu: w źródle albo w pdfcpu |

## Przykład: zły i dobry przebieg przy wypełnieniu

Źle: `pdfcpu form fill zgloszenie.pdf dane.json wynik.pdf && echo gotowe`. Dobrze:

```bash
pdfcpu form export zgloszenie.pdf pola.json          # nazwy i typy z pliku klienta
# edycja wartości w pola.json (checkbox: true/false, opcja z listy options)
pdfcpu form fill zgloszenie.pdf pola.json wypelniony.pdf
python-dokumenty-2 "$SKILL_DIR/scripts/kontrola-pdf.py" wypelniony.pdf --katalog kw --pole imie_nazwisko="Łukasz Żółć"
python-dokumenty-2 "$SKILL_DIR/scripts/wypal-formularz.py" wypelniony.pdf do-wyslania.pdf
python-dokumenty-2 "$SKILL_DIR/scripts/kontrola-pdf.py" do-wyslania.pdf --katalog kw2 --bez-pol --fraza "Łukasz Żółć"
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pdfcpu` · danaco-id-0429 · plik `references/bledy-typowe-agenta.md`
