---
skill: stat
danaco-id: danaco-id-0342
program: stat
plik: references/formaty-wyjscia.md
temat: "Formaty wyjścia stat: -c i --printf, sekwencje %a %A %U %G %s %h %F %y %Y %n, sekwencje specjalne, pojedyncze wartości do skryptów"
---

# Formaty wyjścia stat

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy chcesz wydobyć z `stat` pojedynczą wartość do skryptu, zbudować własny wiersz
metadanych, gdy `-c` wypisuje `\n` dosłownie albo gdy nie wiesz, której sekwencji formatu użyć.

## Spis treści

1. Domyślne wyjście
2. Opcja -c
3. Opcja --printf
4. Sekwencje formatu
5. Sekwencje sprawdzone na serwerze
6. Gotowe formaty
7. Wiele plików i kod wyjścia
8. Typowe błędy

## 1. Domyślne wyjście

`stat plik` wypisuje wiele wierszy: nazwę, rozmiar, bloki, typ, i-węzeł, prawa, właściciela, grupę i czasy
dostępu, modyfikacji oraz zmiany. Do czytania przez człowieka wystarczy. W skryptach używaj formatów.

## 2. Opcja -c

`stat -c FORMAT plik` wypisuje jeden wiersz według formatu, po którym `stat` sam dodaje znak nowej linii:

```
stat -c '%a %U:%G %s %y %n' raport.pdf
stat -c %s /etc/hostname
```

W formacie z `-c` sekwencje `\n` i `\t` nie są interpretowane: `stat -c '%s\n' plik` wypisze rozmiar i
dosłowny tekst `\n`. Do formatu z sekwencjami specjalnymi użyj `--printf`.

## 3. Opcja --printf

`stat --printf 'FORMAT' plik` interpretuje sekwencje specjalne (`\n`, `\t`), ale nie dodaje nowej linii
na końcu; dopisz `\n` sam:

```
stat --printf '%s\n' plik
stat --printf '%a %U:%G %s %h %Y %y %F %n\n' plik
```

Skrypt paczki `scripts/metadane.sh` używa `--printf` do tabeli metadanych wielu plików.

## 4. Sekwencje formatu

| Sekwencja | Znaczenie |
|---|---|
| `%a` | prawa w zapisie ósemkowym (np. `664`) |
| `%A` | prawa w zapisie tekstowym (np. `-rw-rw-r--`) |
| `%U`, `%G` | nazwa właściciela, nazwa grupy |
| `%u`, `%g` | numeryczne identyfikatory właściciela i grupy |
| `%s` | rozmiar w bajtach |
| `%h` | liczba dowiązań twardych |
| `%i` | numer i-węzła |
| `%F` | typ pliku słowami (np. `regular file`, `symbolic link`, `directory`) |
| `%n` | nazwa pliku |
| `%y` | czas modyfikacji, czytelny, z nanosekundami i strefą |
| `%Y` | czas modyfikacji w sekundach od epoki |
| `%x`, `%X` | czas dostępu, czytelny i w sekundach od epoki |
| `%z`, `%Z` | czas zmiany i-węzła, czytelny i w sekundach od epoki |

Zestaw jest standardowy dla `stat`; pełną listę podaje `stat --help`.

## 5. Sekwencje sprawdzone na serwerze

Sprawdzone (uutils coreutils 0.10): `stat -c "%a %U:%G %s" a/sub/l.txt` zwróciło `664 admin:admin 3893`;
`stat -c %y` po `touch -d "2026-09-01 12:00"` zwróciło `2026-09-01 12:00:00.000000000 +0000`; dla
nieistniejącego pliku `stat` kończy się kodem 1, a pozostałe pliki z listy są wypisane. Daty `%y` są w
strefie lokalnej z nanosekundami; do porównań używaj `%Y`.

## 6. Gotowe formaty

| Potrzeba | Zapis |
|---|---|
| rozmiar w bajtach | `stat -c %s plik` |
| prawa ósemkowo | `stat -c %a plik` |
| właściciel i grupa | `stat -c %U:%G plik` |
| czas modyfikacji w sekundach | `stat -c %Y plik` |
| typ pliku | `stat -c %F plik` |
| liczba dowiązań | `stat -c %h plik` |
| wiersz do raportu | `stat -c '%a %U:%G %s %y %n' plik` |

## 7. Wiele plików i kod wyjścia

`stat` przyjmuje wiele plików naraz i wypisuje wiersz dla każdego. Gdy któregoś nie da się odczytać, wypisuje
błąd dla niego, kontynuuje z pozostałymi i kończy się kodem 1. W skrypcie sprawdzaj kod wyjścia, a nie
samą obecność wyjścia.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `\n` wypisane dosłownie | `-c` nie interpretuje sekwencji | `--printf` |
| brak nowej linii po wyniku | `--printf` nie dodaje jej | dopisz `\n` |
| porównania czasów zawodzą | `%y` ma tekst z nanosekundami | `%Y` |
| błąd na nazwie zaczynającej się od `-` | brak `--` | `stat -c %s -- -plik` |
| kod 1 mimo wyniku dla części plików | któregoś nie ma | to oczekiwane; sprawdź błąd |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `stat` · danaco-id-0342 · plik `references/formaty-wyjscia.md`
