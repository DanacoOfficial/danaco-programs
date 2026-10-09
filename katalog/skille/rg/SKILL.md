---
name: rg
description: ripgrep 15.2.0 (PCRE2) — bardzo szybkie wyszukiwanie wzorca regularnego w treści plików całego drzewa; domyślnie pomija wpisy z `.gitignore`, pliki ukryte i binarne, ma filtry typów (`-t py`), kontekst, tryb wieloliniowy i wynik `--json`. Zamiennik `grep -r` do przeszukiwania kodu. Sięgaj po ten skill przy „znajdź gdzie użyto tej funkcji/zmiennej", „przeszukaj repozytorium po wzorcu", „policz wystąpienia", „wyciągnij pasujące fragmenty (`-o`) albo je podmień (`-r`)", „lista plików zawierających X", „szukaj tylko w plikach Pythona/JS", „wzorzec wieloliniowy". Do wyszukiwania po strukturze składni użyj `ast-grep`, po nazwach plików `fd`.
license: ripgrep — MIT lub Unlicense (do wyboru) — bez ograniczeń użycia komercyjnego.
---

# rg (ripgrep) — szybkie wyszukiwanie wzorca w kodzie

## 1. Do czego służy, kiedy sięgać, a kiedy nie

`rg` przeszukuje treść plików całego drzewa katalogów regexem, równolegle i bardzo szybko. Domyślnie
zachowuje się „mądrze" pod pracę z kodem: **pomija to, co jest w `.gitignore`** (w repozytorium git),
pliki ukryte i binarne, więc wynik nie tonie w `node_modules`, `target/` czy danych. To codzienny
zamiennik `grep -r` na tym serwerze.

**Konkretnie wobec `grep -r`:** `grep -r wzorzec .` przeszuka wszystko — `node_modules`, `.git`, pliki
binarne, wagi modeli — i zaleje wynik oraz zajmie czas. `rg wzorzec` w repozytorium git od razu pomija to,
co ignoruje git, plus ukryte i binarne, i robi to równolegle. Różnica na dużym repozytorium to sekundy
kontra ułamki sekundy oraz czysty wynik kontra ściana śmieci. Do jednego pliku różnica znika — tam `grep`
jest równie dobry.

**Mocne strony:**
- Szybkość i równoległość — przeszukuje duże repozytoria w ułamkach sekundy.
- Rozsądne domyślne pomijanie (`.gitignore`, ukryte, binarne) — mniej szumu niż `grep -r`.
- Filtry typów plików (`-t py`, `-t js`) i globów (`-g '*.tsx'`) — celne zawężenie.
- Dwa silniki regex: domyślny (Rust, szybki) i **PCRE2** (`-P`) z lookaround i wstecznymi referencjami.
- Wynik `--json` (do `jq`), tryb `--files` (lista plików), `-o`/`-r` (wyciąganie i podmiana).

**Kiedy NIE używać i czym zastąpić:**
- **Wyszukiwanie po strukturze składni** (np. „wszystkie wywołania funkcji z 3 argumentami") → `ast-grep`;
  rg operuje na tekście/regex, nie na drzewie AST.
- **Szukanie plików po nazwie** → `fd` (szybkie i z tymi samymi regułami ignorowania); `rg --files` to
  daje, ale `fd` jest do tego wygodniejsze.
- **Różnica między dwiema wersjami pliku** → `difft`/`git diff`; rg znajduje wystąpienia, nie porównuje.
- **Podmiana w plikach na dysku** → rg `-r` tylko wypisuje podmianę na wyjście, **nie zapisuje**; do
  edycji w miejscu użyj `sd` albo `sed -i` (rg wskaże pliki, `sd` je zmieni).

## 2. Ścieżki na serwerze

```
rg --version        # ripgrep 15.2.0 (rev e89fff89ac) (+PCRE2)
command -v rg         # /danaco-nexus/danaco-programs/bin/rg
```

`/danaco-nexus/danaco-programs/bin/rg` to **dowiązanie** do `/danaco-nexus/danaco-programs/kod/narzedzia/rg` — pojedyncza binarka
Rust, bez zależności. Na PATH przez `sciezki.sh`. Wersja 15.2.0 zbudowana z **PCRE2** (`-P` działa).
Rejestr: `/danaco-nexus/danaco-programs/katalog/rejestr/kod.json`, dział `kod`, próba `rg --version`.

## 3. Pliki tymczasowe, cache i reguły ignorowania

- rg **nie ma cache ani plików tymczasowych** — czyta drzewo i pisze na wyjście.
- **Reguły ignorowania (kluczowe dla wyników):** `.gitignore` jest respektowane **tylko w repozytorium
  git** (gdy w drzewie jest `.git`); `.ignore` i `.rgignore` działają **zawsze**, niezależnie od gita.
  Zweryfikowano (sekcja 8). Do wyłączenia wszystkich reguł: `--no-ignore`; do przeszukania też ukrytych:
  `--hidden`; do binarnych: `--binary`/`-a`.
- Próby i dane testowe trzymaj w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`), nie w projekcie ani `~`.
- Globalny plik konfiguracyjny wskazuje zmienna `RIPGREP_CONFIG_PATH` — na tym serwerze nie ustawiaj go
  globalnie; jednorazowe opcje podawaj w wierszu poleceń.
- **Kolejność reguł ignorowania:** rg łączy `.gitignore`, `.ignore`, `.rgignore` i wpisy `-g '!…'`, przy
  czym bardziej szczegółowa/późniejsza reguła wygrywa, a `.ignore` ma pierwszeństwo przed `.gitignore`.
  Gdy plik „nie chce się znaleźć", sprawdź `rg --files` (co rg widzi) i `rg --debug` (która reguła go
  wykluczyła) — szybciej niż zgadywanie.

## 4. Przegląd opcji

| Opcja | Działanie |
|---|---|
| `-n`/`-N` | pokaż / ukryj numery linii |
| `-t TYP` / `-T TYP` | tylko / z wyłączeniem typu plików (`rg --type-list` — pełna lista) |
| `-g GLOB` | filtr globem (`-g '*.tsx'`, `-g '!**/test/**'` wyklucza) |
| `-i`/`-S`/`-s` | ignoruj wielkość / „smart case" / dopasuj wielkość |
| `-w` / `-x` | całe słowo / cała linia |
| `-F` | wzorzec dosłowny (nie regex) |
| `-P` | silnik PCRE2 (lookaround, wsteczne referencje) |
| `-o` / `-r ZAMIANA` | tylko dopasowanie / podmiana (na wyjście, nie w pliku) |
| `-l` / `--files-without-match` | tylko nazwy plików z / bez dopasowania |
| `-c` | liczba dopasowań per plik |
| `-A/-B/-C N` | kontekst po / przed / wokół |
| `-U` / `--multiline-dotall` | tryb wieloliniowy / `.` łapie też nowe linie |
| `--files` | wypisz pliki, które byłyby przeszukane (bez wzorca) |
| `--json` | wynik strukturalny (do `jq`) |
| `--hidden` / `--no-ignore` / `-a` | uwzględnij ukryte / ignoruj reguły / przeszukuj binarne |
| `--stats` | statystyki na końcu (dopasowania, pliki, czas) |
| `--replace` + `--passthru` | podmiana z wypisaniem całego pliku (podgląd zmian) |

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

Drzewo próbne: `a.py` (`def foo`, `class Bar`, `TODO`), `b.js` (`const foo`, `TODO`), `sub/c.txt`,
`node_modules/x.js` oraz `.gitignore` z `node_modules`.

### Przepis 1. Podstawowe szukanie
```bash
rg foo                 # wszystkie pliki drzewa, z pominięciem .gitignore (w repo git), ukrytych, binarnych
rg -n foo              # z numerami linii
```
Sprawdzono: w repozytorium git `rg foo` pomija `node_modules/x.js` (jest w `.gitignore`) i pokazuje
`a.py:def foo():` oraz `b.js:const foo = 2;`. Domyślne pomijanie to główna przewaga nad `grep -r`.

### Przepis 2. Tylko wybrany typ plików (`-t`)
```bash
rg -t py foo            # tylko pliki Pythona
rg -T js foo            # wszystko OPRÓCZ JS
rg --type-list | rg py  # jakie rozszerzenia obejmuje dany typ
```
Sprawdzono: `rg -t py foo` daje tylko `a.py`. Filtry typów są celniejsze i szybsze niż glob, gdy chodzi o
język; `rg --type-list` pokazuje, co obejmuje dany typ (np. `py: *.py, *.pyi`).

### Przepis 3. Filtr globem, także wykluczający (`-g`)
```bash
rg -g '*.tsx' Komponent          # tylko pliki .tsx
rg -g '!**/test/**' foo          # pomiń katalogi testów
```
`-g` przyjmuje wzorce włączające i wykluczające (`!`). Łącz kilka `-g`, gdy typ wbudowany nie pasuje
(np. własne rozszerzenia). Sprawdzono: `-g '*.py' foo` → tylko `a.py`.

### Przepis 4. Lista plików zawierających wzorzec (`-l`) i bez (`--files-without-match`)
```bash
rg -l 'TODO'                          # nazwy plików z TODO
rg --files-without-match 'licencja'   # pliki BEZ danego wzorca
```
`-l` to wejście do potoków: `rg -l 'TODO' | xargs -r wc -l`. `--files-without-match` znajduje np. pliki
źródłowe bez nagłówka licencyjnego. Sprawdzono: `rg -l foo` (w repo) → `a.py`, `b.js`.

### Przepis 5. Zliczanie wystąpień (`-c`)
```bash
rg -c TODO             # liczba dopasowań per plik
rg -c --stats TODO     # + podsumowanie zbiorcze
```
Sprawdzono: `rg -c TODO` → `a.py:1`, `b.js:1`. `--stats` dokłada liczbę dopasowań, przeszukanych plików
i czas — przydatne do oceny skali problemu (ile TODO w projekcie).

### Przepis 6. Kontekst wokół dopasowania (`-A/-B/-C`)
```bash
rg -C2 'class Bar' a.py     # 2 linie wokół
rg -A3 'def '               # 3 linie po każdej definicji
```
Sprawdzono: `rg -C1 'class Bar' a.py` pokazał linię przed i po. Kontekst jest niezbędny przy przeglądzie
wystąpień, gdzie sama linia dopasowania nie mówi wszystkiego.

### Przepis 7. Wyciąganie dopasowania i grup (`-o`, `-r`)
```bash
echo 'wersja=1.2.3' | rg -o -r '$1' 'wersja=([0-9.]+)'    # 1.2.3
rg -o -P '(?<=version: )\d+\.\d+\.\d+' plik.yaml            # sama wartość po etykiecie
```
Sprawdzono: `-o` wypisuje tylko dopasowany fragment, `-r '$1'` podmienia je na grupę — do wyciągania
wartości (wersji, ID, adresów). **`-r` NIE zapisuje do pliku**, tylko na wyjście (sekcja 1).

### Przepis 8. Reguły ignorowania: `.gitignore` tylko w repo, `.ignore` zawsze
```bash
rg foo                 # w NIE-repo: node_modules przeszukane (.gitignore nieaktywne!)
( cd repo && rg foo )  # w repo git: node_modules pominięte
echo 'node_modules/' > .ignore && rg foo    # .ignore działa też bez gita
```
Sprawdzono: bez `.git` w drzewie `.gitignore` **nie jest stosowane** (`node_modules/x.js` się pojawił);
po `git init` — jest. `.ignore`/`.rgignore` działają niezależnie od gita. To najczęstsze zaskoczenie:
„czemu rg wchodzi w node_modules" = brak repo git; rozwiązanie to `.ignore` albo `-g '!**/node_modules/**'`.

### Przepis 9. Wyłączenie reguł i wejście w ukryte/binarne
```bash
rg --no-ignore --hidden foo    # przeszukaj WSZYSTKO (też ignorowane i ukryte)
rg -uu foo                     # skrót: --no-ignore --hidden
rg -a 'wzorzec' plik.bin       # przeszukaj plik binarny jako tekst
```
`--no-ignore` znosi reguły, `--hidden` wchodzi w pliki z kropką, `-uu` łączy oba (a `-uuu` = też
binarne). Do szukania w plikach konfiguracyjnych `.env`, `.config` często potrzebne `--hidden`.

### Przepis 10. Silnik PCRE2 — lookaround i wsteczne referencje (`-P`)
```bash
printf 'foobar\nfoobaz\n' | rg -P 'foo(?!bar)'          # foobaz (negatywny lookahead)
rg -P '(\w+)\s+\1' plik.txt                              # powtórzone słowo (wsteczna referencja)
```
Sprawdzono: `-P 'foo(?!bar)'` → `foobaz`. Domyślny silnik Rust nie ma lookaround/wstecznych referencji —
włącz `-P`, gdy wzorzec ich wymaga (kosztem nieco niższej prędkości).

### Przepis 11. Wzorce wieloliniowe (`-U`)
```bash
rg -U 'def \w+\([^)]*\):\n\s+"""'          # definicja + docstring w następnej linii
printf 'a{\n b\n}\n' | rg -U 'a\{[^}]*\}'   # blok obejmujący kilka linii
```
Sprawdzono: `-U 'a\{[^}]*\}'` dopasował blok `a{…}` przez kilka linii. `--multiline-dotall` dodatkowo
każe `.` łapać nowe linie. Do wzorców przekraczających jedną linię (bloki, wieloliniowe stringi).

### Przepis 12. Lista przeszukiwanych plików (`--files`)
```bash
rg --files -t py                     # wszystkie pliki .py, które rg by przeszukał
rg --files -g '*.css' | wc -l        # ile plików CSS w projekcie (z regułami ignorowania)
```
Sprawdzono: `rg --files -t py` → `a.py`. `--files` (bez wzorca) wypisuje pliki po zastosowaniu wszystkich
reguł ignorowania i filtrów — szybka inwentaryzacja albo wejście do `xargs`.

### Przepis 13. Wynik JSON do obróbki (`--json` + `jq`)
```bash
rg --json foo | jq -rc 'select(.type=="match") | "\(.data.path.text):\(.data.line_number)"'
```
Sprawdzono: `--json` emituje strumień zdarzeń (`begin`/`match`/`end`/`summary`); filtr `select(.type==
"match")` w `jq` wyciąga ścieżkę i numer linii do dalszej automatyzacji (skill `jq`). Format stabilny, do skryptów.

### Przepis 14. Dopasowanie całego słowa / linii / dosłowne (`-w`, `-x`, `-F`)
```bash
rg -w foo              # tylko całe słowo "foo" (nie "foobar")
rg -F 'a.b.c'          # dosłownie (kropki nie jako regex)
rg -x 'import os'      # cała linia dokładnie
```
`-w` chroni przed dopasowaniem fragmentu większego identyfikatora, `-F` traktuje wzorzec dosłownie (gdy
zawiera znaki regex), `-x` wymaga dopasowania całej linii. Częste przy szukaniu konkretnej nazwy zmiennej.

### Przepis 15. Podgląd i przygotowanie podmiany (`--passthru`)
```bash
rg --passthru -N 'stara_nazwa' -r 'nowa_nazwa' plik.py    # cały plik z podmianą na wyjściu (podgląd)
rg -l 'stara_nazwa' | xargs -r sd 'stara_nazwa' 'nowa_nazwa'   # faktyczna zmiana narzędziem sd
```
`--passthru` z `-r` pokazuje **cały** plik z podmienionymi fragmentami — podgląd zmiany bez zapisu.
Do faktycznej zmiany na dysku znajdź pliki `rg -l` i podaj je `sd` (skill `sd`) albo `sed -i`.

### Przepis 16. „Smart case" i wielkość liter (`-S`, `-i`, `-s`)
```bash
rg -S Foo              # bez wielkich liter we wzorcu = ignoruj wielkość; z wielkimi = dopasuj
rg -i błąd             # zawsze ignoruj wielkość
```
`-S` (smart case) to wygodny domyślny wybór: wzorzec małymi literami szuka bez rozróżniania wielkości,
a użycie wielkiej litery włącza rozróżnianie. Dla polskich znaków `-i` działa (Unicode-aware).

### Przepis 17. Statystyki i ocena skali (`--stats`)
```bash
rg --stats 'TODO|FIXME|XXX' -t py
```
`--stats` dopisuje na końcu liczbę dopasowań, pasujących linii, przeszukanych plików i czas — szybka
metryka „ile długu technicznego" albo „jak duży jest zakres zmiany" bez ręcznego liczenia.
Alternatywy naraz podajesz przez `|` w regexie (`'TODO|FIXME|XXX'`), a nie kilkoma wywołaniami — jeden
przebieg po drzewie zamiast trzech. Do zestawień per znacznik połącz z `--count-matches` i `jq`.

### Przepis 18. Sortowanie i ograniczenie wyników (`--sort`, `-m`)
```bash
rg --sort path 'wzorzec'      # deterministyczna kolejność (do diffów wyników)
rg -m 3 'foo'                  # najwyżej 3 dopasowania per plik
```
`--sort path` wyłącza równoległość na rzecz stabilnej kolejności (przydatne, gdy wynik porównujesz między
uruchomieniami). `-m N` ogranicza dopasowania per plik — gdy interesuje tylko „czy i gdzie z grubsza".

### Przepis 19. Szukanie w konkretnych ścieżkach i przez potok
```bash
rg 'oblicz_vat' src/ lib/           # tylko w podanych katalogach
git diff --name-only | rg -f - .    # ... (patrz sekcja 6: łączenie z gitem)
kubectl logs pod | rg -i error      # rg na strumieniu (nie tylko na plikach)
```
rg przyjmuje ścieżki do zawężenia oraz czyta ze standardowego wejścia (potok) — więc filtruje też logi,
wyjście innych poleceń itp., nie tylko drzewo plików.

### Przepis 20. Szukanie w archiwach i plikach spakowanych (`-z`)
```bash
rg -z sekret plik.gz             # zajrzyj do gzip/bzip2/xz/zstd bez rozpakowywania
rg -z 'ERROR' logi/*.gz          # przeszukaj skompresowane logi
```
Sprawdzono: `-z`/`--search-zip` przeszukuje zawartość plików spakowanych (gzip, bzip2, xz, zstd, lz4) w
locie. Do bardziej złożonych źródeł (PDF, docx) użyj `--pre PROGRAM` / `--pre-glob`, które przepuszczają
plik przez zewnętrzny konwerter do tekstu przed przeszukaniem.

### Przepis 21. Własny typ plików i liczenie dopasowań (`--type-add`, `--count-matches`)
```bash
rg --type-add 'web:*.{html,css,js}' -t web 'klasa'    # własna grupa typów
printf 'foo foo\nfoo\n' | rg --count-matches foo     # 3 (wszystkie dopasowania)
printf 'foo foo\nfoo\n' | rg -c foo                  # 2 (linie z dopasowaniem)
```
Sprawdzono: `--type-add 'nazwa:glob'` tworzy grupę typów do wielokrotnego użycia z `-t`. **Uwaga na
różnicę:** `-c/--count` liczy pasujące **linie** (2), a `--count-matches` wszystkie **dopasowania** (3) —
przy wielu trafieniach w linii dają różne liczby, co łatwo pomylić w metrykach.

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `bramka` | **komplementarne**: bramka sama wyznacza pliki zmienione (git) i je testuje; rg służy do ręcznego zlokalizowania kodu przed zmianą („gdzie to jest używane") — nie zastępują się |
| `ast-grep` | gdy potrzeba dopasowania po strukturze składni, nie po tekście (wywołania, definicje) |
| `fd` | wyszukiwanie po nazwach plików z tymi samymi regułami ignorowania; `rg --files` to namiastka |
| `sd`/`sed -i` | rg lokalizuje (`-l`), sd/sed zmienia w miejscu (przepis 15) |
| `jq` | obróbka `rg --json` (przepis 13) |
| `git` | `git diff --name-only \| xargs rg wzorzec` — szukaj tylko w zmienionych plikach |
| `xargs` | `rg -l … \| xargs …` — działanie na plikach z dopasowaniem |
| `difft`/`git diff` | rg znajduje wystąpienia, difft porównuje wersje |

Typowy przegląd zmiany przed commitem: `git diff --name-only | xargs rg -n 'TODO|FIXME|console\.log|dbg!'`
— rg sprawdza tylko pliki dotknięte zmianą (te same, które policzy `bramka`), czy nie zostały w nich
znaczniki roboczej pracy albo wycieki debugowe. To tanie, ręczne uzupełnienie maszynowej bramki jakości.

## 7. Wydajność

- ripgrep jest równoległy i bardzo szybki — przeszukanie dużego repozytorium to zwykle ułamki sekundy.
  Domyślne pomijanie `.gitignore`/binarnych dodatkowo skraca czas (nie czyta `node_modules`, danych, wag modeli).
- **`-P` (PCRE2) jest wolniejszy** od domyślnego silnika — używaj tylko, gdy potrzebujesz lookaround/
  wstecznych referencji.
- `--sort path` wyłącza równoległość (stała kolejność kosztem prędkości) — włączaj tylko, gdy porównujesz wyniki.
- `--files` i `-l` są tańsze niż pełne dopasowanie z wypisaniem linii — do inwentaryzacji i potoków.
- Na strumieniu (potok) rg działa liniowo; do gigantycznych logów rozważ wcześniejsze zawężenie źródła.
- Pierwsze przeszukanie dużego drzewa może być ograniczone dyskiem (odczyt plików), kolejne są szybsze
  dzięki cache stron systemu — przy pomiarach na zimno i na ciepło spodziewaj się różnicy.
- `--threads N` ogranicza liczbę wątków, gdy dzielisz maszynę z ciężkim procesem (np. `sd-cpp`, `blender`);
  domyślnie rg bierze wszystkie rdzenie.
- Do policzenia skali problemu (`--stats`, `--count-matches`) rg jest tańszy niż wypisywanie wszystkich
  linii — używaj metryk, gdy nie potrzebujesz treści dopasowań.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| rg wchodzi w `node_modules`/`target` | brak `.git` w drzewie → `.gitignore` nieaktywne | `git init`, albo `.ignore`, albo `-g '!**/node_modules/**'` (przepis 8) |
| nie znajduje pliku `.env`/z kropką | pliki ukryte pomijane domyślnie | `--hidden` (lub `-uu`) |
| nie znajduje w pliku binarnym/minified | binarne pomijane | `-a`/`--binary` |
| `regex parse error` przy lookahead | domyślny silnik bez lookaround | `-P` (PCRE2) |
| wzorzec ze `.`/`*` łapie za dużo | traktowany jako regex | `-F` (dosłownie) albo escapowanie |
| dopasowuje fragment większego słowa | brak granicy słowa | `-w` (całe słowo) |
| wzorzec przez kilka linii nie działa | domyślnie per linia | `-U` / `--multiline-dotall` (przepis 11) |
| `-r` „nie zapisało" do pliku | `-r` wypisuje tylko na wyjście | użyj `sd`/`sed -i` do zmiany w miejscu (przepis 15) |
| różna kolejność wyników między uruchomieniami | równoległość | `--sort path` |
| `--count`/`-c` daje mniej, niż widać dopasowań | `-c` liczy linie, nie dopasowania | `--count-matches` dla wszystkich trafień (przepis 21) |
| plik `.gz`/PDF pomijany | domyślnie bez rozpakowywania/konwersji | `-z` (spakowane) albo `--pre KONWERTER` (przepis 20) |

## 9. Checklista

- [ ] Wynik zaśmiecony `node_modules`? sprawdź, czy jesteś w repo git (`.gitignore`) albo dodaj `.ignore`/`-g '!…'`.
- [ ] Zawężenie: `-t`/`-g` do właściwych plików; ścieżki katalogów jako argumenty.
- [ ] Ukryte/ignorowane potrzebne? `--hidden`/`--no-ignore`/`-uu`.
- [ ] Wzorzec z lookaround/wstecznymi ref. → `-P`; dosłowny → `-F`; całe słowo → `-w`.
- [ ] Wieloliniowy → `-U`.
- [ ] Wyciąganie wartości → `-o -r '$1'`; do skryptu → `--json` + `jq`.
- [ ] Podmiana w plikach → `rg -l` + `sd`/`sed -i` (rg sam nie zapisuje).
- [ ] Próby i dane w `$TMPDIR`, nie w projekcie ani `~`.

## 10. Ścieżka nauki

1. **Podstawa (10 min).** Przepisy 1–2, 6: szukanie, `-t`, kontekst; dlaczego mniej szumu niż `grep -r`.
2. **Zawężanie.** Przepisy 3–5, 14, 16: `-g`, `-l`/`-c`, `-w`/`-F`/`-x`, smart case.
3. **Reguły ignorowania.** Przepisy 8–9: `.gitignore` tylko w repo, `.ignore`/`.rgignore`, `--hidden`/`--no-ignore`.
4. **Regex zaawansowany.** Przepisy 7, 10–11: `-o`/`-r`, PCRE2 `-P`, wieloliniowy `-U`.
5. **Automatyzacja.** Przepisy 12–13, 15, 18: `--files`, `--json`+`jq`, podgląd/podmiana, `--sort`/`-m`.
5b. **Źródła nietekstowe i typy.** Przepisy 20–21: `-z`/`--pre`, `--type-add`, różnica `-c` vs `--count-matches`.
6. **Potok.** Przepis 19, sekcja 6: ścieżki i standardowe wejście, łączenie z `git`, `xargs`, `sd`, `ast-grep`.

## 11. Licencja

ripgrep — do wyboru **MIT** albo **Unlicense**: bez ograniczeń użycia komercyjnego, dowolna modyfikacja i
redystrybucja. Wersja 15.2.0 na tym serwerze jest zbudowana z PCRE2 (`-P` dostępne) — pełny zakres składni
regex używanej w przepisach powyżej.
