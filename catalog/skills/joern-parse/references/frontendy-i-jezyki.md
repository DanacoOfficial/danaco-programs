---
skill: joern-parse
danaco-id: danaco-id-0067
program: joern-parse
plik: references/frontendy-i-jezyki.md
temat: "Frontendy joern-parse: lista języków, wartości --language, zgadywanie po rozszerzeniach, mieszane projekty"
---

# Frontendy i języki w joern-parse

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy budujesz graf CPG dla kodu w innym języku niż C, gdy projekt miesza kilka
języków, gdy `joern-parse` wybrał nie ten frontend, co trzeba, albo gdy szukasz właściwej
wartości opcji `--language`.

## Spis treści

1. Skąd wziąć listę języków
2. Wartości sprawdzone na serwerze
3. Przypisanie wpisów do języków
4. Jak joern-parse wybiera frontend
5. Mieszane projekty
6. Binaria i kod pośredni
7. Typowe błędy

## 1. Skąd wziąć listę języków

```
joern-parse --list-languages
```

Polecenie wypisuje listę obsługiwanych frontendów (wielkość liter nie ma znaczenia). Jest to
jednocześnie szybkie sprawdzenie, że `joern-parse` działa, bo nie buduje żadnego grafu.
Aktualną listę zawsze bierz z tego polecenia, a nie z pamięci.

## 2. Wartości sprawdzone na serwerze

Lista z `--list-languages` (Joern 4.0.640) ma 18 wpisów:

```
swiftsrc, csharpsrc, golang, csharp, java, pythonsrc, php, rubysrc, c,
kotlin, javascript, python, rust, jssrc, abap, ghidra, llvm, newc
```

Niektóre wpisy to warianty tego samego języka z innym frontendem, na przykład `python` i
`pythonsrc` albo `csharp` i `csharpsrc`.

## 3. Przypisanie wpisów do języków

| Wpis | Język lub rodzaj wejścia |
|---|---|
| `c`, `newc` | C i C++ |
| `java` | Java |
| `kotlin` | Kotlin |
| `javascript`, `jssrc` | JavaScript i TypeScript |
| `python`, `pythonsrc` | Python |
| `golang` | Go |
| `php` | PHP |
| `csharp`, `csharpsrc` | C# |
| `rubysrc` | Ruby |
| `swiftsrc` | Swift |
| `rust` | Rust |
| `llvm` | kod pośredni LLVM |
| `ghidra` | binaria przez Ghidrę |
| `abap` | ABAP |

Zasada: nie zgaduj, który wariant jest właściwy. Gdy `joern-parse` bez `--language` zbuduje
poprawny graf, zostaw wybór automatyczny. Gdy wynik jest pusty albo niepełny, spróbuj drugiego
wariantu i porównaj liczbę metod w grafie.

## 4. Jak joern-parse wybiera frontend

Bez opcji `--language` frontend jest wybierany po rozszerzeniach plików w podanym katalogu.
Dla katalogu z samymi plikami `.c` i `.h` to wystarcza. Przykład z rejestru programów, gdzie
język wymuszono: `joern-parse src/ --language pythonsrc -o cpg.bin`.

## 5. Mieszane projekty

Projekt z kilkoma językami (na przykład część w Pythonie i część w JavaScripcie) ma jeden
frontend na jedno wywołanie. Postępowanie:

1. Ustal katalogi poszczególnych języków.
2. Zbuduj osobny graf dla każdego: `joern-parse katalog-py --language pythonsrc -o cpg-py.bin`
   i `joern-parse katalog-js --language jssrc -o cpg-js.bin`.
3. Zapytania wykonuj osobno na każdym grafie.
4. Nazwy plików wynikowych niech mówią, czego dotyczą (`cpg-py.bin`, `cpg-js.bin`).

Podanie `--language` przy mieszanym projekcie zapobiega sytuacji, w której frontend rozpozna
tylko część plików i graf będzie pozornie poprawny, a niepełny.

## 6. Binaria i kod pośredni

Frontend `ghidra` buduje graf z binariów przez Ghidrę, a `llvm` z kodu pośredniego LLVM. To
cięższe operacje niż parsowanie źródeł; traktuj je jako osobne zadania i ustaw dłuższy limit
czasu.

## 7. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| graf pusty albo bardzo mały | frontend nie rozpoznał plików | wskaż `--language` |
| graf obejmuje tylko część projektu | mieszane języki | osobne grafy dla każdego języka |
| nieznana wartość `--language` | pomyłka w nazwie | `joern-parse --list-languages` |
| różne wyniki dla `python` i `pythonsrc` | dwa frontendy tego samego języka | porównaj liczbę metod, wybierz pełniejszy |
| wynik dla Javy bez zgłoszeń w `joern-scan` | reguły skanera zdominowane przez C/C++ | własne zapytania w skillu `joern` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `joern-parse` · danaco-id-0067 · plik `references/frontendy-i-jezyki.md`
