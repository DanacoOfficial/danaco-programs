---
skill: zbarimg
danaco-id: danaco-id-0474
program: zbarimg
plik: references/odczyt-kodow.md
temat: "Odczyt kodów z obrazów zbarimg: opcje raw quiet xml, format wyniku, kody wyjścia, obsługiwane symbolik, wiele kodów na obrazie, PDF przez pdftoppm"
---

# Odczyt kodów z obrazów programem zbarimg

## Kiedy czytać ten plik

Czytaj go, gdy odczytujesz treść kodu QR, EAN, UPC, Code 128 lub Code 39 z pliku obrazu, gdy potrzebujesz wyniku w postaci surowej albo z typem kodu, gdy
na obrazie jest kilka kodów, gdy kod jest w PDF-ie albo gdy wynik odczytu ma być kontrolą w skrypcie. Diagnostykę nieudanych odczytów i integracje opisuje
`references/diagnostyka-i-integracje.md`.

## Składnia i opcje

```
zbarimg [OPCJE] OBRAZ [OBRAZ...]
```

| Opcja | Działanie |
|---|---|
| `--raw` | wypisuje samą treść kodu, bez typu symboliki |
| `-q` | tryb cichy: bez podsumowania i komunikatów o liczbie kodów |
| `--xml` | wynik jako XML |
| `--version` | wypisuje wersję programu (ZBar 0.23) |

Nakładka programu na serwerze dodaje opcję `--nodbus`, więc wywołanie nie próbuje łączyć się z magistralą sesji. Opcji spoza tej tabeli nie dopisuj z pamięci;
sprawdź je w pomocy programu. Polecenie `zbarcam` (odczyt z kamery) jest aliasem z tej samej rodziny i na serwerze bez kamery nie ma zastosowania.

## Format wyniku

Bez `--raw` każdy wiersz wyniku jest poprzedzony typem kodu, na przykład `QR-Code:https://danaco-group.pl/oferta`. Typ pozwala odróżnić QR od kodu kreskowego,
ale w skryptach porównujących treść używaj `--raw`, bo wtedy wynik to dokładnie zakodowany tekst. Bez `-q` program dopisuje do wyniku podsumowanie z liczbą
zeskanowanych kodów, co psuje porównanie, więc w skryptach zawsze łącz `--raw` z `-q`.

## Kody wyjścia

| Kod | Znaczenie |
|---|---|
| 0 | odczytano co najmniej jeden kod |
| 4 | na obrazie nie znaleziono żadnego kodu |

Kod 4 nie oznacza awarii programu, tylko brak odczytu: obraz bez kodu, kod uszkodzony, kod odwrócony (jasny na ciemnym) albo symbolika, której program nie czyta.
Dzięki temu `zbarimg` nadaje się na kontrolę: skrypt kończy się błędem, gdy kod nie odczytuje się zgodnie z oczekiwaniem.

## Obsługiwane symboliki

Program czyta kody QR, kody EAN i UPC, Code 128 i Code 39. Nie czyta Micro QR ani kodów odwróconych. Kodów DataMatrix i PDF417 nie zakładaj jako obsługiwanych:
sprawdź na próbce, a w razie potrzeby użyj biblioteki zxing-cpp z `python-formaty`.

## Wiele kodów na jednym obrazie

Program zwraca wszystkie znalezione kody, po jednym wierszu na kod. Pozwala to sprawdzić arkusz z kilkoma kodami w jednym przebiegu:

```bash
magick a.png b.png +append dwa.png
zbarimg --raw -q dwa.png
```

Liczba wierszy wyniku odpowiada liczbie odczytanych kodów. Gdy odczytano mniej kodów, niż jest na obrazie, sprawdź kontrast, rozdzielczość i margines
wokół brakującego kodu.

## Wiele plików w jednym wywołaniu

Program przyjmuje kilka obrazów naraz. Wynik nie wskazuje wtedy pliku źródłowego, więc do odczytu wsadowego z przypisaniem treści do pliku użyj skryptu
`scripts/odczytaj-kody.sh`, który wypisuje wiersz `plik: treść` dla każdego kodu i kończy się błędem, gdy któryś obraz nie dał odczytu.

## Kody w PDF-ie

Program czyta tylko obrazy. Dla PDF-a wyrenderuj strony do PNG, a dopiero potem je odczytaj:

```bash
pdftoppm -r 300 -png dokument.pdf strona
zbarimg --raw -q strona-*.png
```

Rozdzielczość 300 DPI daje kodom zwykle wystarczającą ostrość. Dla małych kodów lub skanów niskiej jakości podnieś rozdzielczość renderowania.

## Dane wejściowe do prób

Do wytworzenia obrazów próbnych użyj generatorów: `qrencode` dla QR, `zint` dla kodów kreskowych, `magick` do kompozycji i skalowania. Odczyt własnoręcznie
wygenerowanego kodu jest najprostszym testem poprawności zarówno kodu, jak i środowiska.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zbarimg` · danaco-id-0474 · plik `references/odczyt-kodow.md`
