---
name: xargs
description: "xargs (GNU findutils 4.10) buduje i uruchamia polecenia z listy argumentów czytanej ze stdin: -0 z find -print0 jest bezpieczne dla spacji w nazwach, -n ustala liczbę argumentów na wywołanie, -P uruchamia równolegle, -I {} wstawia argument w środek polecenia, -r nie uruchamia polecenia przy pustym wejściu. Sięgaj po xargs przy „operacja na liście plików z find albo fd”, „równoległe przetwarzanie plików na kilku rdzeniach”, „polecenie dla każdego wiersza wejścia”, „wsad plików do narzędzia, które nie czyta listy”. Gdy potrzebna kolejność wyjścia, wznawianie lub podstawienia nazw plików, wybierz parallel."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program xargs (GNU findutils 4.10): GPL-3.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-devops, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0369
  program: xargs
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "4.10.0"
---

# xargs — budowanie poleceń z listy argumentów

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Opcje i wzorce wywołań
5. Zasady pracy
6. Przepisy
7. Najczęstsze pułapki
8. Weryfikacja wyniku
9. Licencja programu
10. Procedury krok po kroku
11. Słownik pojęć
12. Najczęstsze pytania
13. Lista kontrolna przed oddaniem
14. Pliki paczki

## 1. Do czego służy i kiedy go użyć

Polecenie `xargs` w wersji GNU findutils 4.10 czyta listę argumentów ze standardowego wejścia.
Z tej listy buduje polecenia i je uruchamia.

Co daje:

- operację na liście plików z `find` albo `fd`, także tam, gdzie program nie czyta listy sam;
- bezpieczne przekazanie nazw ze spacjami (`-0` z `find -print0`);
- ograniczenie liczby argumentów na wywołanie (`-n`);
- równoległe przetwarzanie na kilku rdzeniach (`-P`);
- wstawienie argumentu w środek polecenia (`-I {}`);
- pominięcie uruchomienia przy pustej liście (`-r`).

### Kiedy użyć `xargs`

- operacja na liście plików z `find` albo `fd`;
- równoległe przetwarzanie plików na kilku rdzeniach (`-P`);
- polecenie dla każdego wiersza wejścia (`-I {}`).

### Kiedy nie używać

- Gdy potrzebna jest zachowana kolejność wyjścia, wznawianie przerwanego przetwarzania lub podstawienia nazw plików: `parallel`.
- Gdy `find` sam potrafi wykonać operację (`-exec`, `-delete`) i nie potrzeba równoległości: `find`.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| zachowana kolejność wyjścia, wznawianie, podstawienia nazw | `parallel` | bogatsze od `xargs` |
| lista plików do przetworzenia | `find`, `fd` | źródło argumentów dla `xargs` |
| optymalizacja plików PNG | `oxipng` | polecenie uruchamiane przez `xargs` |
| liczenie wierszy wyniku | `wc -l` | osobny skill `wc` |
| scalanie powtórzeń listy | `uniq` | osobny skill `uniq` |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/xargs` |
| Implementacja | GNU findutils 4.10.0 |
| Opis w rejestrze | `danaco-id-0369`, dział `devops` |

### Gdzie działa

- Program działa wyłącznie na danaco-nexus.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-devops`.
- Jest to GNU findutils, a nie uutils; zachowanie opcji jest zgodne z dokumentacją GNU.

## 4. Opcje i wzorce wywołań

| Opcja | Znaczenie |
|---|---|
| `-0` | separatorem argumentów jest znak NUL; używaj z `find -print0` |
| `-n N` | najwyżej N argumentów na jedno wywołanie |
| `-P N` | do N procesów jednocześnie; wymaga `-n` |
| `-I {}` | wstawia argument w miejsce `{}`; jedno wywołanie na wiersz |
| `-r` | nie uruchamia polecenia przy pustym wejściu |

### Wzorce wywołań

Optymalizacja obrazów PNG na ośmiu procesach:

```
find . -name '*.png' -print0 | xargs -0 -P 8 -n 1 oxipng -o 4
```

Bezpieczne policzenie wierszy plików ze spacjami w nazwach:

```
find dane -name '*.log' -print0 | xargs -0 -r wc -l
```

Polecenie dla każdego wiersza wejścia:

```
printf 'a\nb\n' | xargs -n1 echo
```

Argument w środku polecenia:

```
printf 'a\nb\n' | xargs -I {} echo plik-{}
```

Po dwa argumenty na wywołanie:

```
printf '1\n2\n3\n4\n5\n' | xargs -n 2 echo
```

Wsad plików do skryptu, jeden plik na wywołanie, cztery procesy:

```
find dane -name '*.tsv' -print0 | xargs -0 -r -P 4 -n 1 ./przetworz.sh
```

### Szczegóły zachowania

- Bez `-0` `xargs` rozdziela argumenty białymi znakami i interpretuje cudzysłowy.
- `-P` bez `-n` przekazuje wszystkie argumenty jednemu procesowi.
- Przy pustym wejściu GNU `xargs` bez `-r` uruchamia polecenie raz.
- Procesy równoległe kończą w różnej kolejności, więc wyjście jest nieuporządkowane.

Pełne omówienie: `references/bezpieczne-argumenty.md` i `references/rownolegle-przetwarzanie.md`.

### Narzędzia, z którymi `xargs` pracuje w potoku

| Narzędzie | Najważniejsze użycia przy `xargs` |
|---|---|
| `find` | `-print0` tworzy listę bezpieczną dla `-0`; `-name`, `-type` zawężają wybór |
| `fd` | alternatywne źródło listy plików |
| `sort`, `uniq` | porządkowanie listy przed przetwarzaniem |
| `head`, `tail` | `head -n N` ogranicza listę do próby |
| `cut` | `-f` wycina kolumnę z nazwami |
| `tr` | `tr '\n' '\0'` zamienia listę wierszy na listę NUL, gdy źródło nie ma `-print0` |
| `wc` | `wc -l` liczy elementy listy przed uruchomieniem |
| `split` | dzieli duży plik na części do równoległego przetwarzania |
| `oxipng`, `magick` | typowe polecenia uruchamiane na listach obrazów |
| `parallel` | zamiennik, gdy potrzebna kolejność, wznawianie lub podstawienia |

### Wybór liczby argumentów na wywołanie

| Sytuacja | Ustawienie |
|---|---|
| polecenie przyjmuje wiele plików (`wc`, `cat`, `gzip`) | bez `-n` albo duże `-n` |
| polecenie przyjmuje jeden plik (`oxipng`, skrypt) | `-n 1` |
| równoległość | `-n 1` albo `-n N` z `-P` |
| argument w środku polecenia | `-I {}` |

### Granice wywołania

- Systemowy limit długości wiersza polecenia powoduje, że `xargs` sam dzieli bardzo długą listę.
- Lista jest czytana w całości ze standardowego wejścia aż do końca strumienia.
- Polecenie uruchamiane przez `xargs` dziedziczy środowisko i katalog bieżący.
- Wyjście poleceń trafia na standardowe wyjście `xargs`.

## 5. Zasady pracy

- **Zawsze `-print0` i `-0`.** Nazwy plików mogą zawierać spacje, cudzysłowy i nowe linie.
- **`-r` w skryptach.** Pusta lista nie powinna uruchamiać polecenia bez argumentów.
- **`-n` przy `-P`.** Równoległość wymaga podziału argumentów.
- **`-P` nie większe niż przydział procesora zadania.**
- **`set -o pipefail`.** Błąd `find` nie może zniknąć w potoku.
- **Kolejność nieznana.** Przy `-P` nie polegaj na kolejności wyjścia.
- **Polecenia destrukcyjne ostrożnie.** `rm`, `chmod` i `mv` uruchamiaj najpierw na liście wypisanej przez `echo`.

## 6. Przepisy

Przepisy tworzą potrzebne dane w bieżącym katalogu.

### 6.1. Jedno wywołanie na argument (próba z rejestru)

```bash przepis
printf 'a\nb\n' | xargs -n1 echo | awk 'END {print NR}'
# oczekiwane: 2
```

### 6.2. Separator NUL i przetwarzanie równoległe

```bash przepis
printf 'a\0b\0' | xargs -0 -n1 -P2 echo | sort | tr '\n' ' '
echo
# oczekiwane: a b
```

### 6.3. Nazwa pliku ze spacją

```bash przepis
printf 'x\n' > "raport roczny.txt"
find . -name '*.txt' -print0 | xargs -0 -n1 echo
# oczekiwane: ./raport roczny.txt
```

Nazwa przychodzi jako jeden argument dzięki parze `-print0` i `-0`.

### 6.4. Domyślny tryb rozbija nazwę na spacji

```bash przepis
printf 'x\n' > "raport roczny.txt"
find . -name '*.txt' | xargs -n1 echo
# oczekiwane: ./raport
# oczekiwane: roczny.txt
```

Bez `-0` nazwa została podzielona na dwa argumenty.

### 6.5. Puste wejście bez `-r` uruchamia polecenie

```bash przepis
printf '' | xargs echo uruchomiono
# oczekiwane: uruchomiono
```

### 6.6. Puste wejście z `-r` nie uruchamia polecenia

```bash przepis
printf '' | xargs -r echo uruchomiono
echo "kod: $?"
# oczekiwane: kod: 0
```

W wyniku nie ma słowa `uruchomiono`.

### 6.7. Argument w środku polecenia

```bash przepis
printf 'a\nb\n' | xargs -I {} echo plik-{}
# oczekiwane: plik-a
# oczekiwane: plik-b
```

### 6.8. Po dwa argumenty na wywołanie

```bash przepis
printf '1\n2\n3\n4\n5\n' | xargs -n 2 echo
# oczekiwane: 1 2
# oczekiwane: 3 4
```

### 6.9. `-P` bez `-n` daje jeden proces

```bash przepis
printf 'a\0b\0' | xargs -0 -P2 echo
# oczekiwane: a b
```

Oba argumenty trafiły do jednego wywołania, więc nie ma równoległości.

### 6.10. Optymalizacja obrazów na wielu rdzeniach

```bash przepis-bez-uruchomienia
# powód: wymaga plików PNG i programu oxipng
find . -name '*.png' -print0 | xargs -0 -P 8 -n 1 oxipng -o 4
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `No such file or directory` dla połówek nazwy | spacje w nazwach plików | `find -print0` i `xargs -0` |
| polecenie uruchomione przy pustej liście | domyślne zachowanie GNU `xargs` | `-r` |
| `-P` nie przyspiesza | brak `-n`, wszystko w jednym procesie | `-n 1` albo `-n N` |
| przeplecione wiersze wyjścia | procesy piszą jednocześnie | osobne pliki wyjściowe, `sort` |
| `{}` nie jest podstawiane | brak `-I {}` | dodaj `-I {}` |
| błąd w `find` znika | brak `pipefail` | `set -o pipefail` |

## 8. Weryfikacja wyniku

- Liczba przetworzonych elementów zgadza się z liczbą nazw z `find` (`find … | wc -l`).
- Dla nazw ze spacjami test przeszedł na pliku z odstępem w nazwie.
- Dla pustej listy polecenie nie zostało uruchomione (`-r`).
- Dla `-P` sprawdzono, że podano `-n`, a czas spadł względem sekwencyjnego.
- Kod wyjścia całego potoku sprawdzono z `pipefail`.

## 9. Licencja programu

GNU findutils jest udostępniany na licencji GPL-3.0-or-later.
Licencja nie dotyczy poleceń uruchamianych przez `xargs` ani przetwarzanych danych.

## 10. Procedury krok po kroku

### 10.1. Operacja na liście plików z `find`

1. Zbuduj listę: `find KATALOG -name 'WZORZEC' -print0`.
2. Sprawdź, ile plików: `find KATALOG -name 'WZORZEC' | wc -l`.
3. Wypisz polecenie próbnie: `... | xargs -0 -n1 echo POLECENIE`.
4. Uruchom właściwe polecenie z `-r`.
5. Porównaj liczbę przetworzonych z liczbą z kroku 2.

### 10.2. Przetwarzanie równoległe

1. Ustal przydział procesora zadania.
2. Dobierz `-P` nie większe niż przydział.
3. Dodaj `-n 1` (jeden plik na wywołanie) albo `-n N`.
4. Zbierz wyniki do osobnych plików, jeśli kolejność ma znaczenie.
5. Zmierz czas względem uruchomienia sekwencyjnego.

### 10.3. Polecenie z plikiem w środku

1. Użyj `-I {}`.
2. Połącz z `-0`, gdy nazwy mogą mieć spacje.
3. Przykład: `find . -name '*.txt' -print0 | xargs -0 -I {} cp {} kopie/`.
4. Pamiętaj, że `-I` uruchamia polecenie osobno dla każdego wiersza.

### 10.4. Bezpieczne polecenia destrukcyjne

1. Najpierw wypisz, co zostanie zmienione: `... | xargs -0 -r echo rm`.
2. Sprawdź listę wzrokiem i policz ją.
3. Dopiero potem uruchom właściwe polecenie.
4. Na tym serwerze `rm` przenosi do kosza.

### 10.5. Porcje argumentów

1. Wybierz `-n N` odpowiednie do polecenia (np. 20 plików na wywołanie).
2. Uruchom i sprawdź liczbę wywołań.
3. Gdy lista jest bardzo długa, `xargs` sam dzieli ją na kolejne wywołania.

### 10.6. Wybór między `xargs` a `parallel`

1. Czy potrzebna jest zachowana kolejność wyjścia? Jeśli tak, `parallel`.
2. Czy trzeba wznawiać przerwane przetwarzanie? Jeśli tak, `parallel`.
3. Czy potrzebne są podstawienia części nazwy pliku? Jeśli tak, `parallel`.
4. W pozostałych prostych przypadkach wystarczy `xargs`.

### 10.7. Gotowe wzorce bezpiecznych wywołań

Liczenie wierszy plików ze spacjami w nazwach:

```
find dane -name '*.log' -print0 | xargs -0 -r wc -l
```

Wywołanie polecenia z plikiem w środku:

```
find . -name '*.png' -print0 | xargs -0 -r -n 1 -I {} oxipng -o 4 {}
```

Polecenie dla każdego wiersza listy:

```
printf 'a\nb\n' | xargs -n1 echo
```

Kopiowanie plików do katalogu:

```
find . -name '*.txt' -print0 | xargs -0 -r -I {} cp {} kopie/
```

### 10.8. Kody wyjścia i błędy

1. Błąd polecenia uruchamianego przez `xargs` nie zatrzymuje pozostałych wywołań.
2. Ustaw `set -o pipefail`, żeby błąd `find` lub dowolnego kroku nie zniknął w potoku.
3. Sprawdź liczbę przetworzonych elementów: porównaj `find … | wc -l` z liczbą wywołań.
4. Przy poleceniach destrukcyjnych najpierw wypisz listę przez `echo`.

### 10.9. Lista wierszy bez `-print0`

1. Gdy źródło nie umie zakończyć nazw znakiem NUL, zamień końce wierszy: `tr '\n' '\0'`.
2. Przekaż wynik do `xargs -0`.
3. Pamiętaj, że takie rozwiązanie nie radzi sobie z nazwami zawierającymi nowe linie.
4. Dla pewności preferuj `find -print0`.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| NUL | znak o kodzie zero, bezpieczny separator nazw plików |
| `-print0` | opcja `find` kończąca nazwy znakiem NUL |
| wywołanie | pojedyncze uruchomienie polecenia przez `xargs` |
| równoległość | jednoczesne wykonywanie kilku wywołań (`-P`) |
| porcja | zestaw argumentów przekazany jednemu wywołaniu (`-n`) |
| `{}` | miejsce podstawienia argumentu przy `-I` |
| `pipefail` | tryb powłoki zwracający błąd, gdy zawiedzie dowolny krok potoku |
| findutils | pakiet GNU z `find` i `xargs` |

## 12. Najczęstsze pytania

**Dlaczego `xargs` rozbija nazwy plików?**
Bez `-0` rozdziela argumenty białymi znakami. Użyj `find -print0` i `xargs -0`.

**Dlaczego polecenie uruchomiło się przy pustej liście?**
Tak działa GNU `xargs`. Dodaj `-r`.

**Dlaczego `-P` nie przyspiesza?**
Brakuje `-n`, więc wszystkie argumenty trafiają do jednego procesu.

**Ile procesów ustawić?**
Nie więcej niż przydział procesora zadania.

**Jak zachować kolejność wyjścia?**
Zapisuj wyniki do osobnych plików albo użyj `parallel`.

**Jak podstawić argument w środku polecenia?**
`-I {}`.

**Czy mogę przekazać argumenty z pliku?**
Tak: `cat plik | xargs -n1 polecenie`; przy nazwach plików generuj listę z `find -print0`.

**Czy `xargs` obsłuży bardzo długie listy?**
Tak, sam dzieli je na kolejne wywołania.

**Czym `xargs -n1` różni się od `-I {}`?**
`-n1` dokleja argument na końcu polecenia, `-I {}` wstawia go w wybrane miejsce.

**Czy `-I {}` pozwala na spacje w argumencie?**
Tak, bo separatorem jest koniec wiersza; z `-0` nazwy mogą mieć dowolne znaki.

**Co zrobić, gdy polecenie wymaga stałej liczby argumentów?**
Ustaw `-n` na tę liczbę.

**Czy wynik `-P` jest powtarzalny?**
Nie co do kolejności; posortuj wyjście albo zapisuj do osobnych plików.

**Jak sprawdzić, ile razy polecenie zostało uruchomione?**
Dodaj w poleceniu wypisanie znacznika (np. `echo wywolanie`) i policz wiersze przez `wc -l`.

## 13. Lista kontrolna przed oddaniem

- [ ] Nazwy plików przekazane przez `-print0` i `-0`.
- [ ] Opcja `-r` użyta tam, gdzie lista może być pusta.
- [ ] Przy `-P` podano `-n`.
- [ ] `-P` nie większe niż przydział procesora.
- [ ] Kolejność wyjścia nie jest założeniem poprawności.
- [ ] Polecenia destrukcyjne najpierw uruchomione przez `echo`.
- [ ] Potok ma `set -o pipefail`.
- [ ] Liczba przetworzonych elementów zgadza się z listą.
- [ ] Pliki próbne z `$TMPDIR` usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/bezpieczne-argumenty.md](references/bezpieczne-argumenty.md) | gdy przekazujesz nazwy plików, obsługujesz puste wejście, ustalasz liczbę argumentów na wywołanie albo podstawiasz argument w środek polecenia |
| [references/rownolegle-przetwarzanie.md](references/rownolegle-przetwarzanie.md) | gdy przetwarzasz pliki równolegle, dobierasz `-P` albo wybierasz między `xargs` a `parallel` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `xargs` · danaco-id-0369 · plik `SKILL.md`
