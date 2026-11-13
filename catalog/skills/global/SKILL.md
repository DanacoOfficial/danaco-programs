---
name: global
description: "GNU GLOBAL 6.6.14 (global i gtags) buduje lokalny indeks symboli kodu i odpowiada w milisekundach: gdzie jest zdefiniowana funkcja, kto ją wywołuje, jakie symbole zaczynają się od prefiksu, co jest w danym pliku. Obsługuje C, C++, Javę i PHP wbudowanym parserem, a Pythona, Go i inne języki przez Universal Ctags po ustawieniu GTAGSLABEL=native-ctags. Sięgaj po ten skill przy zleceniach: gdzie zdefiniowana jest ta funkcja, kto wywołuje ten symbol, zbuduj indeks kodu, nawiguj po cudzym repozytorium C lub C++, zaindeksuj źródła tylko do odczytu, wygeneruj statyczną przeglądarkę kodu htags. Pojedyncze szukanie tekstu to rg, dopasowanie po drzewie składni ast-grep, a wielu użytkowników i REST obsłuży opengrok-indexer."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0717
  program: global
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "6.6.14"
---

# global i gtags — lokalny indeks symboli kodu

GNU GLOBAL składa się z dwóch głównych poleceń: `gtags` buduje indeks (trzy pliki `GTAGS`, `GRTAGS`, `GPATH`), a
`global` odpowiada na pytania o symbole. Indeks powstaje w ułamku sekundy nawet dla realnych projektów, nie wymaga
serwera ani sieci, a zapytania trwają milisekundy. Opłaca się, gdy zadajesz wiele pytań o definicje i wywołania w jednym
repozytorium; do jednego pytania wystarczy `rg`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenia | `global`, `gtags`, `htags` (nakładki), GNU Global 6.6.14 |
| aliasy pakietu | `globash`, `gozilla`, `gtags-cscope`, `htags-server` |
| konfiguracja | nakładka ustawia `GTAGSCONF` na plik w katalogu programu (ścieżki przenośne, Universal Ctags) |
| parser wbudowany | C, C++, Java, PHP; precyzyjny i najszybszy |
| inne języki | `GTAGSLABEL=native-ctags` (parser wbudowany plus Universal Ctags); etykiety `pygments` nie działają |
| pliki indeksu | `GTAGS` (definicje), `GRTAGS` (odwołania), `GPATH` (ścieżki) w bieżącym katalogu albo w `GTAGSDBPATH` |

## Zasady pracy

1. **Dla źródeł tylko do odczytu buduj bazę gdzie indziej:** `gtags -C KATALOG_ZRODEL KATALOG_BAZY`, a przy
   zapytaniach ustaw `GTAGSROOT` (źródła) i `GTAGSDBPATH` (baza). Skrypt `szukaj-symbolu.sh` robi to w katalogu
   tymczasowym i niczego nie zostawia.
2. **Język wybierz etykietą.** Domyślny parser nie zna Pythona ani Go — `global -x symbol` zwraca wtedy pusty wynik
   z kodem 0. Dla repozytoriów wielojęzycznych zawsze `GTAGSLABEL=native-ctags gtags`.
3. **Odwołania (`-r`) są pełne tylko dla języków z parserem wbudowanym.** Dla Pythona i Go Universal Ctags daje
   głównie definicje; „kto wywołuje" w tych językach ustal `ast-grep` lub serwerem języka.
4. **Aktualizacja `global -u` porównuje czas modyfikacji w sekundach.** Plik zmieniony w tej samej sekundzie co indeks
   zostanie pominięty; po edycji odczekaj sekundę albo zbuduj indeks od nowa.
5. **Pliki indeksu nie należą do repozytorium.** Dopisz `GTAGS`, `GRTAGS`, `GPATH`, `HTML/` do `.gitignore` albo trzymaj
   bazę poza drzewem źródeł.
6. **Raportuj liczby.** Podawaj liczbę definicji i odwołań oraz odróżniaj deklarację od definicji i od wywołania;
   `-rx` w C pokazuje też deklarację w nagłówku.

## Procedura

1. Zbuduj indeks: `GTAGSLABEL=native-ctags gtags` w korzeniu projektu (lub `gtags -C źródła baza` dla źródeł tylko do odczytu).
2. Definicja: `global -x symbol`; odwołania: `global -rx symbol`; prefiks: `global -c prefiks`; zawartość pliku: `global -f plik`.
3. Pełny tekst w zaindeksowanych plikach: `global -g wzorzec`; lista plików w indeksie: `global -P`.
4. Po zmianach w kodzie: `global -u` (z uwagą o sekundzie).
5. Dla człowieka: `htags` generuje statyczną przeglądarkę HTML w katalogu `HTML/` (bez serwera).

## Przepisy

Drzewo próbne leży w `assets/`: `main.c` wywołuje funkcje z `narzedzia.h`, `narzedzia.c` je definiuje, `przelicznik.py`
i `serwis.go` służą do próby innych języków.

### Przepis 1: wersja i opcje

```bash przepis
global --version > wersja.txt
head -n 1 wersja.txt
global --help > pomoc.txt 2>&1
for o in --reference --completion --update --path --print; do grep -q -e "$o" pomoc.txt && echo "opcja $o"; done
# oczekiwane: global (GNU Global) 6.6.14
# oczekiwane: opcja --reference
# oczekiwane: opcja --update
```

### Przepis 2: definicja i odwołania w C

```bash przepis
mkdir drzewo && cp "$SKILL_DIR"/assets/* drzewo/ && cd drzewo
gtags
global -x oblicz_sume | awk '{print $1, $3}'
global -rx oblicz_sume | awk '{print $1, $3}'
# oczekiwane: oblicz_sume narzedzia.c
# oczekiwane: oblicz_sume main.c
# oczekiwane: oblicz_sume narzedzia.h
```

### Przepis 3: dopełnianie i symbole jednego pliku

```bash przepis
mkdir drzewo && cp "$SKILL_DIR"/assets/* drzewo/ && cd drzewo
gtags
global -c ob
global -f main.c | awk '{print $1}'
global -P | sort | tr '\n' ' '
# oczekiwane: oblicz_sume
# oczekiwane: main
# oczekiwane: main.c narzedzia.c narzedzia.h
```

### Przepis 4: Python bez etykiety jest niewidoczny, z etykietą znaleziony

```bash przepis
mkdir drzewo && cp "$SKILL_DIR"/assets/* drzewo/ && cd drzewo
gtags
echo "bez etykiety: $(global -x przelicz_na_pln | wc -l) trafień"
rm GTAGS GRTAGS GPATH
GTAGSLABEL=native-ctags gtags
echo "z etykietą: $(global -x przelicz_na_pln | wc -l) trafienie"
global -x ObsluzZadanie | awk '{print $1, $3}'
# oczekiwane: bez etykiety: 0 trafień
# oczekiwane: z etykietą: 1 trafienie
# oczekiwane: ObsluzZadanie serwis.go
```

### Przepis 5: aktualizacja przyrostowa

```bash przepis
mkdir drzewo && cp "$SKILL_DIR"/assets/* drzewo/ && cd drzewo
GTAGSLABEL=native-ctags gtags
sleep 1.2
echo 'int nowa_funkcja(void) { return 42; }' >> narzedzia.c
global -u
global -x nowa_funkcja | awk '{print $1, $3}'
# oczekiwane: nowa_funkcja narzedzia.c
```

### Przepis 6: źródła tylko do odczytu, baza w osobnym katalogu

```bash przepis
mkdir zrodla baza && cp "$SKILL_DIR"/assets/* zrodla/
chmod -R a-w zrodla
touch zrodla/probny 2> blokada.txt || echo "zapis zablokowany"
GTAGSLABEL=native-ctags gtags -C "$PWD/zrodla" "$PWD/baza"
GTAGSROOT="$PWD/zrodla" GTAGSDBPATH="$PWD/baza" global -x oblicz_sume | awk '{print $1, $3}'
ls baza | tr '\n' ' '
chmod -R u+w zrodla
# oczekiwane: zapis zablokowany
# oczekiwane: oblicz_sume zrodla/narzedzia.c
# oczekiwane: GPATH GRTAGS GTAGS
```

### Przepis 7: skrypt paczki

```bash przepis
mkdir zrodla && cp "$SKILL_DIR"/assets/* zrodla/
bash "$SKILL_DIR/scripts/szukaj-symbolu.sh" zrodla oblicz_sume > wynik.txt
cat wynik.txt | awk '{print $1, $2}' | head -n 5
ls zrodla | wc -l
# oczekiwane: definicje: 1
# oczekiwane: odwołania: 2
# oczekiwane: 5
```

### Przepis 8: symbol bez definicji i błędne użycie skryptu

```bash przepis
mkdir zrodla && cp "$SKILL_DIR"/assets/* zrodla/
bash "$SKILL_DIR/scripts/szukaj-symbolu.sh" zrodla nie_ma_takiego > wynik.txt || echo "kod=$?"
head -n 1 wynik.txt
bash "$SKILL_DIR/scripts/szukaj-symbolu.sh" /nie/ma/takiego/katalogu x > /dev/null 2>&1 || echo "kod=$?"
# oczekiwane: kod=1
# oczekiwane: definicje: 0
# oczekiwane: kod=2
```

### Przepis 9: statyczna przeglądarka htags

```bash przepis
mkdir drzewo && cp "$SKILL_DIR"/assets/* drzewo/ && cd drzewo
gtags
htags > htags.log 2>&1
test -f HTML/index.html && test -f HTML/style.css && echo "przeglądarka gotowa"
ls HTML | grep -c html
# oczekiwane: przeglądarka gotowa
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pusty wynik z kodem 0 dla Pythona lub Go | domyślny parser ich nie zna | `GTAGSLABEL=native-ctags` przy budowie indeksu |
| `gtags` kończy się błędem zapisu | źródła tylko do odczytu | `gtags -C źródła baza` plus `GTAGSROOT`, `GTAGSDBPATH` |
| `global -u` nie widzi nowej funkcji | zmiana w tej samej sekundzie co indeks | odczekaj sekundę albo przebuduj indeks |
| `-rx` w C pokazuje też deklarację | deklaracja w nagłówku jest odwołaniem | odfiltruj plik `.h` albo traktuj jako deklarację |
| `htags` kończy się kodem 1 z komunikatem o `style.css` | program ma zaszytą ścieżkę `/usr/share/global/gtags/style.css`, której tu nie ma | nakładka `bin/htags` dokłada `style.css` z programu do `HTML/` (lub katalogu z argumentu) i zwraca 0; wołaj nakładkę, nie `kod/gnu-global/program/usr/bin/htags` |
| zapytanie z innego katalogu nic nie zwraca | brak `GTAGSROOT` i `GTAGSDBPATH` | ustaw obie zmienne albo `cd` do korzenia |
| etykiety `pygments` nie działają | brak skryptu parsera w zaszytej ścieżce | `native-ctags` |
| `global -x main` w Go zwraca też `package main` | wyjątek w etykiecie ctags: słowo kluczowe w deklaracji pakietu traktowane jak symbol | odfiltruj wynik po rodzaju symbolu albo po pliku |

Dodatkowe: `references/labels-languages-and-htags.md`.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/labels-languages-and-htags.md](references/labels-languages-and-htags.md) | gdy dobierasz etykietę parsera, ustalasz obsługiwane języki, używasz htags albo opcji spoza podstawowych |
| [scripts/szukaj-symbolu.sh](scripts/szukaj-symbolu.sh) | gdy chcesz jednym poleceniem znaleźć definicję i odwołania symbolu bez zapisu w drzewie źródeł |
| [assets/main.c](assets/main.c) | gdy ćwiczysz wyszukiwanie wywołań funkcji w C |
| [assets/narzedzia.c](assets/narzedzia.c) | gdy ćwiczysz wyszukiwanie definicji w C |
| [assets/narzedzia.h](assets/narzedzia.h) | gdy ćwiczysz różnicę między deklaracją a definicją |
| [assets/przelicznik.py](assets/przelicznik.py) | gdy ćwiczysz indeksowanie Pythona przez Universal Ctags |
| [assets/serwis.go](assets/serwis.go) | gdy ćwiczysz indeksowanie Go przez Universal Ctags |
| [references/tool-selection-measurement.md](references/tool-selection-measurement.md) | gdy wybierasz narzędzie do szukania w kodzie albo liczysz użycia funkcji (rg: 43 trafienia, ast-grep: 15 prawdziwych wywołań) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `global` · danaco-id-0717 · plik `SKILL.md`
