---
skill: pdfcpu
danaco-id: danaco-id-0429
program: pdfcpu
plik: references/formularze-acroform.md
temat: "Formularze interaktywne AcroForm: pola, JSON, CSV, blokada, polskie znaki i ich pomiar"
---

# Formularze AcroForm w pdfcpu

Kiedy czytać ten plik: każde zadanie z polami interaktywnymi PDF: odczyt nazw, eksport danych, wypełnienie z JSON
albo CSV, seria dokumentów z jednego wzorca, blokada pól, usuwanie pól, a przede wszystkim wszystko, co ma polskie litery.

## 1. Podkomendy `pdfcpu form`

| Podkomenda | Efekt | Uwaga |
|---|---|---|
| `form list [--json] we.pdf` | tabela pól: strona, typ, `Id`, `Name`, `AltName`, wartość, opcje; kolumna `L` to blokada | nazwa (`Name`) jest stabilna, `Id` zależy od pliku |
| `form export we.pdf dane.json` | szablon JSON z polami i wartościami | podstawa każdego wypełnienia |
| `form fill we.pdf dane.json wy.pdf` | wpisuje wartości z JSON | pola wskazujesz przez `name` albo `id` |
| `form multifill [-m merge] we.pdf dane.(json\|csv) katalog` | seria dokumentów | katalog musi istnieć; `-m merge` daje jeden plik |
| `form lock we.pdf wy.pdf [pole…]` | pola tylko do odczytu (wszystkie albo wskazane) | to flaga, nie szyfrowanie |
| `form unlock` | odwrotność | |
| `form reset` | pola do wartości domyślnych | |
| `form remove we.pdf wy.pdf pole…` | usuwa pola (wartość i wygląd znikają razem z polem) | |

Pierwszy argument to wejście, ostatni wyjście; `--force` pozwala nadpisać wyjście.

## 2. Typy pól i ich wartości w JSON

Po `form export` struktura ma sekcje według typu pola. Wartości wpisujesz tak:

| Typ w JSON | Wartość | Przykład |
|---|---|---|
| `textfield` | tekst; `\n` w polach wielowierszowych | `{"name": "opis_zdarzenia", "value": "Linia 1\nLinia 2"}` |
| `checkbox` | `true` albo `false` | `{"name": "zgoda_kontakt", "value": true}` |
| `radiobuttongroup` | dokładnie jedna z opcji z listy `options` | `{"name": "rodzaj_pojazdu", "value": "dostawczy"}` |
| `combobox` | jedna z `options` (gdy `editable: false`) | `{"name": "miasto", "value": "Łódź"}` |
| `listbox` | wartości z `options` | |
| `datefield` | tekst w formacie pola | |

Można przyciąć wpis do `name` i `value`; reszta pól zostaje bez zmian. Struktura pliku do `fill` to
`{"forms": [{"textfield": [...], "checkbox": [...], ...}]}`; wzorzec w `assets/formularz-szkoda-dane.json`.

Seria z JSON: dopisz kolejne obiekty w tablicy `forms` (każdy to jeden dokument). Seria z CSV: pierwszy wiersz to
nazwy pól, każdy następny to jeden dokument; separator przecinek, kodowanie UTF-8:

```csv
imie_nazwisko,numer_polisy,miasto,zgoda_kontakt
Zażółć Gęślą,PL/1,Łódź,true
Łukasz Żółć,PL/2,Gdańsk,false
```

Wynik `-m merge`: jeden plik, w którym pola kolejnych instancji mają przedrostek numeru (`6.imie_nazwisko`).
Dalszą obróbkę danych tego pliku prowadź po `form list`, a nie po równości nazw.

## 3. Polskie znaki w polach: co zmierzono

Pomiar 10.10.2026 na formularzu z `pdfcpu create` (font pola Roboto-Regular, ten sam plik wypełniony wartością
„Zażółć Gęślą-Jaźń”):

| Co sprawdzono | Wynik |
|---|---|
| wartość pola po `form fill` (`/V`, odczyt `pypdf` i `form list`) | pełna, poprawna: „Zażółć Gęślą-Jaźń” |
| strumień wyglądu pola (`/AP`) | bajty UTF-8 przy czcionce `WinAnsiEncoding` (w tym kodowaniu nie ma ą, ę, ł, ś, ż, ź, ć, ń) |
| zrzut `mutool draw` i `pdftoppm` | zamiast tekstu jeden znak zastępczy albo ucięte litery; `poppler` zgłasza `couldn't find a font for character U+0141` |
| zamiana czcionki pola na Helvetica | ten sam wynik: kodowanie jest ograniczeniem, nie krojem |

Wniosek: **dane w formularzu są poprawne, ale wygląd pola z polskimi literami zależy od czytnika.** Czytniki,
które same przerysowują pola (część przeglądarek i Acrobat), mogą pokazać tekst dobrze; zrzut i wydruk z innych — nie.
Nie ufaj więc kodowi 0 ani „filling…” i nie oddawaj klientowi wypełnionego formularza z polskimi imionami bez
sprawdzenia zrzutu.

### Rozwiązanie: wypalenie

`scripts/wypal-formularz.py wypelniony.pdf stala.pdf` czyta wartości z pól (`pypdf`), usuwa wszystkie pola
(`form remove`) i wypisuje wartości jako zwykły tekst fontem Roboto-Regular w miejscu pola (`stamp add`, zawijanie wierszy
według szerokości pola). Znacznik X trafia przy zaznaczonym polu wyboru i wybranej opcji. Wynik:

- wygląda tak samo w każdym czytniku, na zrzucie i na wydruku,
- ma wyszukiwalny tekst z polskimi znakami (`mutool draw -F txt`),
- nie ma pól, więc nie da się go już wypełnić ani wyeksportować (dane zostają w pliku wypełnionym).

Zasada dwóch plików: **wypełniony.pdf** (pola, dane, edytowalny) zostaje w katalogu projektu, **stala.pdf** idzie do
odbiorcy. Jeśli odbiorca ma dalej edytować, oddajesz wypełniony.pdf i opisujesz, że wygląd pól zależy od czytnika.

Ograniczenia skryptu: nie rysuje ramek (wzorzec ma własne podkreślenia), jedno kolor tekstu, wartości dłuższe niż pole są
zawijane, a nie skracane (sprawdź, czy tekst nie wchodzi na kolejne pole).

## 4. Nowy formularz

`scripts/buduj-formularz.py opis.json wynik.pdf` składa formularz A4 z listy pól (`tekst`, `wielowiersz`, `lista`,
`wybor`, `zgoda`): tytuł, etykiety, podkreślenia, pola z nazwami i opisami (`AltName`). Używaj go do prób, do własnych
dokumentów i jako przykładu współrzędnych `pdfcpu create`:

- w `create` pola mają `anchor: "bl"` oraz `dx` i `dy` od lewego dolnego rogu strony; samo `position` bywa
  ignorowane (wszystkie pola lądują w rogu),
- pole wyboru i przyciski radiowe wymagają `width`, a przyciski także etykiety (`buttons.label.value` i `width`),
- obramowanie `border.width` jest liczbą całkowitą (0,75 to błąd),
- `create` nie rysuje pustego pola tekstowego (zrzut pokazuje pustą stronę), dlatego wzorzec stawia podkreślenia.

Formularz klienta (cudzy plik) zawsze zaczynasz od `form list`; nie zakładaj, że nazwy pól są czytelne (`Text1`, `Field_17`).

## 5. Blokada i ochrona

| Cel | Środek |
|---|---|
| uniemożliwić zmianę pól w zwykłym czytniku | `form lock` |
| uniemożliwić zmianę treści dokumentu | wypalenie (usunięcie pól) plus hasło właściciela z `--perm print` |
| uniemożliwić odczyt bez hasła | `encrypt --upw` (hasło użytkownika) |
| podpis cyfrowy po wypełnieniu | podpisz po wszystkich zmianach (`pdfcpu` i `qpdf` unieważniają podpis) |

`form lock` zmienia flagi pól; program, który ignoruje flagi, nadal je zmieni. Poufnych danych nie chroń samą blokadą.

## 6. Spłaszczanie innym narzędziem

`mutool bake` na formularzu zapisanym przez `pdfcpu` zgłosił w próbie z 10.10.2026 błąd `cannot find object in xref`,
`qpdf --generate-appearances` nie poprawił wyglądu polskich liter, a `pdftk flatten` na pliku z `pdfcpu` zgubił wartości pól tekstowych (zrzut: puste pola i znak zastępczy). Formularze zbudowane innym narzędziem (pdftk, LibreOffice) mogą się zachowywać inaczej: zawsze sprawdź zrzut; wypełnianie z zachowaniem polskich liter w takich plikach opisuje paczka `pdftk` (skrypt `wypelnij-formularz.py`). Do dokumentów z polskimi znakami używaj
`wypal-formularz.py`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pdfcpu` · danaco-id-0429 · plik `references/formularze-acroform.md`
