---
name: tee
description: "tee: kopiuje strumień jednocześnie dalej w potoku i do pliku (uutils coreutils 0.10); opcja -a dopisuje zamiast nadpisywać. Sięgaj po ten skill przy zleceniach: zapisz wynik polecenia do logu i pokaż go naraz, dopisz wynik do istniejącego pliku, rozgałęź potok do pliku pośredniego, log budowy lub migracji z podglądem na żywo, dlaczego w logu nie ma błędów, dlaczego skrypt z tee zawsze kończy się sukcesem, kod 141 przy head. Do samego zapisu wyniku do pliku wystarczy przekierowanie, do zapisu całej sesji terminala służy script."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program tee (uutils coreutils): MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie tee; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0224
  program: tee
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "0.10"
---

# tee — strumień do pliku i dalej w potoku

Polecenie `tee` czyta standardowe wejście, przekazuje je dalej na standardowe wyjście (ekran albo
następny element potoku) i jednocześnie zapisuje do wskazanego pliku. Dzięki temu log powstaje bez
utraty podglądu na żywo. Opcja `-a` dopisuje do pliku zamiast go nadpisywać.

Na serwerze `tee` pochodzi z uutils coreutils 0.10 (implementacja w Rust).

Ten plik jest rdzeniem paczki: mówi, kiedy użyć `tee`, jak go uruchamiać, jakie są trzy najczęstsze
pułapki (nadpisanie, brak błędów w logu, zgubiony kod wyjścia) i gdzie szukać szczegółów. Pliki
tematyczne i skrypty są wymienione w sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `tee`

- Zapis wyniku polecenia do logu i jednoczesny podgląd na ekranie.
- Dopisanie wyniku do istniejącego pliku (`-a`).
- Rozgałęzienie potoku do pliku pośredniego.
- Zapis tego samego wejścia do kilku plików naraz.

## 2. Kiedy inny program zamiast `tee`

| Zadanie | Narzędzie | Dlaczego |
|---|---|---|
| Zapis wyniku do pliku bez podglądu | przekierowanie `>` lub `>>` | `tee` nie jest potrzebne |
| Zapis całej sesji terminala | `script` | `tee` widzi tylko jeden strumień |
| Podgląd końca rosnącego logu | `tail -f` | czyta plik, nie strumień |
| Wyszukiwanie w logu | `grep` | filtruje, nie zapisuje |
| Filtrowanie strumienia | `grep`, `sed`, `awk` | `tee` niczego nie zmienia |

Wybierz `tee`, gdy ten sam strumień ma trafić jednocześnie do pliku i dalej.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `tee`, plik `/danaco-nexus/danaco-programs/bin/tee` |
| Implementacja | uutils coreutils 0.10 |
| Dział | dane |
| Wywołanie | `npm run build 2>&1 \| tee -a logi/build.log` |
| Sprawdzenie działania | `echo abc \| tee /dev/null \| grep -qx abc` |
| Powiązane | `tail`, `grep` |
| Serwer | tylko danaco-nexus |

Logi zapisuj w katalogu projektu albo w `$TMPDIR`. Katalog domowy konta jest zamknięty do zapisu, a
`/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 4. Szybki start

```bash
bash $SKILL_DIR/scripts/sprawdz-tee.sh
bash $SKILL_DIR/scripts/uruchom-z-logiem.sh logi/proba.log echo gotowe
```

Pierwsze polecenie sprawdza w katalogu tymczasowym siedem zachowań `tee` (nadpisanie, dopisywanie,
stderr, kilka plików, kody wyjścia). Drugie uruchamia polecenie z logiem i zwraca jego kod wyjścia.

## 5. Trzy pułapki, które decydują o poprawności

### 5.1. Bez `-a` plik jest nadpisywany

Każde uruchomienie `tee plik` zastępuje zawartość pliku. Zmierzone: `printf 'x' | tee -a te.txt`, a
potem `printf 'y' | tee te.txt` zostawia w pliku tylko `y`. Log z kilku przebiegów wymaga `-a`.

### 5.2. `tee` przechwytuje tylko stdout

Błędy kompilatora trafią do pliku dopiero z `2>&1` przed potokiem:

```
polecenie 2>&1 | tee -a log.txt
```

Zapis `polecenie | tee -a log.txt 2>&1` przekierowuje stderr samego `tee`, nie polecenia.

### 5.3. Kod wyjścia potoku to kod `tee`, nie polecenia

Domyślnie błąd polecenia ginie, bo `tee` kończy się kodem 0. W skryptach ustaw `set -o pipefail`
albo odczytaj `${PIPESTATUS[0]}`. Z `pipefail` ucięcie strumienia (`seq 1 1000000 | head -1`) daje kod
141 (SIGPIPE); zaakceptuj go jawnie tam, gdzie to zamierzone. Szczegóły:
`references/kody-wyjscia-i-pipefail.md`.

## 6. Skrypty paczki

### 6.1. `scripts/sprawdz-tee.sh`

Bez argumentów. Wypisuje wiersze `nazwa: wynik`:

```
nadpisanie bez -a: ok
dopisywanie z -a: 2 wiersze
stderr bez 2>&1: 1 wiersz w pliku
stderr z 2>&1: 2 wiersze w pliku
kilka plików: 2 wiersze
kod bez pipefail: 0
kod z pipefail: 1
```

Skrypt pracuje w katalogu tymczasowym i sprząta po sobie.

### 6.2. `scripts/uruchom-z-logiem.sh`

| Argument | Znaczenie |
|---|---|
| 1. plik logu | ścieżka; katalog zostanie utworzony |
| 2 i dalsze | polecenie z argumentami |

Skrypt łączy stdout i stderr polecenia, dopisuje wynik do logu przez `tee -a`, wypisuje
`kod polecenia: <liczba>` (też do logu) i kończy się kodem polecenia. Brak polecenia kończy się kodem 2.
Szczegóły i wzorce logowania: `references/logowanie-polecen.md`.

## 7. Przepisy

Wszystkie przepisy działają w pustym katalogu i same tworzą dane wejściowe. Zmienna `SKILL_DIR`
wskazuje katalog tej paczki.

### Przepis 1: test działania

```bash przepis
echo abc | tee /dev/null | grep -qx abc && echo tee-dziala
# oczekiwane: tee-dziala
```

### Przepis 2: bez -a plik zostaje nadpisany

```bash przepis
printf 'x' | tee -a te.txt > /dev/null
printf 'y' | tee te.txt > /dev/null
test "$(cat te.txt)" = y && echo nadpisane
# oczekiwane: nadpisane
```

### Przepis 3: -a dopisuje

```bash przepis
printf 'a\n' | tee log.txt > /dev/null
printf 'b\n' | tee -a log.txt > /dev/null
echo "wiersze: $(wc -l < log.txt)"
# oczekiwane: wiersze: 2
```

### Przepis 4: stderr trafia do pliku tylko z 2>&1

Bez przekierowania w pliku jest jeden wiersz, z `2>&1` dwa.

```bash przepis
{ echo ok; echo blad >&2; } 2> /dev/null | tee bez.txt > /dev/null
{ echo ok; echo blad >&2; } 2>&1 | tee z.txt > /dev/null
echo "bez: $(wc -l < bez.txt) z: $(wc -l < z.txt)"
# oczekiwane: bez: 1 z: 2
```

### Przepis 5: kod wyjścia potoku

Bez `pipefail` błąd polecenia ginie, z nim jest widoczny.

```bash przepis
bash -c 'false | tee /dev/null > /dev/null; echo "bez-pipefail: $?"'
bash -c 'set -o pipefail; false | tee /dev/null > /dev/null; echo "z-pipefail: $?"'
# oczekiwane: bez-pipefail: 0
# oczekiwane: z-pipefail: 1
```

### Przepis 6: kilka plików naraz

```bash przepis
echo x | tee a.txt b.txt > /dev/null
echo "wiersze: $(cat a.txt b.txt | wc -l)"
# oczekiwane: wiersze: 2
```

### Przepis 7: plik pośredni w potoku

Plik pośredni dostaje wszystkie trzy wiersze, dalej idzie sortowanie malejące.

```bash przepis
printf '1\n2\n3\n' | tee posredni.txt | sort -r | head -1
echo "w pliku: $(wc -l < posredni.txt)"
# oczekiwane: 3
# oczekiwane: w pliku: 3
```

### Przepis 8: uruchomienie z logiem i zachowanie kodu polecenia

Polecenie kończy się kodem 3; skrypt zwraca ten kod, a log zawiera wynik polecenia.

```bash przepis
bash $SKILL_DIR/scripts/uruchom-z-logiem.sh logi/proba.log sh -c 'echo wynik; exit 3'
echo "kod: $?"
echo "wystapienia: $(grep -c wynik logi/proba.log)"
# oczekiwane: kod: 3
# oczekiwane: wystapienia: 1
```

### Przepis 9: pełna diagnostyka zachowań

```bash przepis
bash $SKILL_DIR/scripts/sprawdz-tee.sh
# oczekiwane: nadpisanie bez -a: ok
# oczekiwane: dopisywanie z -a: 2 wiersze
# oczekiwane: kod z pipefail: 1
```

### Przepis 10: grupa poleceń w jednym logu

Nawiasy klamrowe łączą kilka poleceń w jeden strumień, który idzie do jednego logu. Oba wiersze
trafiają do pliku.

```bash przepis
{ echo pierwszy; echo drugi; } 2>&1 | tee -a grupa.log > /dev/null
echo "wiersze: $(wc -l < grupa.log)"
# oczekiwane: wiersze: 2
```

### Przepis 11: nagłówek z datą przed wynikiem

Wiersz z datą w formacie ISO oddziela przebiegi w logu. Data zaczyna się od roku.

```bash przepis
date -Iseconds | tee -a dziennik.log > /dev/null
printf 'wynik\n' | tee -a dziennik.log > /dev/null
echo "wiersze: $(wc -l < dziennik.log) z-data: $(grep -c '^20' dziennik.log)"
# oczekiwane: wiersze: 2 z-data: 1
```

### Przepis 12: tee nie zmienia strumienia

Plik zapisany przez `tee` i strumień przekazany dalej są identyczne.

```bash przepis
printf 'a\nb\n' | tee kopia.txt > wyjscie.txt
cmp kopia.txt wyjscie.txt && echo identyczne
# oczekiwane: identyczne
```

### Przepis 13: -a tworzy brakujący plik

```bash przepis
echo x | tee -a nowy.txt > /dev/null
test -s nowy.txt && echo utworzony
# oczekiwane: utworzony
```

### Przepis 14: log budowy z podglądem

```bash przepis-bez-uruchomienia
# powód: wymaga projektu Node.js z poleceniem npm run build
mkdir -p logi
npm run build 2>&1 | tee -a logi/build.log
```

## 8. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Log z poprzedniego przebiegu zniknął | `tee` bez `-a` nadpisał plik | `tee -a` |
| W logu nie ma błędów kompilatora | stderr nie trafił do `tee` | `2>&1` przed `\|` |
| Skrypt kończy się sukcesem mimo błędu polecenia | kod potoku to kod `tee` | `set -o pipefail` albo `PIPESTATUS` |
| Kod 141 po `\| head` | SIGPIPE przy ucięciu strumienia | zaakceptuj jawnie albo ogranicz producenta |
| Plik logu nie powstaje | brak katalogu albo uprawnień | `mkdir -p`, katalog projektu lub `$TMPDIR` |
| Log jest krótszy niż wyjście | odbiorca za `tee` zamknął potok | nie ucinaj strumienia za `tee` |
| Odmowa zapisu w katalogu domowym | `~` zamknięty do zapisu | log w projekcie lub `$TMPDIR` |
| Sekrety w logu | polecenie wypisuje tokeny | ogranicz wyjście, prawa 0600, poza repozytorium |
| `PIPESTATUS` zawiera jeden element | odczyt po kolejnym poleceniu | odczytaj zaraz po potoku |
| Plik pośredni niepełny | uciety potok | porównaj `wc -l` pliku i wyjścia |

## 9. Weryfikacja wyniku

1. Plik logu istnieje i ma oczekiwaną zawartość (`wc -l`, `tail`).
2. Log z kilku przebiegów jest kumulowany (`-a`), a nie nadpisany.
3. Błędy polecenia są w logu (`2>&1` przed potokiem).
4. Kod wyjścia skryptu odpowiada kodowi polecenia (`pipefail` albo `PIPESTATUS`).
5. Liczba wierszy w pliku i w strumieniu dalej jest równa, gdy potok nie był ucinany.
6. Log nie zawiera sekretów; leży w katalogu projektu lub w `$TMPDIR`.
7. Nic nie zapisano w `~` ani w `/danaco-nexus/danaco-programs`.

## 10. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Zapisz log budowy i pokaż go na ekranie” | `polecenie 2>&1 \| tee -a logi/build.log` |
| „Dopisuj logi z kolejnych uruchomień” | `tee -a` |
| „Skrypt zawsze kończy się sukcesem” | `set -o pipefail`; skrypt `uruchom-z-logiem.sh` |
| „W logu nie ma błędów” | `2>&1` przed potokiem |
| „Zapisz wynik pośredni potoku” | `tee posredni.txt` w środku potoku |
| „Zapisz to samo do dwóch plików” | `tee a.txt b.txt` |
| „Kod 141 po head” | zaakceptuj jawnie albo ogranicz producenta |
| „Zapisz całą sesję terminala” | `script`, nie `tee` |

## 11. Raport z użycia

Raport dla właściciela zawiera: polecenie z potokiem, ścieżkę logu, informację, czy użyto `-a`, kod
wyjścia polecenia, liczbę wierszy w logu i zastrzeżenia (ucięty strumień, brak błędów w logu).

## 12. Wzorce użycia

| Chcę | Zapis |
|---|---|
| zapisać log i widzieć wynik | `polecenie 2>&1 \| tee -a log.txt` |
| zapisać log od nowa | `polecenie 2>&1 \| tee log.txt` |
| zapisać tylko stdout, błędy na ekran | `polecenie \| tee log.txt` |
| zapisać wynik pośredni i liczyć dalej | `polecenie \| tee posredni.txt \| wc -l` |
| zapisać ten sam wynik do dwóch plików | `polecenie \| tee a.txt b.txt` |
| zapisać wynik grupy poleceń | `{ pierwsze; drugie; } 2>&1 \| tee -a log.txt` |
| zapisać bez wypisywania na ekran | `polecenie \| tee log.txt > /dev/null` |
| zachować kod polecenia | `polecenie 2>&1 \| tee -a log.txt; echo "${PIPESTATUS[0]}"` |
| uruchomić z logiem i kodem | `bash $SKILL_DIR/scripts/uruchom-z-logiem.sh log.txt polecenie` |
| sprawdzić, czy `tee` działa | `echo abc \| tee /dev/null \| grep -qx abc` |

## 13. Log z nagłówkiem i rozdzielonymi przebiegami

Gdy log kumuluje wiele przebiegów, ułatwiaj jego czytanie:

1. Przed przebiegiem dopisz wiersz z datą: `date -Iseconds | tee -a log.txt`.
2. Dopisz wiersz z poleceniem: `echo "polecenie: npm run build" | tee -a log.txt`.
3. Uruchom polecenie z `2>&1 | tee -a log.txt`.
4. Dopisz kod wyjścia polecenia (skrypt `uruchom-z-logiem.sh` robi to sam).
5. Dopisz pusty wiersz jako separator.

Dzięki temu przy analizie awarii od razu widać, który przebieg, kiedy i z jakim skutkiem był
uruchomiony.

## 14. Kompletność logu

Log jest dowodem, więc sprawdź jego kompletność:

- Czy polecenie zakończyło się kodem 0? Dopiero wtedy log opisuje przebieg zakończony sukcesem.
- Czy w logu są błędy? Brak błędów w logu polecenia, które się nie udało, oznacza brak `2>&1`.
- Czy log nie został uciety? Porównaj liczbę wierszy w logu z liczbą wierszy wyjścia, gdy to możliwe.
- Czy log nie zawiera sekretów? Przeszukaj go przed udostępnieniem.
- Czy log jest w katalogu projektu, a nie w `~`?

## 15. Zachowanie w skryptach i automatyzacji

| Sytuacja | Zalecenie |
|---|---|
| skrypt powłoki z `tee` | `set -euo pipefail` na początku |
| polecenie może zakończyć się błędem dozwolonym | `\|\| true` albo obsługa kodu |
| uruchomienie w tle | przekieruj wyjście do pliku zamiast pokazywać na ekranie |
| polecenie interaktywne | `tee` nie przekazuje wejścia do polecenia; użyj `script` |
| wiele równoległych poleceń do jednego logu | linie mogą się przeplatać; osobne logi dla każdego |
| bardzo duże wyjście | zapisuj do pliku i nie wypisuj na ekran (`> /dev/null`) |

## 16. Pytania i odpowiedzi

**Czy `tee` zmienia dane w strumieniu?** Nie. Przekazuje je bajt w bajt dalej i zapisuje do pliku
(przepis 12).

**Czy `tee` utworzy brakujący plik?** Tak, także z `-a` (przepis 13). Brakujący katalog trzeba
utworzyć wcześniej (`mkdir -p`).

**Dlaczego log ma tylko jeden wiersz, a polecenie wypisało dwa?** Drugi wiersz był na stderr, a
`2>&1` nie stało przed potokiem (przepis 4).

**Dlaczego skrypt zwraca sukces, mimo że polecenie padło?** Kod potoku to kod `tee`; ustaw
`set -o pipefail` (przepis 5).

**Czy `tee` ogranicza rozmiar logu?** Nie. Nie rotuje ani nie przycina plików.

**Czy mogę zapisać do pliku w `~`?** Nie. Katalog domowy konta jest zamknięty do zapisu; użyj
katalogu projektu lub `$TMPDIR`.

**Czym różni się `tee` od `>`?** `>` zapisuje wynik do pliku bez podglądu; `tee` zapisuje i
przekazuje dalej.

## 17. Lista kontrolna przed oddaniem logu

1. Wiem, czy log ma być nadpisany (`tee`), czy kumulowany (`tee -a`).
2. Błędy polecenia trafiają do logu (`2>&1` przed potokiem).
3. Kod wyjścia polecenia jest zachowany i sprawdzony.
4. Log jest w katalogu projektu lub w `$TMPDIR`.
5. W logu nie ma sekretów.
6. Log jest kompletny (porównanie liczby wierszy, kod bez 141).
7. Raport podaje ścieżkę logu, kod wyjścia i liczbę wierszy.

## 18. Porównanie sposobów zapisu wyniku

| Sposób | Ekran | Plik | Błędy (stderr) | Kod wyjścia |
|---|---|---|---|---|
| `polecenie > log.txt` | brak | nadpisany | na ekran | polecenia |
| `polecenie >> log.txt` | brak | dopisany | na ekran | polecenia |
| `polecenie 2>&1 > log.txt` | błędy | nadpisany (tylko stdout) | na ekran | polecenia |
| `polecenie > log.txt 2>&1` | brak | nadpisany (oba) | w pliku | polecenia |
| `polecenie \| tee log.txt` | stdout | nadpisany (stdout) | na ekran | `tee` |
| `polecenie 2>&1 \| tee log.txt` | oba | nadpisany (oba) | w pliku i na ekranie | `tee` |
| `polecenie 2>&1 \| tee -a log.txt` | oba | dopisany (oba) | w pliku i na ekranie | `tee` |
| `script log.txt` | cała sesja | cała sesja | w pliku | powłoki |

Wniosek: `tee` jest jedynym z tych sposobów, który daje podgląd i zapis jednocześnie, ale płaci za to
kodem wyjścia `tee`; stąd obowiązek `pipefail` albo `PIPESTATUS`.

## 19. Scenariusze krok po kroku

### 19.1. Log migracji bazy

1. `mkdir -p logi`.
2. `bash $SKILL_DIR/scripts/uruchom-z-logiem.sh logi/migracja.log ./migruj.sh`.
3. Odczytaj kod skryptu `uruchom-z-logiem.sh`: 0 oznacza sukces migracji.
4. Przejrzyj ostatnie wiersze logu (`tail -n 20 logi/migracja.log`).
5. W raporcie podaj ścieżkę logu, kod wyjścia i liczbę wierszy.

### 19.2. Wynik pośredni dużego potoku

1. Dodaj `tee posredni.txt` w miejscu, które chcesz podejrzeć.
2. Uruchom potok z `set -o pipefail`.
3. Porównaj `wc -l < posredni.txt` z liczbą rekordów na wyjściu.
4. Po diagnozie usuń plik pośredni przez `rm`.

### 19.3. Kilka przebiegów tego samego polecenia

1. Użyj `tee -a` do jednego logu.
2. Przed każdym przebiegiem dopisz datę (sekcja 13).
3. Po wszystkich przebiegach policz wystąpienia znacznika błędu w logu (`grep -c`).

### 19.4. Wynik dla człowieka i dla programu naraz

1. Wyjście polecenia kieruj przez `tee wynik.txt`.
2. Dalej w potoku przetwarzaj dane (`sort`, `uniq -c`) i pokaż człowiekowi.
3. Plik `wynik.txt` zostaje jako surowy zapis do ponownego przetworzenia.

### 19.5. Diagnoza „w logu nie ma błędów”

1. Sprawdź zapis przekierowań: czy `2>&1` stoi przed `|`.
2. Uruchom `bash $SKILL_DIR/scripts/sprawdz-tee.sh` i porównaj wiersze o stderr.
3. Popraw zapis i powtórz przebieg z `-a`.

## 20. Licencja programu

- `tee` z uutils coreutils: licencja MIT.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 21. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/logowanie-polecen.md](references/logowanie-polecen.md) | gdy zapisujesz log polecenia z podglądem, kumulujesz przebiegi albo brakuje błędów w logu |
| [references/kody-wyjscia-i-pipefail.md](references/kody-wyjscia-i-pipefail.md) | gdy skrypt z `tee` zwraca zły kod, widzisz kod 141 albo używasz `PIPESTATUS` |
| [references/rozgalezianie-potokow.md](references/rozgalezianie-potokow.md) | gdy zapisujesz wynik pośredni potoku albo ten sam strumień do kilku plików |
| [scripts/sprawdz-tee.sh](scripts/sprawdz-tee.sh) | gdy chcesz szybko sprawdzić zachowania `tee` w katalogu tymczasowym |
| [scripts/uruchom-z-logiem.sh](scripts/uruchom-z-logiem.sh) | gdy uruchamiasz polecenie z logiem i chcesz zachować jego kod wyjścia |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tee` · danaco-id-0224 · plik `SKILL.md`
