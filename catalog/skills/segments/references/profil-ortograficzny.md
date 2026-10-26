---
skill: segments
danaco-id: danaco-id-0452
program: segments
plik: references/profil-ortograficzny.md
temat: "Profil ortograficzny TSV dla segments: kolumna Grapheme, kolumny docelowe, dwuznaki sz i cz, znaki spoza profilu, przykłady zmierzone"
---

# Profil ortograficzny TSV dla segments

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy dzielisz polski tekst na dwuznaki (sz, cz) zamiast na pojedyncze litery, budujesz własny
słownik grafem na fonemy, widzisz w wyniku znak zastępczy albo nie wiesz, jak ma wyglądać plik profilu.

## Spis treści

1. Czym jest profil
2. Budowa pliku
3. Wybór kolumny docelowej
4. Przykład pełny
5. Przykład częściowy i znaki spoza profilu
6. Brak profilu
7. Zasady budowy profilu
8. Typowe błędy

## 1. Czym jest profil

Profil ortograficzny to plik TSV (kolumny rozdzielone znakiem tabulacji), który mówi poleceniu `segments`, jakie
ciągi znaków są jedną grafemą i na jaki symbol je zamienić. Bez profilu każdy znak Unicode jest osobną jednostką,
więc `szczaw` daje `s z c z a w`. Z profilem zawierającym `sz` i `cz` te dwuznaki zostają złożone w całość.

## 2. Budowa pliku

| Element | Wymaganie |
|---|---|
| separator | tabulator, nie spacje |
| pierwszy wiersz | nagłówek z kolumną `Grapheme` |
| kolumna `Grapheme` | grafema, czyli ciąg znaków traktowany jako jedna jednostka |
| kolumny docelowe | dowolna liczba, na przykład `IPA`; nazwa kolumny jest wartością opcji `--mapping` |
| kolejne wiersze | po jednej grafemie na wiersz |

Skrypt paczki `scripts/utworz-profil.sh` tworzy próbny profil z kolumnami `Grapheme` i `IPA`.

## 3. Wybór kolumny docelowej

Opcja `--mapping NAZWA` wskazuje kolumnę, której wartości zastępują grafemy. Kolumna musi istnieć w profilu. Opcja
`--profile PLIK` wskazuje sam plik profilu. Obie opcje stoją przed podpoleceniem `tokenize`.

## 4. Przykład pełny

Profil z grafemami `sz`, `cz`, `a`, `w` i kolumną `IPA`:

```
Grapheme	IPA
sz	ʂ
cz	tʂ
a	a
w	v
```

Wywołanie `echo 'szczaw' | segments --profile profil.tsv --mapping IPA tokenize` zwraca `ʂ tʂ a v`: dwuznaki zostały
złożone, a każda grafema zamieniona na symbol z kolumny `IPA`.

## 5. Przykład częściowy i znaki spoza profilu

Profil zawierający tylko `sz` i `cz` (w innej notacji, na przykład `ʃ` i `tʃ`) daje dla `szczaw` wynik `ʃ tʃ`, a po nim
dwa znaki zastępcze, bo grafemy `a` i `w` nie występują w profilu. Znaków spoza profilu polecenie nie zamienia na
symbole, tylko oznacza jako nieznane. Dlatego profil trzeba uzupełnić o wszystkie grafemy, które mogą wystąpić w
tekście.

## 6. Brak profilu

Bez opcji `--profile` polecenie dzieli tekst tylko na grafemy Unicode. Dwuznaki `sz`, `cz` rozpozna dopiero z
profilu. Do prostego policzenia znaków lub podziału na litery profil nie jest potrzebny.

## 7. Zasady budowy profilu

1. Profil zapisuj w UTF-8, z tabulatorami między kolumnami.
2. Pierwszy wiersz ma nagłówek z kolumną `Grapheme`.
3. Dodaj wszystkie dwuznaki i pojedyncze litery, które wystąpią w tekście.
4. Nazwy kolumn docelowych wybierz opisowe i używaj ich w `--mapping`.
5. Sprawdź profil na krótkim słowie przed użyciem na dużym tekście.
6. Profil trzymaj w katalogu projektu, nie w katalogu środowiska głosu.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| znaki zastępcze w wyniku | grafem brak w profilu | uzupełnij profil |
| dwuznaki nierozpoznane | brak `--profile` lub brak grafemy | dodaj wiersze `sz`, `cz` |
| błąd kolumny | `--mapping` wskazuje nieistniejącą kolumnę | sprawdź nagłówek profilu |
| profil nie działa | spacje zamiast tabulatorów | zapisz tabulatory |
| zły wynik dla słów z `ó`, `ż` | brak grafem w profilu | dodaj brakujące litery |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `segments` · danaco-id-0452 · plik `references/profil-ortograficzny.md`
