---
skill: joern-parse
danaco-id: danaco-id-0067
program: joern-parse
plik: references/duze-repozytoria.md
temat: "Budowa grafu CPG dla dużych repozytoriów: wybór katalogów, czas, pamięć, kolejkowanie, nazwy plików, porządek"
---

# Duże repozytoria w joern-parse

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy budujesz graf CPG dla większego repozytorium, gdy `joern-parse` trwa zbyt
długo albo kończy się brakiem pamięci, albo gdy planujesz jedną budowę grafu i wiele
zapytań na nim.

## Spis treści

1. Zasada: tylko potrzebne katalogi
2. Czas i pamięć
3. Jednorazowa budowa, wiele zapytań
4. Kolejkowanie na serwerze współdzielonym
5. Przestrzenie nazw
6. Nazwy i miejsce plików wynikowych
7. Sprawdzenie, że graf jest poprawny
8. Porządek po pracy

## 1. Zasada: tylko potrzebne katalogi

Czas i pamięć rosną szybko z rozmiarem źródeł. Nie podawaj korzenia całego repozytorium, jeśli
analiza dotyczy jednego modułu. Wskaż katalog modułu albo katalogi, które zawierają kod do
zbadania. Pomiń kod zewnętrzny wbudowany w repozytorium (zależności, biblioteki dołączone w
źródłach), testy, jeśli nie są przedmiotem analizy, oraz pliki wygenerowane.

## 2. Czas i pamięć

- Narzut startowy JVM to kilkanaście sekund, niezależnie od rozmiaru kodu. Budowa grafu dla
  jednoplikowego przykładu dodaje kolejne sekundy.
- Konsola `joern` potrzebuje kilku GB pamięci RAM na duże projekty; budowa grafu dla dużych
  repozytoriów jest podobnie wymagająca.
- Dla pierwszej próby na nowym repozytorium zbuduj graf z jednego katalogu, zmierz czas i dopiero
  potem rozszerzaj zakres.
- Pamiętaj o limicie czasu (`timeout`), żeby nie zostawić zawieszonego procesu JVM.

## 3. Jednorazowa budowa, wiele zapytań

`joern-parse` ma sens, gdy graf powstaje raz, a zapytań jest wiele (skill `joern`) albo gdy
graf trzeba zbudować w skrypcie lub CI bez interaktywnej powłoki. Przebieg:

1. `joern-parse katalog -o cpg-projekt.bin` w katalogu projektu lub w `$TMPDIR`.
2. Sprawdzenie, że plik powstał (`test -s`).
3. Zapytania: konsola `joern`, skrypty `.sc`, serwer REST.
4. Ponowna budowa dopiero po zmianie źródeł.

## 4. Kolejkowanie na serwerze współdzielonym

Budowa grafu dużego repozytorium to ciężki proces JVM. Uruchamiaj go w kolejce, z niskim
priorytetem i limitem czasu:

```
flock "$TMPDIR/joern-parse.blokada" nice -n 19 ionice -c3 timeout 3600 \
  joern-parse katalog -o cpg-projekt.bin < /dev/null
```

`flock` ustawia kolejkę, `nice` i `ionice` obniżają priorytet, `timeout` kończy zawieszony
proces. Dla małych przykładów (jeden plik) wystarczy zwykłe uruchomienie.

## 5. Przestrzenie nazw

Opcja `--namespaces` ogranicza graf do wskazanych przestrzeni nazw (lista rozdzielona
przecinkami). Użyj jej, gdy chcesz zawęzić graf w obrębie jednego katalogu źródeł. Opcja nie
została sprawdzona na serwerze w tej paczce, więc po jej użyciu porównaj rozmiar grafu i liczbę
metod z grafem bez ograniczenia.

## 6. Nazwy i miejsce plików wynikowych

| Zasada | Powód |
|---|---|
| Plik nazwij od projektu: `cpg-projekt.bin` | wiele grafów w jednym katalogu się nie nadpisuje |
| Bez opcji `-o` plik to `cpg.bin` w katalogu bieżącym | domyślna nazwa łatwo nadpisuje poprzedni graf |
| Zapisuj w katalogu projektu lub w `$TMPDIR` | katalog domowy konta jest zamknięty do zapisu |
| Nie zapisuj w `/danaco-nexus/danaco-programs` | szafka z programami tylko do odczytu |

## 7. Sprawdzenie, że graf jest poprawny

1. Komunikat końcowy `Successfully wrote graph to: ...`.
2. Plik istnieje i nie jest pusty. Przykład: kilkuwierszowy program daje plik rzędu 70 kB.
3. Graf otwiera się w konsoli: `joern cpg-projekt.bin` (praca interaktywna człowieka).
4. Zapytanie kontrolne w skrypcie `.sc` zwraca znane funkcje z kodu (skill `joern`).

Graf znacznie mniejszy od oczekiwanego oznacza zwykle, że frontend nie rozpoznał plików
(`references/frontendy-i-jezyki.md`).

## 8. Porządek po pracy

1. Pliki `cpg-*.bin`, które nie będą już potrzebne, usuń przez `rm` (trafiają do kosza).
2. Nie zostawiaj grafów w katalogach projektu, jeśli nie są częścią wyniku.
3. Zatrzymaj procesy JVM, które zostały po przerwanej budowie (po PID, nie przez `pkill -f`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `joern-parse` · danaco-id-0067 · plik `references/duze-repozytoria.md`
