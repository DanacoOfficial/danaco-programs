---
skill: uniq
danaco-id: danaco-id-0230
program: uniq
plik: references/wzorce-potokow-i-weryfikacja.md
temat: "Potoki z uniq: top N z logu, różnica list, pipefail i SIGPIPE, pliki CRLF, CSV z cudzysłowami, weryfikacja deduplikacji"
---

# Wzorce potoków z `uniq` i weryfikacja

**Kiedy czytać ten plik.** Sięgnij po niego, gdy budujesz raport „top N”, porównujesz dwie listy, piszesz skrypt z potokiem, który nie może gubić błędów, albo sprawdzasz, czy deduplikacja nie zgubiła rekordów. Fakty sprawdzono 01.10.2026.

## Wzorzec: ranking najczęstszych wartości

```
set -o pipefail
LC_ALL=C cut -d' ' -f1 access.log | LC_ALL=C sort | uniq -c | LC_ALL=C sort -k1,1nr | head -10
```

Kroki:

1. wycięcie pola;
2. sortowanie, wymagane przez `uniq`;
3. zliczenie wystąpień przez `uniq -c`;
4. sortowanie malejąco po liczbie (`-k1,1nr`);
5. dziesięć pierwszych wierszy.

Kontrola: suma kolumny liczników równa się liczbie wierszy wejścia (`wc -l access.log`).

## Wzorzec: różnica dwóch list

```
LC_ALL=C sort -u stare.txt > s
LC_ALL=C sort -u nowe.txt > n
LC_ALL=C comm -13 s n > doszlo.txt
LC_ALL=C comm -23 s n > zniknelo.txt
```

Kontrola: liczba wierszy `n` równa się liczbie wierszy `s` minus `zniknelo.txt` plus `doszlo.txt`.

Do usunięcia powtórzeń z listy zwykle wystarczy `sort -u`. Przewagą `uniq` są opcje `-c`, `-d` i `-u`, których `sort -u` nie ma.

## `pipefail` i SIGPIPE

- Bez `pipefail` kod wyjścia potoku to kod ostatniego polecenia, więc błąd `sort` lub skryptu na początku potoku znika.
- Z `pipefail` pojawia się inny efekt: `seq 1 1000000 | head -1` kończy się kodem 141 (SIGPIPE: `head` zamknął wejście, producent dostał sygnał).
- W skryptach używaj `set -euo pipefail`.
- Tam, gdzie celowo ucinasz strumień, zaakceptuj 141 jawnie (`|| [ $? -eq 141 ]`) albo ogranicz producenta.

## Pliki z Windows (CRLF)

- Objaw: identyczne z wyglądu wiersze nie są scalane.
- Diagnoza: `cat -A plik.txt | head -3` pokazuje `linia1^M$`.
- Naprawa: `tr -d '\r' < plik.txt > plik.unix`, potem `sort` i `uniq`.
- Kodowanie sprawdzi `file plik.txt`; polskie znaki z Windows-1250 zamieni `iconv -f cp1250 -t utf-8`.
- Porównanie plików niezależne od końców wierszy: `diff -q --strip-trailing-cr a.txt b.txt`.

## CSV to nie tekst rozdzielany przecinkami

- Wiersz `"Kowalski, Jan",Kraków,1200.50` rozcina `cut -d, -f2` na ` Jan"`.
- Dla CSV z cudzysłowami użyj `duckdb`, `mlr` albo `qsv`.
- Zliczenie wartości kolumny: `qsv frequency` albo `duckdb` z `GROUP BY`.
- `cut` i `sort -t` stosuj tylko do TSV i prostych formatów bez cytowania.

## Weryfikacja deduplikacji

1. Policz wiersze przed i po: `wc -l wejscie wynik`.
2. Przy `uniq -c` suma liczników musi równać się liczbie wierszy wejścia.
3. Przy `-d` i `-u` suma unikalnych grup z `-d` i `-u` musi równać się liczbie grup z `uniq` bez opcji.
4. Obejrzyj próbkę: `shuf -n 20` pokazuje losowe wiersze do ręcznego przeglądu.
5. W skryptach sprawdzaj kod wyjścia całego potoku (`pipefail`).

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `uniq -c` zwraca te same wartości wiele razy | nieposortowane wejście | `sort` przed `uniq` |
| `uniq -i` nie scala `B` i `b` | sortowanie w locale bajtowym rozdziela je | wspólne locale albo `sort -f` z `gnusort` |
| skrypt „przechodzi”, choć krok w środku padł | brak `pipefail` | `set -o pipefail` |
| kod 141 | SIGPIPE przy `| head` z `pipefail` | zaakceptuj jawnie |
| `^M` na końcach linii | pliki CRLF | `tr -d '\r'` |
| polskie litery zamienione na śmieci | `tr` na znakach nie-ASCII | `sed 's/.*/\U&/'` lub `iconv` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `uniq` · danaco-id-0230 · plik `references/wzorce-potokow-i-weryfikacja.md`
