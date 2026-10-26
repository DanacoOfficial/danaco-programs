---
skill: libreoffice
danaco-id: danaco-id-0413
program: libreoffice
plik: references/kryteria-jakosci.md
temat: "Po czym poznać dokument dobry i słaby: progi liczbowe dla DOCX, XLSX, PPTX i PDF, lista kontrolna przed oddaniem"
---

# Kryteria jakości dokumentu

Kiedy czytać ten plik: przed oddaniem każdego pliku Office lub PDF oraz gdy trzeba ocenić cudzy dokument
i uzasadnić ocenę liczbą, a nie przymiotnikiem.

Progi poniżej to wartości, które mierzą `kontrola-struktury.py` i `kontrola-wizualna.py` albo które odczytasz
z arkusza podglądu. „Błąd” blokuje oddanie, „uwaga” trzeba wymienić w raporcie lub poprawić.

## 1. Dokument tekstowy (DOCX, ODT)

| Cecha | Dobrze | Słabo | Poziom |
|---|---|---|---|
| style akapitów | każdy akapit w stylu z nazwą oznaczającą rolę; co najmniej Title lub Heading 1, Heading 2, Normal, jeden styl listy | wszystko w Normal, nagłówek pogrubieniem 14 pt | błąd, gdy cały tekst w Normal |
| formatowanie ręczne | krój, rozmiar, kolor wpisany wprost w ≤ 10% przebiegów | więcej niż 25% przebiegów | uwaga |
| hierarchia nagłówków | poziomy bez przeskoków (1, 2, 3) | 1 i od razu 3 | błąd |
| puste akapity | brak serii dwóch i więcej; odstęp w stylu | Enter jako odstęp | uwaga |
| listy | styl listy z numeracją z definicji | wpisane „1.”, „-”, „a)” w tekście | uwaga od trzech akapitów |
| krój | 1–2 rodziny, każda ma zamiennik o tych samych wymiarach liter | Aptos, Segoe UI, Georgia bez zamiennika | uwaga |
| rozmiar tekstu podstawowego | 10–12 pt | poniżej 9,5 pt albo powyżej 13 pt | ocena |
| interlinia tekstu | 1,2–1,45 | 1,0 lub 2,0 bez powodu | ocena |
| długość wiersza | 45–90 znaków (mediana wierszy pełnych) | ponad 100 znaków | uwaga |
| marginesy | 20–30 mm po bokach, ≥ 18 mm góra i dół | poniżej 15 mm albo tekst przy samej krawędzi | błąd przy tekście bliżej niż 10 pt od krawędzi |
| format papieru | A4 (210 × 297 mm) | Letter z szablonu bibliotek | uwaga |
| nagłówek na dole strony | brak | nagłówek jest ostatnim wierszem strony | błąd |
| ostatnia strona | ≥ 4 wiersze tekstu | 1–3 wiersze | uwaga |
| tabele | styl tabeli, powtarzany wiersz nagłówka powyżej 2 wierszy, wiersze nie dzielą się między strony | ręczne ramki, brak nagłówka | uwaga |
| obrazy | tekst alternatywny przy każdym, podpis, ≥ 150 ppi przy rozmiarze w dokumencie | brak opisu, rozmycie | błąd (opis), uwaga (ppi) |
| zmiany śledzone, komentarze | brak w pliku do wysyłki | pozostałe z recenzji | błąd |
| właściwości | Tytuł wypełniony, język pl-PL w stylach | puste | uwaga |
| typografia | `typografia-dokumentu.py --sprawdz` kończy się kodem 0 | proste cudzysłowy, „ - ”, spójnik na końcu wiersza | uwaga |
| stopka długiego dokumentu | numer strony „Strona X z Y” | brak | uwaga powyżej 40 akapitów |

## 2. Arkusz (XLSX, ODS)

| Cecha | Dobrze | Słabo | Poziom |
|---|---|---|---|
| formuły | wynik zapisany w pliku (po `lo.py przelicz`) | formuły bez wartości zbuforowanych: czytniki i pandas widzą puste | błąd |
| błędy formuł | brak (`#DIV/0!`, `#REF!`, `#NAME?`) | choćby jeden | błąd |
| format liczb | kwoty `#,##0.00`, procenty `0,0%`, daty `RRRR-MM-DD` | Ogólny przy liczbach od 1000 i przy ułamkach | uwaga |
| nagłówek | pogrubiony, wyraźnie odróżniony, zamrożony przy > 12 wierszach | brak zamrożenia | uwaga |
| szerokości kolumn | jawne, brak `###` | domyślne, `###` na wydruku | błąd przy `###` |
| liczby | wyrównane do prawej, jednakowa liczba miejsc | wyśrodkowane, różne miejsca | ocena |
| kolor | akcent do 2 kolorów, ujemne wartości wyróżnione z kontrastem ≥ 4,5:1 | tęcza, kolor jako jedyny nośnik znaczenia | ocena |
| druk | A4, dopasowanie do szerokości, powtarzany nagłówek przy > 45 wierszach | wydruk ucięty po prawej | uwaga |
| scalone komórki | tylko w tytule | w danych (psują filtr i sortowanie) | informacja |
| obliczenia | stałe liczbowe w osobnych komórkach, formuły się do nich odwołują | liczba wpisana wprost w formułę | ocena |

## 3. Prezentacja (PPTX, ODP)

| Cecha | Dobrze | Słabo | Poziom |
|---|---|---|---|
| tytuł slajdu | w polu tytułu układu, zdanie z wnioskiem („Sprzedaż wzrosła o 12%”) | pole tekstowe z napisem, temat zamiast wniosku („Wyniki”) | błąd (brak tytułu) |
| słowa na slajd | do 60 (twardy limit 90) | akapity | uwaga powyżej 90 |
| rozmiar tekstu | treść ≥ 18 pt, nic poniżej 14 pt | 10–12 pt do zmieszczenia akapitu | uwaga poniżej 14 pt |
| układy | każdy slajd z układu szablonu; pola układu zamiast luźnych pól | 3 i więcej luźnych pól tekstowych | uwaga |
| puste pola zastępcze | brak | „Kliknij, aby dodać tekst” | błąd |
| kształty | w obrębie slajdu | wystają poza krawędź | błąd |
| obrazy | tekst alternatywny, bez rozmycia | brak opisu | błąd |
| wykres | natywny (edytowalny), podpisy wartości bezpośrednio, jeden wyróżniony kolor | obraz wykresu, legenda zamiast podpisów | ocena |
| tekst przy dolnej krawędzi | do 93% wysokości | schodzi poniżej | uwaga |

## 4. PDF (wynik końcowy)

| Cecha | Wymóg |
|---|---|
| kroje | wszystkie osadzone (`pdffonts`, kolumna `emb` = yes), brak krojów zastępczych innych niż zamierzone |
| archiwum, e-urząd, sąd | `verapdf --flavour 2b` = PASS (eksport `--pdfa 2`) |
| dostępność | `verapdf --flavour ua1` = PASS (eksport `--ua`); wymaga tytułu dokumentu i tekstu alternatywnego obrazów |
| wymiary | A4 595 × 842 pt albo zamierzony format (slajdy 960 × 540 pt) |
| strony | liczba zgodna ze zleceniem, brak stron pustych |
| tekst | `pdftotext -layout` zwraca czytelną treść z polskimi znakami |

## 5. Kontrast i kolor w dokumencie

Wzorem jest zasada marki Nexus: wartości pochodzą z tokenów, a akcent zajmuje niewielką część powierzchni.

- Tekst podstawowy: kontrast ≥ 4,5:1 z tłem; tekst duży (od 18 pt lub 14 pt pogrubiony) i grafika niosąca
  informację: ≥ 3:1. Wzór liczenia: luminancja względna sRGB, `(L1 + 0,05) / (L2 + 0,05)`.
- Paleta wzorców w `assets/` (policzone): tekst `#222B36` na białym 14,3:1; tekst przygaszony `#5B6770` 5,8:1;
  akcent `#0E5A6B` 7,8:1; przygaszony na tle `#EEF3F5` 5,2:1; biały na atramencie `#17283B` 15,0:1; tło danych
  `#7A949E` na białym 3,2:1 (jasny odcień `#9DB8C0` ma tylko 2,1:1 i nie nadaje się na słupki niosące informację).
- Akcent (kolor poza neutralnymi) na stronie: nagłówek, linia, punktor, wyróżniona wartość; nie więcej niż kilka
  procent powierzchni. Kolor nie może być jedynym nośnikiem znaczenia: dokument ma się czytać po wydruku czarno-białym.
- Tło tekstu inne niż białe: sprawdź kontrast pary, a nie tylko koloru tekstu.

## 6. Lista kontrolna przed oddaniem

1. `kontrola-struktury.py` bez błędów, uwagi poprawione albo wymienione w raporcie.
2. `kontrola-wizualna.py` bez błędów; `arkusz.png` obejrzany; strona 1 obejrzana w całości.
3. Liczba stron zgodna z zakresem zlecenia; brak stron pustych i nagłówków osieroconych.
4. Spis treści, numery stron i odsyłacze zaktualizowane po ostatniej zmianie treści.
5. Typografia: `typografia-dokumentu.py --sprawdz` = 0.
6. Brak zmian śledzonych, komentarzy, ukrytych arkuszy, metadanych autora, których nie powinno być.
7. PDF (jeśli zlecono): kroje osadzone, `verapdf` zgodnie z celem, tekst wyszukiwalny.
8. Raport: liczby zmian, wyniki kontroli, uwagi pozostałe, założenia przyjęte przy braku danych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `libreoffice` · danaco-id-0413 · plik `references/kryteria-jakosci.md`
