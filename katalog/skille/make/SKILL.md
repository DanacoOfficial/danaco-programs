---
name: make
description: Budowanie przyrostowe wg reguł cel/zależności/przepis — kompilacja tylko tego, co się zmieniło, na podstawie znaczników czasu plików. Użyj tego skilla ZAWSZE, gdy repozytorium klienta ma `Makefile` i trzeba je zbudować/przetestować, gdy trzeba złożyć wieloetapowy proces (kompilacja, generowanie, sprawdzanie) z automatycznym pomijaniem niezmienionych kroków, albo gdy `cmake`/inny generator wypluł `Makefile` jako wynik konfiguracji (wtedy `make`/`ninja` robi faktyczną kompilację — patrz skill `cmake`). Nie służy do prostego uruchomienia kilku poleceń po kolei bez logiki „czy trzeba przebudować” — do tego wystarczy skrypt bash (skill `bash`); `make` daje wartość dopiero z zależnościami i pomijaniem aktualnych celów.
---

# make — budowanie przyrostowe wg reguł

## 1. Do czego służy i kiedy sięgać

`make` czyta `Makefile` — zbiór reguł postaci `cel: zależności` + `przepis` (polecenia powłoki) —
i buduje TYLKO to, co jest przestarzałe względem swoich zależności (porównanie znaczników czasu
modyfikacji plików). To odróżnia go od zwykłego skryptu: uruchomiony drugi raz bez zmian **nic
nie robi** (test: `'wynik' is up to date`), a po zmianie jednego pliku źródłowego przebudowuje
**tylko** to, co od niego faktycznie zależy (test: zmiana `a.c` przebudowała `a.o`, zostawiła
`b.o` nietknięte, i tylko dolinkowała `wynik` na nowo).

**Mocne strony:**
- Przyrostowość „za darmo” — reguły wzorcowe (`%.o: %.c`) + zmienne automatyczne (`$@`, `$<`,
  `$^`) opisują RELACJĘ raz, a `make` sam decyduje, co przebudować, na podstawie stanu plików na
  dysku.
- Równoległość wbudowana (`-j N`) — test: 3 niezależne cele po 0,3 s każdy, `-j1` = 0,92 s,
  `-j3` = 0,31 s (prawie 3× przyspieszenie, bez zmiany ani jednej linii `Makefile`).
- `make -n` (dry-run) pokazuje DOKŁADNIE, jakie polecenia zostałyby wykonane, bez ich
  uruchamiania — bezpieczny podgląd przed realnym budowaniem czegoś nieznanego.
- Uniwersalny format wejściowy dla wielu generatorów (`cmake`, `autoconf`/`./configure`) — gdy coś
  wygenerowało `Makefile`, `make`/`make install` to zwykle ostatni krok budowy niezależnie od
  języka źródłowego projektu.

**Kiedy NIE używać / czym zastąpić:**
- Prosty ciąg poleceń bez logiki „czy trzeba przebudować” — skrypt bash (skill `bash`) jest
  prostszy i czytelniejszy, gdy nie ma żadnej realnej przyrostowości do wykorzystania.
- Duże projekty C/C++ z generatorem `cmake -G Ninja` — `ninja` (skill `cmake`) jest szybszy przy
  bardzo dużej liczbie celów (lepszy planista równoległości, mniejszy narzut na cel) — `make`
  pozostaje właściwy dla mniejszych/własnoręcznie pisanych `Makefile`.
- Zarządzanie zależnościami pakietów (npm, pip, cargo) — menedżery tych ekosystemów (`npm`,
  `uv`, `cargo`) mają własną logikę wersjonowania i blokad, której `make` nie odtwarza.
- Zadania czysto sekwencyjne bez plików wynikowych do porównania czasu (np. „uruchom trzy
  polecenia diagnostyczne po kolei”) — `make` bez prawdziwych plików-celów traci swoją główną
  zaletę (przyrostowość) i staje się tylko bardziej rozwlekłym skryptem.

## 2. Uruchamianie na serwerze Nexusa

### 2.1. Wersja

```
$ make --version | head -1
GNU Make 4.4.1
```

Program systemowy, w PATH. Kompilator do testów C (jeśli `Makefile` kompiluje kod źródłowy):
`gcc`/`cc` są zainstalowane na serwerze (`/usr/bin/gcc`) — wystarczające do budowania małych
projektów C/C++ w `run_program`; nie ma `clang`.

### 2.2. `run_program`

`make` w katalogu roboczym zadania działa normalnie — pliki wejściowe z `pliki`, `Makefile` z
`pliki_tekstowe` albo już obecny w `projekt/` (montowanym tylko do odczytu — budowanie TAM
zapisze artefakty w katalogu `projekt/`, co się nie uda; przenieś/skopiuj źródła do katalogu
roboczego, analogicznie do wzorca `git clone --shared` w skillu `git`, zanim uruchomisz `make`).
Zawieszony proces czekający na wejście interaktywne (rzadkie w `make`, ale zdarza się w
wywoływanych narzędziach budowy) wisi do `limit_s` — patrz ogólne zasady nieinteraktywności w
skillu `bash`.

## 3. Przegląd elementów `Makefile` istotnych w praktyce

| Element | Do czego |
|---|---|
| `cel: zależność1 zależność2` + wcięty TABEM przepis | podstawowa reguła — przepis wykona się, gdy `cel` nie istnieje LUB jest starszy niż którakolwiek zależność |
| `$@` | nazwa BIEŻĄCEGO celu |
| `$<` | PIERWSZA zależność |
| `$^` | WSZYSTKIE zależności, oddzielone spacją |
| `%.o: %.c` | reguła wzorcowa — jedna reguła dla całej klasy plików (każdy `.c` → odpowiadający `.o`) |
| `ZMIENNA := wartość` | przypisanie NATYCHMIASTOWE — prawa strona rozwijana RAZ, w chwili parsowania pliku |
| `ZMIENNA = wartość` | przypisanie LENIWE — prawa strona rozwijana PRZY KAŻDYM użyciu zmiennej (przepis 6, realna różnica przy `$(shell …)`) |
| `.PHONY: cel` | zadeklaruj, że `cel` NIE jest plikiem — bez tego plik/katalog o tej samej nazwie co cel „myli” make (przepis 5) |
| `$(wildcard *.c)` | lista plików pasujących do wzorca — dynamiczna lista źródeł bez ręcznego wypisywania |
| `$(patsubst %.c,%.o,$(LISTA))` | podmiana wzorca w liście (np. `.c` → `.o`) |
| `ifeq (…)`/`else`/`endif` | logika warunkowa NA POZIOMIE PLIKU (ewaluowana przy parsowaniu, nie w przepisie) |
| `-j N` | buduj do N celów RÓWNOLEGLE (tylko cele bez wzajemnych zależności) |
| `-n` | dry-run — pokaż polecenia, nie wykonuj |
| `-C katalog` | zmień katalog PRZED czytaniem `Makefile` — buduje w podkatalogu bez ręcznego `cd` |
| `-f plik` | użyj innego pliku niż domyślny `Makefile`/`makefile`/`GNUmakefile` |
| `@polecenie` | nie wypisuj samego polecenia przed wykonaniem (tylko jego wynik) |
| `-polecenie` (myślnik na początku linii przepisu) | ignoruj błąd TEJ linii, kontynuuj przepis |

## 4. Przepisy (przetestowane na tym serwerze, GNU Make 4.4.1, gcc)

### Przepis 1 — podstawowa reguła, zmienne automatyczne, budowanie przyrostowe

```makefile
CC := gcc
CFLAGS := -O2 -Wall

wynik: a.o b.o
	$(CC) -o $@ $^

%.o: %.c
	$(CC) $(CFLAGS) -c -o $@ $<
```
Test: pierwsze `make` skompilowało `a.o`, `b.o`, zlinkowało `wynik` (trzy polecenia). Drugie
`make` bez zmian: **`'wynik' is up to date.`** — zero poleceń wykonanych. Po `touch a.c`
(symulacja zmiany źródła): przebudowany TYLKO `a.o`, `b.o` pominięty, `wynik` dolinkowany na
nowo z powodu nowszego `a.o`. Dokładnie to jest sedno wartości `make` — bez tego mechanizmu
trzeba by ręcznie śledzić, co się zmieniło.

### Przepis 2 — `make -n`: podgląd bez wykonania

```bash
make -n
```
Wypisuje DOKŁADNIE polecenia, które zostałyby uruchomione (łącznie z `echo` z `@` — w trybie `-n`
`make` pokazuje wszystko, nawet linie z `@`, bo `-n` nadpisuje wyciszanie). Bezpieczny pierwszy
krok przy nieznanym `Makefile` (np. z repozytorium klienta) — zobacz, co faktycznie zrobiłby
`make`, zanim to uruchomisz na prawdziwych danych.

### Przepis 3 — pułapka: bez `.PHONY` plik o nazwie celu „myli” make

```makefile
clean:
	@echo "sprzątam"
```
Test: gdy w katalogu istniał (przypadkiem albo celowo) zwykły plik o nazwie `clean` — `make
clean` odpowiedział **`'clean' is up to date.`** i NIC nie zrobił (bo `make` widzi `clean` jako
zwykły cel-plik bez zależności, więc „istniejący plik bez zależności” = zawsze aktualny). Po
dodaniu `.PHONY: clean` — przepis wykonał się zawsze, niezależnie od istnienia pliku o tej
nazwie. **Zawsze** deklaruj `.PHONY` dla celów, które nie są prawdziwymi plikami wynikowymi
(`clean`, `test`, `install`, `all` gdy nie jest plikiem) — inaczej katalog roboczy z przypadkowym
plikiem o tej nazwie cicho złamie budowanie.

### Przepis 4 — `:=` (natychmiastowe) kontra `=` (leniwe)

```makefile
LENIWE = $(shell date +%s.%N)
NATYCHMIAST := $(shell date +%s.%N)
test:
	@echo "leniwe: $(LENIWE)"
	@echo "natychmiast: $(NATYCHMIAST)"
```
Test potwierdził różne wartości: `NATYCHMIAST` (`:=`) obliczone RAZ, w chwili PARSOWANIA pliku
(przed jakimkolwiek przepisem), `LENIWE` (`=`) obliczone PRZY UŻYCIU, czyli dokładnie w chwili,
gdy `echo` się wykonuje. Dla stałych wartości różnica nieistotna; dla `$(shell …)` wywoływanego
wielokrotnie albo kosztownego — realna, bo `=` przelicza je PRZY KAŻDYM odwołaniu do zmiennej w
całym pliku, `:=` — raz. Zasada praktyczna: `:=` jako domyślny wybór, `=` świadomie, gdy
faktycznie zależy ci na przeliczeniu przy użyciu.

### Przepis 5 — pułapka: każda linia przepisu to OSOBNA powłoka

```makefile
test:
	cd /tmp
	pwd
```
Test: `pwd` wypisał katalog ROBOCZY MAKE, nie `/tmp` — `cd` z pierwszej linii nie przetrwał do
drugiej, bo `make` uruchamia **każdą linię przepisu w nowym procesie powłoki**. Poprawka:
połączenie w jedną logiczną linię przez `\` (kontynuacja) i `&&`:
```makefile
test:
	cd /tmp && \
	pwd
```
Test potwierdził: `pwd` wypisał `/tmp`. Ta sama zasada co przy `&&`/`;` w skrypcie bash — `make`
tylko dodaje warstwę „nowa powłoka na każdą linię”, o której łatwo zapomnieć.

### Przepis 6 — błąd w przepisie zatrzymuje `make` (chyba że prefiks `-`)

```makefile
test:
	false
	echo "nie wykona się"
```
Test: `false` (kod 1) zatrzymał `make` natychmiast — `Error 1`, kod wyjścia całego `make` **2**,
druga linia (`echo`) NIE wykonała się. Z prefiksem `-` przed poleceniem (`-false`) — błąd
zgłoszony jako `(ignored)`, ale przepis kontynuował, `echo` się wykonał, `make` zakończył kodem
0. Domyślne zatrzymanie na pierwszym błędzie jest **zamierzone i pożądane** w budowaniu
(niedokończona kompilacja nie powinna cicho przejść dalej) — `-` używaj świadomie tylko dla
poleceń, których błąd naprawdę jest nieistotny (np. `rm -f` w `clean`, gdzie brak pliku do
usunięcia nie jest problemem — choć `rm -f` sam w sobie już nie zwraca błędu za brak pliku, więc
to akurat zbędne w tym konkretnym przypadku).

### Przepis 7 — `$(wildcard …)`/`$(patsubst …)`: lista źródeł bez ręcznego wypisywania

```makefile
ZRODLA := $(wildcard *.c)
OBIEKTY := $(patsubst %.c,%.o,$(ZRODLA))
```
Test: `ZRODLA` = `a.c b.c` (wszystkie pliki `.c` w katalogu, automatycznie), `OBIEKTY` = `a.o
b.o` (podmiana rozszerzenia). Dodanie nowego pliku `.c` do katalogu automatycznie włącza go do
budowania bez edycji `Makefile` — przydatne przy projektach o zmiennej liczbie plików źródłowych.

### Przepis 8 — `make -C`: budowanie w podkatalogu bez `cd`

```bash
make -C podkatalog test
```
Test: `make` wypisał `Entering directory '…/podkatalog'`, uruchomił przepis WEWNĄTRZ tego
katalogu (potwierdzone przez `pwd` w przepisie), potem `Leaving directory`. Standardowy sposób
budowania podprojektów (monorepo z wieloma `Makefile`) z jednego, nadrzędnego wywołania, bez
zmiany katalogu roboczego całego skryptu.

### Przepis 9 — budowanie równoległe (`-j`)

```bash
make -j1 all    # 0,92 s (3 cele po 0,3 s, po kolei)
make -j3 all    # 0,31 s (3 cele naraz, bez wzajemnych zależności)
```
Test na trzech niezależnych celach (`a`, `b`, `c`, każdy ze sztucznym opóźnieniem 0,3 s): `-j1`
(domyślne, sekwencyjne) — 0,92 s; `-j3` — 0,31 s, niemal 3× szybciej. `-j` bez liczby oznacza
„bez limitu” (tyle procesów, ile `make` uzna za możliwe) — na współdzielonym serwerze
produkcyjnym (jak ten) lepiej podać jawną liczbę (np. `-j4`), żeby nie zająć wszystkich 24
rdzeni jednym zadaniem budowania.

### Przepis 10 — reguła wzorcowa dla wielu plików tego samego typu

```makefile
%.o: %.c
	$(CC) $(CFLAGS) -c -o $@ $<
```
Jedna reguła obsługuje DOWOLNĄ liczbę plików `.c` → `.o`, bez pisania osobnej reguły dla
każdego pliku źródłowego — kluczowy mechanizm skalowania `Makefile` na duże projekty bez
eksplozji liczby jawnie wypisanych reguł.

### Przepis 11 — `-f`: alternatywny plik reguł

```bash
make -f MakefileTestowy cel
```
Przydatne w `run_program`, gdy nazwa pliku reguł w `pliki_tekstowe` nie może/nie powinna być
dosłownie `Makefile` (np. kilka wariantów w jednym zadaniu do porównania) — bez `-f` `make`
szuka po kolei `GNUmakefile`, `makefile`, `Makefile` w katalogu bieżącym.

### Przepis 12 — potok danych: miniatury WebP, raport, samodokumentujący się `help` (sprawdzone 01.10.2026)
```make
# Potok danych: miniatury WebP z katalogu zdjęć, raport rozmiarów; równolegle i przyrostowo
SHELL := /bin/bash
.SHELLFLAGS := -euo pipefail -c
.DELETE_ON_ERROR:
.DEFAULT_GOAL := help
ZRODLA := $(wildcard zdjecia/*.jpg)
MINI   := $(patsubst zdjecia/%.jpg,wynik/mini/%.webp,$(ZRODLA))

.PHONY: help wszystko czysc
help: ## lista celów (ten tekst)
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-12s %s\n", $$1, $$2}'

wszystko: wynik/raport.txt ## miniatury + raport

wynik/mini/%.webp: zdjecia/%.jpg | wynik/mini ## miniatura 400 px
	magick $< -resize 400x -quality 80 $@

wynik/mini:
	mkdir -p $@

wynik/raport.txt: $(MINI)
	du -b $^ | sort -n > $@

czysc: ## usuń wyniki
	rm -r wynik
```
```bash
make                                  # domyślny cel help:
#   help         lista celów (ten tekst)
#   wszystko     miniatury + raport
#   czysc        usuń wyniki
make -j8 --output-sync=target wszystko   # 6 miniatur + raport; wyjście każdego celu w całości, bez przeplotu
make wszystko                            # make: Nie ma nic do zrobienia w 'wszystko'.
touch zdjecia/z3.jpg && make -j8 wszystko   # przebudowana TYLKO z3.webp (1 wywołanie magick) i raport
```
Elementy, które warto kopiować do każdego `Makefile`:
- `SHELL := /bin/bash` + `.SHELLFLAGS := -euo pipefail -c` – błąd w potoku lub nieustawiona zmienna
  przerywa przepis (domyślne `sh -c` ignoruje błąd pierwszego polecenia w potoku `a | b`).
- `.DELETE_ON_ERROR:` – przy błędzie usuwa niedokończony plik celu (przepis 13).
- `| wynik/mini` – wymaganie „tylko kolejności” (order-only): katalog musi istnieć, ale zmiana jego czasu
  modyfikacji (każdy nowy plik w środku) **nie** wymusza przebudowy wszystkich miniatur (sprawdzone: po `touch wynik/mini/nowy.txt` `make -q`
  zwraca 0).
- `.DEFAULT_GOAL := help` i komentarze `## …` przy celach – `make` bez argumentów pokazuje, co umie
  projekt (agent i człowiek od razu wiedzą, czego użyć).
- `$<` (pierwsze wymaganie), `$@` (cel), `$^` (wszystkie wymagania), `$$` w przepisie = `$` dla powłoki.

### Przepis 13 — `.DELETE_ON_ERROR`: brak połowicznych plików po błędzie

```make
.DELETE_ON_ERROR:
wynik.txt:
	echo "część danych" > $@
	false
```
```
make: *** [Makefile.blad:4: wynik.txt] Błąd 1
make: *** Kasuję plik 'wynik.txt'
```
Bez tej linii `wynik.txt` z „częścią danych” zostałby, a następne `make` uznałoby cel za aktualny –
cichy błąd danych. Szczególnie ważne przy konwersjach plików, pobieraniu i eksportach.

### Przepis 14 — „czy coś jest do zrobienia?” i „dlaczego to się przebudowuje?”

```bash
make -q wszystko; echo $?        # 0 = wszystko aktualne, 1 = jest coś do zrobienia (nic nie wykonuje)
make --trace wszystko            # Makefile:16: uaktualnianie obiektu 'wynik/mini/z1.webp' ponieważ: zdjecia/z1.jpg
                                 # Makefile:22: uaktualnianie obiektu 'wynik/raport.txt' ponieważ: wynik/mini/z1.webp
make -p | grep '^MAKE_VERSION'   # MAKE_VERSION := 4.4.1 (bazy reguł i zmiennych – diagnostyka)
```
`make -q` przydaje się w CI („czy wygenerowane pliki w repozytorium są aktualne?”) i w skryptach
agenta przed kosztowną operacją (render, eksport, pobieranie danych), `--trace` – gdy
coś przebudowuje się za często (zwykle zależność od katalogu zamiast order-only albo `touch` przez inny
proces).

### Przepis 15 — tabulatory, `.RECIPEPREFIX` i zmienne dla poleceń

```bash
printf 'a:\n    echo spacje\n' > Makefile.spacje && make -f Makefile.spacje
# Makefile.spacje:2: *** brakujący separator. Stop.          ← spacje zamiast tabulatora
printf '.RECIPEPREFIX := >\na:\n> echo z prefiksem\n' > Makefile.prefiks && make -f Makefile.prefiks
# z prefiksem                                                 ← własny znak początku przepisu
```
```make
export ZMIENNA := wartosc
b:
	@echo "z make: $$ZMIENNA"                    # z make: wartosc
	@sh -c "echo w podpowloce: \$$ZMIENNA"       # w podpowloce: wartosc
```
Edytory i agenci często zamieniają tabulatory na spacje – przy generowaniu `Makefile` z kodu pisz `\t`
jawnie albo użyj `.RECIPEPREFIX`. `export` przekazuje zmienną make do środowiska poleceń; `$$` w
przepisie to dosłowny `$` dla powłoki (`$$ZMIENNA` → `$ZMIENNA`), pojedynczy `$` rozwija make.

## 5. Jakość, wydajność, limity i typowe błędy

- **`.PHONY` dla każdego celu, który nie jest plikiem** (przepis 3) — najczęstsza, cicha
  przyczyna „make nic nie robi”, trudna do zdiagnozowania bez znajomości tego mechanizmu.
- **Każda linia przepisu to nowa powłoka** (przepis 5) — `cd`, `export`, zmienne powłoki
  ustawione w jednej linii NIE przenoszą się do następnej bez `&&`/`\` albo `.ONESHELL:`
  (dyrektywa GNU Make łącząca CAŁY przepis w jedną powłokę — rozważ ją dla `Makefile` z wieloma
  liniami zależnymi od siebie, zamiast doklejać `&&` wszędzie ręcznie).
- **Wcięcie przepisu MUSI być tabulatorem**, nie spacjami — klasyczny, wieloletni irytujący
  błąd `make` (`*** missing separator`); edytory/`pliki_tekstowe` z automatyczną konwersją
  tabów na spacje potrafią to cicho złamać.
- **Błąd w przepisie zatrzymuje CAŁE budowanie domyślnie** (przepis 6) — to poprawne,
  bezpieczne zachowanie; `-` na początku linii tylko dla poleceń, których błąd naprawdę nie ma
  znaczenia.
- **`-j` bez limitu na współdzielonym serwerze** — zawsze podawaj jawną liczbę (np. `-j4`) w
  `run_program`, żeby nie zająć wszystkich rdzeni jednym zadaniem budowania obok innych usług
  produkcyjnych serwera.
- **`make` w `projekt/` (tylko do odczytu)** zapisze artefakty budowy TAM, gdzie źródła leżą —
  jeśli `projekt/` jest montowany tylko-do-odczytu (pole `projekt` w `run_program`), budowanie
  bezpośrednio tam zawiedzie na etapie zapisu pierwszego pliku wynikowego (`.o`) — skopiuj
  źródła do zapisywalnego miejsca w katalogu roboczym najpierw.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **`cmake -G "Unix Makefiles"` → `make`**: `cmake` generuje `Makefile` z opisu projektu
  (`CMakeLists.txt`), `make`/`make -jN` robi faktyczną kompilację — pełny łańcuch opisany w
  skillu `cmake`.
- **`make` → `ctest`/skrypt testowy**: typowy `Makefile` ma cel `test`, który uruchamia zestaw
  testów PO udanej kompilacji — `make test` albo `make && make test` jako pełna bramka jakości
  przed uznaniem zmiany za gotową.
- **Weryfikacja wyniku:** sprawdź ISTNIENIE i niezerowy rozmiar pliku wynikowego (`$@` z reguły
  głównej), oraz kod wyjścia `make` (0 = sukces; niezerowy = przerwane budowanie, patrz przepis
  6) — sam brak komunikatu błędu na stdout to za mało, `make -n` PRZED prawdziwym budowaniem
  (przepis 2) pomaga zweryfikować, że reguły w ogóle robią to, co się spodziewasz.

## Checklista

- [ ] Nagłówek: `SHELL := /bin/bash`, `.SHELLFLAGS := -euo pipefail -c`, `.DELETE_ON_ERROR:`, `.DEFAULT_GOAL := help`.
- [ ] Wszystkie cele niebędące plikami w `.PHONY`; katalogi wyników jako wymagania order-only (`| katalog`).
- [ ] Listy plików z `$(wildcard)`/`$(patsubst)`, nie wpisane ręcznie; reguły wzorcowe `%`.
- [ ] Równolegle: `make -j$(nproc)` – na wspólnym serwerze (32 rdzenie, inni agenci) rozsądny limit `-j8`
      i `--output-sync=target`; sprawdź, czy przepisy nie piszą do wspólnego pliku tymczasowego (wyścig).
- [ ] Sprawdzenie: `make -n` (podgląd), `make -q` (aktualność, kod wyjścia), `--trace` (przyczyny przebudowy).
- [ ] Przepisy (linie poleceń) wcięte **tabulatorem**, nie spacjami (`*** brakujący separator. Stop.`).

## Ścieżka nauki

1. Przepisy 1–3 – reguła, zmienne automatyczne, `.PHONY`.
2. Przepisy 4–7, 10 – zmienne, osobne powłoki, błędy, listy plików, reguły wzorcowe.
3. Przepisy 8–9, 11–12 – podkatalogi, równoległość, potok danych z `help`.
4. Przepisy 13–15 – bezpieczeństwo danych, diagnostyka, tabulatory i zmienne.

Zasada: `make` jest najlepszy tam, gdzie pliki powstają z plików (kompilacja, konwersje obrazów i
dźwięku, eksporty danych, generowanie dokumentacji) – opisz zależności dokładnie, a
otrzymasz przyrostowe, równoległe i powtarzalne przetwarzanie bez pisania logiki „czy już zrobione”.

## 7. Licencja

GNU Make: **GNU GPLv3+**. Wolne oprogramowanie, bez ograniczeń użycia
komercyjnego/wewnętrznego. Brak modeli, brak komponentów o licencji niekomercyjnej.
