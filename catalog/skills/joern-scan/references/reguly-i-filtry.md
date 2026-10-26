---
skill: joern-scan
danaco-id: danaco-id-0068
program: joern-scan
plik: references/reguly-i-filtry.md
temat: "Reguły joern-scan: lista 58 reguł, filtry --names i --tags, zestaw domyślny, strategia pełnego skanu"
---

# Reguły i filtry joern-scan

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy domyślny skan nic nie zgłasza, a podejrzewasz błąd, gdy chcesz
uruchomić konkretną regułę, gdy układasz plan skanu krytycznych wzorców albo gdy porównujesz
wyniki z różnymi filtrami.

## Spis treści

1. Jak działa wybór reguł
2. Lista reguł
3. Filtr --names
4. Filtr --tags
5. Zestaw domyślny a wszystkie reguły
6. Strategia pełnego skanu
7. Skrypt skan-regul.sh

## 1. Jak działa wybór reguł

`joern-scan` buduje graf CPG z podanego katalogu i uruchamia na nim reguły (zapytania). Bez
filtrów uruchamia zestaw domyślny. Filtry zawężają skan: `--names` do reguł o danej nazwie,
`--tags` do reguł z danym tagiem. Pierwsze uruchomienie pobiera zapytania przez sieć.

## 2. Lista reguł

```
joern-scan --list-query-names
```

Polecenie wypisuje wszystkie dostępne reguły: w Joern 4.0.640 jest ich 58. Początek listy:

```
Spring-Expression-Language-Injection
broadcast-to-file-write
call-to-exec
call-to-gets
call-to-scanf
call-to-strcat
call-to-strcpy
constant-array-access-no-check
external-storage-to-dex-classloader
file-operation-race
format-controlled-printf
...
```

Rozkład: zdecydowanie przeważają wzorce C/C++ (`call-to-strcpy`, `call-to-gets`,
`format-controlled-printf`), kilka jest specyficznych dla Androida
(`external-storage-to-dex-classloader`), jedna dotyczy Springa i Javy
(`Spring-Expression-Language-Injection`). Pełną aktualną listę bierz z polecenia, nie z pamięci.

## 3. Filtr --names

```
joern-scan --language c --names call-to-strcpy kod_c
```

Wynik dla `assets/podatny.c`:

```
Result: 4.0 : Dangerous functions `strcpy` or `strncpy` used: podatny.c:5:kopiuj
```

`--names` pozwala wycelować w jedną regułę. To właśnie ten filtr znalazł przepełnienie bufora w
linii 5, którego domyślny skan nie zgłosił. Wartość filtra to nazwa reguły z listy
(`--list-query-names`); wzorzec pasujący do nazwy też jest akceptowany.

## 4. Filtr --tags

```
joern-scan --language c --tags default kod_c
```

Wynik `--tags default` dla `assets/podatny.c` jest identyczny z brakiem filtra:

```
Result: 3.0 : Unchecked read/recv/malloc: podatny.c:11:main
```

Wniosek: zestaw uruchamiany domyślnie odpowiada tagowi `default` i nie obejmuje wszystkich 58
zarejestrowanych reguł. Dlatego `call-to-strcpy` trzeba było uruchomić jawnie.

## 5. Zestaw domyślny a wszystkie reguły

| Uruchomienie | Wynik dla `podatny.c` |
|---|---|
| `joern-scan --language c kod_c` | jedno zgłoszenie: `malloc` bez kontroli wyniku, waga 3.0, linia 11 |
| `joern-scan --language c --tags default kod_c` | to samo |
| `joern-scan --language c --names call-to-strcpy kod_c` | `strcpy`, waga 4.0, linia 5 |

Plik zawiera także podwójne `free(p)` w liniach 12 i 13; żadne z sprawdzonych uruchomień go nie
zgłosiło. Brak zgłoszenia nie jest dowodem braku błędu.

## 6. Strategia pełnego skanu

1. Pobierz listę reguł: `joern-scan --list-query-names`.
2. Wybierz z niej reguły istotne dla języka i dla wzorców, które cię interesują.
3. Uruchom zestaw domyślny (jedno wywołanie) jako szybką kontrolę.
4. Uruchom jawnie wybrane reguły przez `--names`, osobno dla każdej.
5. Dla wzorców, których żadna reguła nie pokrywa, napisz własne zapytanie w skillu `joern`.
6. Porównaj wyniki z niezależnym narzędziem (`semgrep`, `codeql`, a dla Javy `spotbugs`).
7. W raporcie wymień uruchomione reguły i te pominięte.

## 7. Skrypt skan-regul.sh

```
bash $SKILL_DIR/scripts/skan-regul.sh c kod_c call-to-strcpy call-to-gets
```

Skrypt uruchamia `joern-scan --names` osobno dla każdej podanej reguły i wypisuje tylko wiersze
`Result:`. Dla reguły bez zgłoszeń wypisuje `brak zgłoszeń`. Każde wywołanie korzysta z
zapisanego grafu w `workspace/`, więc kolejne reguły są szybsze od pierwszej (o pamięci
podręcznej: `references/wyniki-i-workspace.md`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `joern-scan` · danaco-id-0068 · plik `references/reguly-i-filtry.md`
