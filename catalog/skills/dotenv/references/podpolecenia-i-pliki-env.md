---
skill: dotenv
danaco-id: danaco-id-0694
program: dotenv
plik: references/podpolecenia-i-pliki-env.md
temat: "Podpolecenia dotenv (list, get, set, unset, run), opcja -f przed podpoleceniem, zapis wartości w apostrofach, przykłady na wartościach próbnych"
---

# Podpolecenia dotenv i pliki .env

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy musisz odczytać, dopisać, zmienić lub usunąć wpis w pliku `.env`, uruchomić program ze
zmiennymi z tego pliku albo wskazać inny plik niż domyślny `.env`.

## Spis treści

1. Czym jest dotenv
2. Wybór pliku opcją -f
3. Podpolecenia
4. Format zapisu wartości
5. Przykład od początku do końca
6. Kod wyjścia i błędy
7. Typowe błędy

## 1. Czym jest dotenv

Polecenie `dotenv` (python-dotenv 1.2.3, środowisko `narzedzia`) czyta i zmienia pliki `.env` oraz uruchamia
program ze zmiennymi z takiego pliku. Nie ma własnego parsera po stronie użytkownika: parsowanie wykonuje
biblioteka python-dotenv. Dział katalogu: kod.

## 2. Wybór pliku opcją -f

Domyślnie polecenie czyta plik `.env` z bieżącego katalogu. Inny plik wskazuje opcja `-f`, która musi stać przed
podpoleceniem:

```
dotenv -f .env.produkcja list
dotenv -f .env.produkcja run python3 app.py
```

Zapis `dotenv list -f plik` jest błędny: opcja po podpoleceniu nie jest rozpoznawana tak jak przed nim. Do próby
działania bez żadnych danych służy `dotenv -f /dev/null list`.

## 3. Podpolecenia

| Podpolecenie | Działanie | Uwaga |
|---|---|---|
| `list` | wypisuje wpisy pliku | wypisuje także wartości |
| `get KLUCZ` | wypisuje wartość jednego klucza | wartość trafia na ekran |
| `set KLUCZ WARTOŚĆ` | dopisuje albo zmienia wpis | wartość zapisywana w apostrofach |
| `unset KLUCZ` | usuwa wpis | plik pozostaje |
| `run POLECENIE ...` | uruchamia polecenie ze zmiennymi z pliku | domyślnie nadpisuje środowisko |

Podpolecenia `list` i `get` wypisują wartości, więc przy plikach z sekretami nie używaj ich tam, gdzie wynik
trafia do logu, zrzutu ekranu albo rozmowy. Do kontroli obecności klucza bez wartości służy skrypt
`scripts/klucze-env.sh`, który wypisuje wyłącznie nazwy.

## 4. Format zapisu wartości

Podpolecenie `set` zapisuje wartość w apostrofach. Po wywołaniu `dotenv -f .env.t set NOWA_ZMIENNA wartosc123` w pliku
pojawia się wiersz `NOWA_ZMIENNA='wartosc123'`. Apostrofy nie są częścią wartości: przy odczycie biblioteka je
zdejmuje, więc program uruchomiony przez `run` dostaje samą wartość.

Plik może zawierać komentarze (wiersze zaczynające się od `#`) i puste wiersze; skrypty paczki je pomijają.

## 5. Przykład od początku do końca

```
printf "A=1\n" > .env.t
dotenv -f .env.t set B 2
dotenv -f .env.t run sh -c 'echo $A$B'
```

Trzecie polecenie wypisuje `12`: zmienna `A` pochodzi z pliku założonego ręcznie, zmienna `B` z podpolecenia `set`.
To zachowanie jest zmierzone na serwerze danaco-nexus.

## 6. Kod wyjścia i błędy

Brak podpolecenia albo błędna składnia kończy się komunikatem pomocy i niezerowym kodem wyjścia. Podpolecenie `run`
przekazuje do skryptu kod wyjścia uruchamianego programu. W skryptach powłoki zawsze sprawdzaj kod wyjścia całego
potoku (`set -o pipefail`).

## 7. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| polecenie czyta zły plik | brak `-f` | dodaj `-f PLIK` przed podpoleceniem |
| `-f` nie działa | opcja po podpoleceniu | przenieś `-f` przed podpolecenie |
| wartość pojawiła się w logu | użyto `list` lub `get` | odczytuj same nazwy skryptem paczki |
| zmienna w programie ma inną wartość | `run` nadpisuje środowisko | `--no-override`, zob. plik o nadpisywaniu |
| plik z apostrofami w wartości | `set` otacza wartość apostrofami | sprawdź plik po zapisie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dotenv` · danaco-id-0694 · plik `references/podpolecenia-i-pliki-env.md`
