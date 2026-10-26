---
skill: libreoffice
danaco-id: danaco-id-0413
program: libreoffice
plik: references/arkusze-xlsx.md
temat: "Arkusze XLSX i ODS: budowa czytelnego arkusza, formuły żywe i przeliczone, formaty liczb po polsku, druk, wykresy, kontrola błędów i wartości zbuforowanych"
---

# Arkusze XLSX

Kiedy czytać ten plik: gdy arkusz jest produktem dla człowieka (zestawienie, kalkulacja, raport), gdy zapisujesz
formuły z kodu, gdy pandas lub czytnik widzi puste komórki, albo gdy arkusz ma się dobrze drukować i wyglądać.

## Spis treści

1. Zasady budowy
2. Formuły: żywe i policzone
3. Formaty liczb
4. Wygląd arkusza
5. Druk
6. Wykres
7. Kontrola
8. Przepis: formuły z kodu do pliku z wartościami
9. Pułapki

## 1. Zasady budowy

| Zasada | Dlaczego |
|---|---|
| jedna tabela danych w jednym arkuszu, od A1 albo od ustalonego wiersza, jednowierszowy nagłówek | filtr, sortowanie, tabele przestawne i import czytają taki układ |
| bez pustych wierszy i kolumn w danych, bez scalonych komórek w danych | scalone komórki psują sortowanie i filtr; scalaj tylko tytuł |
| osobne arkusze: Dane, Założenia (stałe, stawki), Wyniki | stała liczona w jednym miejscu; arkusz wyników czytelny dla odbiorcy |
| stałe w komórkach, formuły się do nich odwołują | `=B2*Zalozenia!$B$1`, nie `=B2*0.23` |
| odwołania bezwzględne (`$`) do stałych i sum | formuła kopiowana w dół nie traci celu |
| formuły żywe, nie wartości policzone w kodzie | arkusz reaguje na zmianę danych |
| tytuł i uwaga (źródło, jednostka, data) nad tabelą | odbiorca wie, co czyta |
| kolor tylko tam, gdzie liczba odbiega (ujemna, przekroczona) | kolor niesie informację, nie ozdobę |

## 2. Formuły: żywe i policzone

Plik XLSX przechowuje formułę oraz jej ostatnio policzony wynik (wartość zbuforowaną). To drugie jest źródłem
najczęstszych problemów:

| Źródło pliku | Wartość zbuforowana | Skutek (zmierzony) |
|---|---|---|
| Excel, LibreOffice | tak | czytniki i pandas widzą liczby |
| openpyxl | brak | `pandas.read_excel` i `load_workbook(data_only=True)` zwracają `None`; LibreOffice przelicza przy otwarciu |
| xlsxwriter, `write_formula` bez `value` | zapisane `0` | LibreOffice pokazuje `0`, bo plik podpisany „Microsoft Excel” uchodzi za policzony |

Naprawa (zawsze po zapisie formuł z kodu): `lo.py przelicz WE WY`. Wykonuje pełne przeliczenie, wypisuje komórki
z błędem formuły (`#DIV/0!`, `#REF!`, `#NAME?`) i zapisuje plik z wartościami (kod 1, gdy są błędy). Po nim
`kontrola-struktury.py` nie zgłasza `wzory-bez-wartosci`. Przy tworzeniu pliku xlsxwriter podaj `value=` policzone
w Pythonie (wzorzec: `buduj-szablony.py`), aby arkusz był poprawny także bez przeliczenia.

Składnia formuł zależy od miejsca zapisu:

| Gdzie | Nazwy funkcji | Separator argumentów |
|---|---|---|
| plik XLSX (openpyxl, xlsxwriter) | angielskie (`SUM`, `IF`, `XLOOKUP`) | przecinek |
| UNO `setFormula` | angielskie | średnik; przecinek daje `#NAME?` |
| UNO, polska nazwa (`SUMA`) | nie działa (`#NAME?`) | |

`XLOOKUP`, `SUMIF` i `TEXT` działają w LibreOffice 26.2 (sprawdzone). Funkcje dostępne tylko w nowych wersjach
Excela po sprawdzeniu w LibreOffice: jeśli wynik to `#NAME?`, odbiorca z innym edytorem zobaczy to samo.

## 3. Formaty liczb

Kody formatu zapisane w pliku są niezależne od języka; to edytor odbiorcy wyświetla je po swojemu (w Polsce
przecinek dziesiętny i spacja tysięcy).

| Dane | Kod w pliku | Wyświetla się (PL) |
|---|---|---|
| kwota | `#,##0.00` | 1 234,50 |
| kwota z walutą | `#,##0.00 "zł"` | 1 234,50 zł |
| tysiące bez miejsc | `#,##0` | 1 235 |
| procent | `0.0%` | 12,3% |
| zmiana ze znakiem | `+0.0%;-0.0%;0.0%` | +12,3% |
| data | `yyyy-mm-dd` | 2026-10-10 |
| data słownie | `d mmmm yyyy` | 10 października 2026 |

W UNO kod formatu podajesz w składni języka, dla którego go zakładasz (`# ##0,00\ "zł"` dla `pl-PL`; wzorzec w
`uno-edycja-bez-okna.md`). Format zapisany z UNO ma w pliku prefiks `[$-415]` (język polski).

Zasady: kwoty z jednakową liczbą miejsc po przecinku w kolumnie, wyrównane do prawej; procenty jako ułamek
(0,123 z formatem procentowym), nigdy tekst „12,3%”; daty jako daty, nie tekst; tekst z liczbą (kod, numer
faktury) jako tekst, żeby nie tracić zer wiodących. Format `General` przy liczbach od 1000 albo z ułamkiem to błąd,
który zgłasza `kontrola-struktury.py`.

## 4. Wygląd arkusza

Wzorzec `assets/szablon-zestawienie.xlsx` (zbudowany przez `buduj-szablony.py`, xlsxwriter):

- Tytuł 16 pt pogrubiony, uwaga 9,5 pt przygaszona; siatka ukryta; nagłówek tabeli pogrubiony na tle koloru tła
  z linią akcentu nad i pod; wiersze oddzielone jasną linią; wiersz „Razem” z liniami akcentu.
- Liczby wyrównane do prawej, tekst do lewej, nagłówek kolumny tak jak jej dane.
- Szerokości kolumn jawne (znaki): nazwa 29, region 12, liczby 13.
- Zamrożony nagłówek (`freeze_panes`), autofiltr na nagłówku.
- Pasek danych w kolumnie udziału (kolor przygaszony, pełny), ujemna zmiana czerwonym pogrubieniem
  (`#B3261E`, kontrast 6,5:1 na białym).
- Czcionka Calibri (zamiennik Carlito): arkusz wygląda tak samo na serwerze i u odbiorcy.

Szerokość dopasowana do treści w UNO: `kolumna.OptimalWidth = True`. W plikach z kodu policz ją z długości
tekstu (≈ 1 znak = 1 jednostka, nagłówek +2).

## 5. Druk

Ustaw, zanim ktoś wydrukuje: A4 (`set_paper(9)` w xlsxwriter, `paperSize = 9` w openpyxl), orientacja według
szerokości tabeli, dopasowanie do szerokości jednej strony (`fit_to_pages(1, 0)`), powtarzany wiersz nagłówka
(`repeat_rows`), stopka „Strona &P z &N”, marginesy boczne 0,6 cala. Arkusz bez dopasowania drukuje się z kolumną
na drugiej stronie. `kontrola-wizualna.py` pokazuje strony PNG i zgłasza `###` oraz drobny druk (zmierzone:
dopasowanie zmniejszające tabelę o 10% obniżyło stopkę z 8 pt do 6,5 pt, więc szerokości kolumn dobrano tak,
aby skala wynosiła blisko 100%).

## 6. Wykres

- Natywny wykres arkusza (xlsxwriter `add_chart`), nie obraz: odbiorca może zmienić dane.
- Słupki poziome przy długich nazwach kategorii (nazwy czytelne bez obrotu); pionowe przy kilku krótkich.
- Dwie serie: jedna przygaszona `#7A949E` (kontrast 3,2:1), jedna akcentu; jedna seria: jeden kolor, bez legendy.
- Siatka jasna (`#E3E8EC`), oś wartości bez linii, tytuł 13 pt pogrubiony, krój Calibri.
- Wykres na osobnym arkuszu, gdy tabela jest długa; strona pozioma, dopasowanie do jednej strony.

## 7. Kontrola

1. `kontrola-struktury.py PLIK.xlsx`: formuły bez wartości, błędy formuł, format Ogólny, brak zamrożenia, szerokości
   domyślne, ukryte arkusze, powiązania zewnętrzne, uszkodzone nazwy, papier inny niż A4.
2. `lo.py przelicz`, a potem odczyt `data_only=True` i porównanie z obliczeniem kontrolnym w Pythonie
   (np. suma kolumny) z tolerancją 1e-9.
3. `kontrola-wizualna.py`: strony PNG, `###`, obcięcie po prawej, drobny druk; obejrzyj `arkusz.png`.
4. Arkusz oddawany poza organizację: usuń ukryte arkusze i nazwy, sprawdź metadane autora.

## 8. Przepis: formuły z kodu do pliku z wartościami

```bash przepis
python-dokumenty-2 -c "
import openpyxl
ws = openpyxl.Workbook().active
for wiersz in (['Produkt', 'Ilość', 'Cena', 'Wartość'], ['Kubek', 2, 39.99, '=B2*C2'],
               ['Talerz', 5, 12.5, '=B3*C3'], ['Razem', None, None, '=SUM(D2:D3)']):
    ws.append(wiersz)
ws.parent.save('zestawienie.xlsx')"
python-dokumenty-2 "$SKILL_DIR/scripts/kontrola-struktury.py" zestawienie.xlsx 2>/dev/null || echo "kod=$?"
/usr/bin/python3 -I "$SKILL_DIR/scripts/lo.py" przelicz zestawienie.xlsx policzone.xlsx
python-dokumenty-2 -c "import openpyxl as o; print(round(o.load_workbook('policzone.xlsx', data_only=True).active['D4'].value, 2))"
# oczekiwane: wzory-bez-wartosci: Sheet
# oczekiwane: kod=1
# oczekiwane: przeliczono, błędów formuł: 0
# oczekiwane: 142.48
```

W pliku bez przeliczenia kontrola zgłasza błąd i kończy się kodem 1; po `przelicz` komórka z sumą ma wartość 142,48.

## 9. Pułapki

| Pułapka | Skutek | Obrona |
|---|---|---|
| formuły z openpyxl bez przeliczenia | puste wartości w pandas i czytnikach | `lo.py przelicz` |
| xlsxwriter bez `value` | LibreOffice pokazuje 0 | `value=` albo przeliczenie |
| polskie nazwy funkcji w kodzie | `#NAME?` | angielskie nazwy |
| przecinek jako separator w UNO | `#NAME?` | średnik |
| openpyxl load + save na pliku ze stylami warunkowymi | pasek danych o pełnym kolorze wraca jako gradient | edycja w UNO albo xlsxwriter od nowa |
| `load_workbook(data_only=True)` zapisany | formuły zamienione na wartości | nie zapisuj tego obiektu |
| liczby jako tekst | sortowanie leksykalne, brak sumowania | liczba jako liczba, format osobno |
| daty jako tekst | brak sortowania i filtrów dat | typ daty z formatem |
| scalone komórki w danych | filtr i sortowanie nie działają | scalaj tylko tytuł |
| CSV ze średnikiem otwarty bez filtra | kolumny pocięte na przecinku dziesiętnym | filtr importu `CSV:59,34,76,1,,1045` (`SKILL.md`) |
| zakres w wykresie sztywny | nowe wiersze poza wykresem | zakres z tabeli albo nazwa zakresu |
| ukryte arkusze i nazwy | wyciek danych poza organizację | kontrola przed wysyłką |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `libreoffice` · danaco-id-0413 · plik `references/arkusze-xlsx.md`
