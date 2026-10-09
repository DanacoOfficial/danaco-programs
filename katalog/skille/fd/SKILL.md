---
name: fd
description: "fd 10.5.0 — wyszukiwanie plików i katalogów po nazwie (regex, glob, stały tekst), rozszerzeniu, typie, rozmiarze, dacie zmiany i właścicielu; w repozytorium git pomija wpisy z .gitignore i ukryte; -x/-X uruchamia polecenie dla wyników (z {/} {//} {.} {/.}), --format, -q do warunków w skryptach, --prune, --ignore-contain. Obowiązkowy dla pracy z kodem na tym serwerze. Użyj, gdy pada „znajdź pliki .py/.svg w projekcie”, „co zmieniło się w ostatnich dniach”, „duże pliki do sprzątnięcia”, „puste katalogi”, „wykonaj polecenie na każdym znalezionym pliku”, „zamień tekst w plikach tego typu” (fd -X sd). Treść plików → rg; sama lista plików w ogromnym drzewie → rg --files albo fd -j 4 (na 32 rdzeniach domyślne wątki spowalniają fd)."
license: MIT lub Apache-2.0 (do wyboru) — bez ograniczeń użycia komercyjnego.
---

# fd — szybkie wyszukiwanie plików

## 1. Do czego służy, kiedy sięgać, a kiedy nie

`fd` (Rust) przechodzi drzewo katalogów równolegle i wypisuje wpisy, których **nazwa** pasuje do wzorca
(domyślnie wyrażenie regularne, `-g` glob, `-F` stały tekst). Ma rozsądne ustawienia domyślne:
- pomija pliki i katalogi ukryte (w tym `.git/`, `.env`, `.config/`);
- w repozytorium git pomija to, co jest w `.gitignore`, `.ignore`, `.fdignore`;
- wielkość liter: „smart case” — wzorzec małymi literami ignoruje wielkość, z wielką literą — nie.

Rejestr oznacza `fd` jako obowiązkowy dla działów `kod`, `web` i pracy równoległej: do orientacji
w repozytorium, list plików dla lintera, testów i skryptów wsadowych.

Kiedy sięgać: pliki po rozszerzeniu/nazwie w repozytorium, pliki zmienione niedawno, duże pliki, puste
katalogi, pliki wykonywalne, lista wejść dla innego programu (`-X`), wsadowe przetwarzanie (`-x`).

Kiedy NIE — i czym to zrobić na tym serwerze:

| Zadanie | Narzędzie | Uwagi (sprawdzone 29.09.2026) |
|---|---|---|
| szukanie w **treści** plików | `rg` (ripgrep 15.2.0, skill `rg`) | `fd` patrzy tylko na nazwy |
| sama lista plików w ogromnym drzewie | `rg --files -g '*.js'` | 94 577 plików w 49 ms; `fd` domyślnie 510 ms (rozdz. 7) |
| testy POSIX: `-perm`, `-newer PLIK`, `-inum`, złożone `-o`/`-a` | `find` | bogatszy język warunków |
| zamiana tekstu w znalezionych plikach | `fd … -X sd 'stare' 'nowe'` (przepis 12) | `sd` 1.0.0 |
| szukanie po zawartości archiwów, metadanych zdjęć | `7z l`, `exiftool -r` | `fd` nie zagląda do środka |
| lista plików śledzonych przez git | `git ls-files` | uwzględnia indeks, nie system plików |

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `fd` → `/danaco-nexus/danaco-programs/bin/fd` (dowiązanie) → `/danaco-nexus/danaco-programs/kod/narzedzia/fd` |
| Wersja | `fd --version` → `fd 10.5.0` |
| Wpis w rejestrze | `/danaco-nexus/danaco-programs/katalog/rejestr/kod.json`, `"polecenie": "fd"`, `"obowiazkowy_dla": ["kod", "web", "praca-rownolegla"]` |
| Wywołanie z rejestru | `fd -e py -E node_modules --changed-within 2d test src/` |
| Globalny plik wykluczeń | `$XDG_CONFIG_HOME/fd/ignore`, a bez tej zmiennej `~/.config/fd/ignore` — nie istnieje; `~` jest zamknięty, więc wykluczenia trzymaj w projekcie (`.fdignore`) albo podawaj `--ignore-file` |
| Nazwa w Debianie | `fdfind` — tu niepotrzebna, w PATH jest `fd` |

## 3. Pliki tymczasowe i cache

`fd` niczego nie zapisuje ani nie buforuje. Na dysku pracuje tylko polecenie z `-x`/`-X`. Próby
i drzewa testowe twórz w `$TMPDIR` = `/danaco-nexus/danaco-cache/konta/$USER/tmp`. Uwaga przy sprzątaniu:
`fd` domyślnie **nie widzi** `.ruff_cache`, `.pytest_cache`, `node_modules` (ukryte lub ignorowane) —
do szukania takich śmieci używaj `-u` (przepis 9).

## 4. Przegląd opcji

| Opcja | Znaczenie |
|---|---|
| `WZORZEC [ŚCIEŻKI…]` | regex dopasowany do nazwy; bez wzorca — wszystko |
| `-g` / `-F` / `--regex` | glob / stały tekst / regex (domyślnie) |
| `-s` / `-i` | wielkość liter rozróżniana / ignorowana (domyślnie smart case) |
| `-p, --full-path` | wzorzec dopasowany do całej ścieżki |
| `--and WZORZEC` | dodatkowy warunek na nazwę (wszystkie muszą pasować) |
| `-e EXT` | rozszerzenie (powtarzalne) |
| `-t f\|d\|l\|x\|e\|s\|p` | plik, katalog, dowiązanie, wykonywalny, pusty, gniazdo, potok |
| `-S +1M`, `-S -10b`, `-S 10k` | rozmiar większy/mniejszy/równy (b, k, m, g, ki, mi…) |
| `--changed-within 2d`, `--changed-before 2026-09-01` | data modyfikacji (czas trwania lub data) |
| `-o, --owner użytkownik:grupa` | właściciel (`!` neguje) |
| `-H`, `-I`, `-u` | ukryte; bez reguł ignorowania; oba naraz |
| `--no-require-git` | stosuj `.gitignore` także poza repozytorium git |
| `--no-ignore-vcs`, `--no-ignore-parent`, `--ignore-file PLIK`, `--ignore-contain NAZWA` | szczegółowe reguły ignorowania; `--ignore-contain` pomija katalogi zawierające wpis o danej nazwie |
| `-E GLOB` | wyklucz (powtarzalne, ważniejsze od innych reguł) |
| `--prune` | nie wchodź do katalogów, które same pasują do wzorca |
| `-d N`, `--min-depth N`, `--exact-depth N` | głębokość |
| `-L, --follow`, `--one-file-system` | dowiązania do katalogów; bez przechodzenia na inne systemy plików |
| `-x CMD`, `-X CMD`, `--batch-size N` | polecenie dla każdego wyniku (równolegle) / raz dla wszystkich (w partiach); `--batch-size` **przed** `-X` |
| symbole w `-x`/`-X`/`--format` | `{}` ścieżka, `{/}` nazwa, `{//}` katalog, `{.}` bez rozszerzenia, `{/.}` nazwa bez rozszerzenia |
| `--format SZABLON` | własny format wyniku |
| `-0`, `--strip-cwd-prefix[=always\|never\|auto]` | separator NUL; prefiks `./` (dodawany przy `-x`, `-X`, `-0`) |
| `-a`, `-l` | ścieżki bezwzględne; lista jak `ls -l` |
| `--max-results N`, `-q` (`--has-results`) | limit wyników; tylko kod wyjścia (0 = jest wynik, 1 = brak) |
| `-j N` | wątki (domyślnie liczba rdzeni = 32) |
| `-C KATALOG`, `--search-path ŚCIEŻKA` | katalog bazowy; wiele ścieżek startowych |
| `-c never\|always`, `--hyperlink`, `--show-errors` | kolory, odnośniki terminala, błędy dostępu |

### Tłumaczenie z `find`

| `find` | `fd` | Różnica |
|---|---|---|
| `find . -name '*.py'` | `fd -e py` | fd pomija ukryte i ignorowane |
| `find . -iname '*logo*'` | `fd logo` (smart case) / `fd -i Logo` | — |
| `find . -path '*src/sub*'` | `fd -p 'src/sub'` | regex zamiast wzorca powłoki |
| `find . -type d` / `-type l` | `fd -t d` / `fd -t l` | — |
| `find . -empty` | `fd -t e` | — |
| `find . -executable -type f` | `fd -t x` | — |
| `find . -size +1M` | `fd -S +1M` | — |
| `find . -mtime -2` | `fd --changed-within 2d` | także daty bezwzględne |
| `find . -maxdepth 2` | `fd -d 2` | — |
| `find . -name '*.py' -exec wc -l {} +` | `fd -e py -X wc -l` | — |
| `find . -name '*.py' -exec wc -l {} \;` | `fd -e py -x wc -l` | fd uruchamia równolegle |
| `find . -print0 \| xargs -0 …` | `fd -0 \| xargs -0 …` | fd dodaje `./` przy `-0` |
| `find . -newer PLIK`, `-perm`, `-inum` | brak odpowiednika | zostań przy `find` |

Kod wyjścia: `fd` kończy się 0 także wtedy, gdy nic nie znalazł (sprawdzone) — do warunków służy `-q`.
Zły argument daje komunikat, np. `[fd error]: 'zle' is not a valid date or duration.`

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

Drzewo testowe (repozytorium git z `.gitignore`: `node_modules/`, `build/`):

```bash
P="$TMPDIR/fd-proba/repo"; mkdir -p "$P" && cd "$P" && git init -q .
mkdir -p src/sub assets node_modules/pakiet pusty_katalog .config build "moje dokumenty"
printf 'print(1)\n' > src/a.py; printf 'x=1\n' > src/b_test.py; printf 'y=2\n' > src/sub/c.py; printf 'z\n' > src/sub/test_d.py
printf 'js\n' > node_modules/pakiet/index.js; printf '<svg/>\n' > assets/logo.svg; printf 'PNG\n' > assets/Logo.PNG
printf 'k=v\n' > .env; printf 'cfg\n' > .config/app.toml; printf 'bin\n' > build/wynik.o
printf 'raport\n' > "moje dokumenty/raport roczny.txt"; head -c 2000000 /dev/zero > src/duzy.log
touch -d '3 days ago' src/sub/c.py; printf '#!/bin/sh\necho hi\n' > src/uruchom.sh; chmod +x src/uruchom.sh
printf 'node_modules/\nbuild/\n' > .gitignore
```

### Przepis 1. Domyślne wyszukiwanie i co jest pomijane

```bash
fd
# assets/ assets/Logo.PNG assets/logo.svg moje dokumenty/ … src/uruchom.sh
# brak: node_modules/, build/ (.gitignore), .env, .config/, .git/ (ukryte)
fd -H | grep -c '^\.git/'      # 54 — z -H pojawia się CAŁA zawartość katalogu .git
fd -H -E .git                  # ukryte pliki projektu bez wnętrza .git
```

`.git/` nie jest wykluczany osobną regułą — znika tylko dlatego, że jest ukryty. Przy `-H` zawsze dodawaj
`-E .git`.

### Przepis 2. `.gitignore` poza repozytorium

```bash
cp -r src node_modules .gitignore ../bez-git/ && cd ../bez-git
fd -e js                       # node_modules/pakiet/index.js   ← .gitignore NIE działa poza gitem
fd -e js --no-require-git      # (pusto) — reguły zastosowane
```

Katalogi robocze w `$TMPDIR` i kopie projektów bez `.git` zachowują się inaczej niż repozytorium —
w skryptach, które mają pominąć `node_modules`, podawaj `-E node_modules` jawnie.

### Przepis 3. Rozszerzenie, typ, wielkość liter

```bash
fd -e py                       # src/a.py src/b_test.py src/sub/c.py src/sub/test_d.py
fd -t d                        # assets/ moje dokumenty/ pusty_katalog/ src/ src/sub/
fd -t e                        # pusty_katalog/   (puste katalogi i pliki)
fd -t x                        # src/uruchom.sh   (wykonywalne)
fd logo                        # assets/Logo.PNG assets/logo.svg   (smart case)
fd Logo                        # assets/Logo.PNG
fd -i LOGO                     # oba
```

### Przepis 4. Nazwa a pełna ścieżka

```bash
fd '^src'                      # src/        ← wzorzec dotyczy NAZWY wpisu
fd -p 'src/sub'                # src/sub/ src/sub/c.py src/sub/test_d.py
fd -e py --and test            # src/b_test.py src/sub/test_d.py
fd -F '(1)'                    # stały tekst — bez interpretacji nawiasów
```

### Przepis 5. Data zmiany i rozmiar

```bash
fd -e py --changed-within 1d   # src/a.py src/b_test.py src/sub/test_d.py
fd -e py --changed-before 2d   # src/sub/c.py (touch -d '3 days ago')
fd -S +1M                      # src/duzy.log
fd -t f -S -10b                # pliki mniejsze niż 10 bajtów
```

Czas podaje się jako trwanie (`30min`, `2h`, `2d`, `2weeks`) albo datę (`2026-09-01`, `'2026-09-01 10:00:00'`).

### Przepis 6. Polecenie dla wyników: `-x` i `-X` z symbolami

```bash
fd -e py -x echo '{} | {/} | {//} | {.} | {/.}'
# ./src/a.py | a.py | ./src | src/a | a
fd -e py -X wc -l                          # jedno wywołanie: … 4 total
fd -e py --batch-size 2 -X echo PARTIA     # PARTIA ./testy/test_db.py ./src/sub/test_d.py (po 2 pliki)
fd -e py -X echo PARTIA --batch-size 2     # [fd error]: Command not found: --batch-size  ← opcja po -X to już polecenie
```

`-x` uruchamia polecenia **równolegle** (kolejność dowolna, `-j 1` = po kolei); `-X` — raz z całą listą
(dzielone tylko przy limicie długości linii lub `--batch-size`). Symbole pozwalają np. zmieniać
rozszerzenie: `fd -e png -x vips copy {} {.}.webp`.

### Przepis 7. Nazwy ze spacjami

```bash
fd -e txt | xargs wc -c                        # wc: moje: No such file or directory
fd -e txt -0 | xargs -0 -I{} wc -c "{}"        # 7 ./moje dokumenty/raport roczny.txt
fd -e txt -X wc -c                             # -X przekazuje nazwy bez rozbijania
```

### Przepis 8. Własny format i kod wyjścia w skryptach

```bash
fd -e py --format '{/.} w katalogu {//}'       # a w katalogu src / c w katalogu src/sub …
fd -q -e rs; echo $?                           # 1 — brak plików Rust
fd -q -e py && echo "projekt Pythona"          # 0 → komunikat
fd -e py --max-results 1                       # pierwszy znaleziony (np. szybki test obecności)
```

### Przepis 9. Sprzątanie: ignorowane i ukryte śmieci

```bash
fd -u -t d '^(__pycache__|\.pytest_cache|\.ruff_cache|\.mypy_cache)$'   # pokaż katalogi pamięci podręcznej
fd -u -t d '^node_modules$' --prune -X du -sh                          # rozmiar każdego node_modules (bez wchodzenia głębiej)
fd -u -S +100M -t f                                                    # bardzo duże pliki, także ignorowane
fd -t e -E .git                                                        # puste katalogi do usunięcia
```

Najpierw lista, potem usuwanie (`… -X rm -r`) dopiero po obejrzeniu. Pamięci podręczne programów na tym
serwerze powinny i tak trafiać do `/danaco-nexus/danaco-cache` (zmienne w `/etc/profile.d/51-danaco-cache.sh`).

### Przepis 10. Katalogi, które same pasują: `--prune`

```bash
mkdir -p testy && touch testy/test_api.py testy/test_db.py
fd test          # src/b_test.py src/sub/test_d.py testy/ testy/test_api.py testy/test_db.py
fd test --prune  # src/b_test.py src/sub/test_d.py testy/   ← bez zawartości pasującego katalogu
```

### Przepis 11. Wykluczenia projektu i katalogi z pamięcią podręczną

```bash
printf '*.log\n' > .fdignore; fd -e log      # (pusto) — plik w katalogu działa jak .gitignore dla fd
fd -e log --no-ignore                        # src/duzy.log
mkdir -p cache-dir && touch cache-dir/CACHEDIR.TAG cache-dir/dane.bin
fd dane                                      # cache-dir/dane.bin
fd dane --ignore-contain CACHEDIR.TAG        # (pusto) — pominięty katalog oznaczony jako cache
```

`CACHEDIR.TAG` zostawiają w katalogach pamięci podręcznej narzędzia zgodne z tym standardem (np. ruff —
plik jest w `$RUFF_CACHE_DIR`); `--ignore-contain CACHEDIR.TAG` odcina takie katalogi bez znajomości nazw.

### Przepis 12. Znajdź i zmień: `fd` + `sd`, `rg`, `ruff`

```bash
fd -e py -X sd 'print\(1\)' 'print("jeden")'   # zamiana w miejscu we wszystkich .py
fd -e py -X rg -l 'jeden'                      # ./src/a.py — kontrola
fd -e py -X ruff check --quiet                 # lint tylko znalezionych plików
fd -e py --changed-within 10min -X git diff --stat --   # co się zmieniło
```

Zawsze pod kontrolą wersji (`git diff` przed commitem) — `sd` zmienia pliki bez kopii.

### Przepis 13. Głębokość, katalog bazowy, wiele ścieżek

```bash
fd -e py --exact-depth 3                  # src/sub/c.py src/sub/test_d.py
fd -e py --min-depth 2                    # bez plików z katalogu głównego
fd -C src -e py                           # a.py b_test.py sub/c.py … (ścieżki względem src/)
fd -e py --search-path src/sub --search-path assets
fd -e py -l | head -2                     # -rw-rw-r-- 1 admin admin 9 … ./src/a.py
```

### Przepis 14. Właściciel plików (współdzielony serwer)

```bash
fd -e py -o admin | wc -l                 # 4 — pliki konta admin
fd -e py -o root  | wc -l                 # 0
fd -t f -o '!root' . /danaco-nexus/danaco-programs/katalog/skille/ninja   # (pusto) — wszystkie pliki należą do root
```

Przydatne przy sprawdzaniu, czy zapis nie zmienił właściciela plików we wspólnych katalogach.

### Przepis 15. Równoległość `-x` pod kontrolą i automatyczne `{}`

```bash
fd -e py -j 1 -x sh -c 'sleep 0.3' {}     # 6 plików po kolei: 1,82 s
fd -e py -j 3 -x sh -c 'sleep 0.3' {}     # po 3 naraz: 0,61 s
fd -e py -x sh -c 'sleep 0.3' {}          # wszystkie naraz (do 32): 0,31 s
fd -e py -x sleep 0.3
# sleep: invalid time interval './src/a.py'   ← bez symbolu fd DOKLEJA ścieżkę na końcu polecenia
```

`-j` ogranicza liczbę jednocześnie wykonywanych poleceń — przy ciężkich zadaniach (ffmpeg, vips,
kompresja) ustaw `-j 4`–`8`, żeby nie zająć wszystkich rdzeni współdzielonego serwera. Jeśli polecenie
nie ma `{}`, fd dopisuje ścieżkę jako ostatni argument.

### Przepis 16. Dowiązania symboliczne i skrypty powłoki

```bash
ln -sf src/a.py link-ok; ln -sf nie-ma-takiego link-zly
fd -t l                 # link-ok link-zly
fd -L -t l              # link-zly   ← z --follow działające dowiązania stają się plikami, zostają zepsute
fd -e sh -X shellcheck  # lint wszystkich skryptów: SC2086 (info): Double quote to prevent globbing …
```

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `rg` | treść plików: `fd -e ts -X rg -n 'TODO'`; szybka lista: `rg --files -g '*.ts'` |
| `sd` | zamiana tekstu w znalezionych plikach (przepis 12) |
| `ruff`, `shellcheck`, `shfmt`, `prettier` | lint i formatowanie wybranych plików: `fd -e sh -X shellcheck` |
| `vips`, `oxipng`, `ffmpeg` | wsady mediów: `fd -e png -x oxipng -o 4 {}`, `fd -e jpg -x vipsthumbnail {} -s 400 --path 'min_%s.webp'` |
| `7z`, `du`, `tar` | archiwa i rozmiary: `fd -e log -X du -ch`, `fd -e log -X 7z a logi.7z` |
| `watchexec` | reakcja na zmiany plików (fd tylko wylicza) |
| `git` | `fd --changed-within` jako szybki przegląd plików roboczych, także nieśledzonych |
| `bramka` | sama wybiera pliki dotknięte zmianą z gita; `fd` przydaje się do ręcznych przebiegów na wybranym podzbiorze (`fd -e py -X ruff check`) |

## 7. Wydajność

Pomiar `hyperfine` na `/danaco-nexus/danaco-programs/kod/node/lib/node_modules` (94 598 plików `.js`, dane w pamięci
podręcznej systemu plików, 32 rdzenie, obciążenie serwera 12–23):

| Polecenie | Czas | Czas systemowy |
|---|---|---|
| `fd -u -e js .` (domyślnie 32 wątki) | 510 ms | 12,5 s |
| `fd -u -e js -j 16 .` | 563 ms | 7,5 s |
| `fd -u -e js -j 8 .` | 333 ms | 1,7 s |
| `fd -u -e js -j 4 .` | 220 ms | 0,4 s |
| `fd -u -e js -j 2 .` | 229 ms | 0,2 s |
| `fd -u -e js -j 1 .` | 307 ms | 0,2 s |
| `find … -name '*.js'` | 203 ms | 0,1 s |
| `rg --files -uu -g '*.js' …` | 49 ms | 0,2 s |

Wnioski:
- Na tym serwerze domyślna liczba wątków szkodzi: 32 wątki walczą o blokady jądra (12,5 s czasu
  systemowego na 0,5 s pracy). Przy dużych drzewach podawaj `-j 4` (albo `-j 2`).
- Dla samej listy plików po wzorcu najszybszy jest `rg --files -g` (tu 4× szybszy od `find`).
- W typowym repozytorium (setki–tysiące plików) różnice są pomijalne; liczy się wygoda składni.
- `-x` uruchamia polecenia równolegle na wszystkich rdzeniach — przy ciężkich poleceniach
  (kompresja, konwersja wideo) ogranicz `-j`.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `fd -H` wypisuje setki plików z `.git/` | `.git` ukrywa tylko reguła „ukryte” | `fd -H -E .git` |
| `node_modules` pojawia się w wynikach | katalog nie jest repozytorium git — `.gitignore` nieaktywny | `--no-require-git` albo `-E node_modules` |
| nie ma `.env`, `.eslintrc`, `.github/` | ukryte domyślnie pominięte | `-H` (z `-E .git`) |
| nie widać plików z `build/`, `dist/` | `.gitignore` | `-I` lub `-u` |
| `'^src'` nie znajduje plików w `src/` | wzorzec dotyczy nazwy, nie ścieżki | `-p` albo `fd . src/` |
| `[fd error]: Command not found: --batch-size` | opcja po `-X` stała się częścią polecenia | opcje `fd` przed `-x`/`-X` |
| `wc: moje: No such file or directory` w potoku | spacje w nazwach i `xargs` bez NUL | `-0 \| xargs -0` albo `-X` |
| wyniki w innej kolejności przy każdym uruchomieniu | wyszukiwanie i `-x` są równoległe | `\| sort`, `-j 1` dla `-x` |
| `fd` wolniejszy niż `find` na dużym drzewie | 32 wątki, rywalizacja w jądrze | `-j 4`; lista plików — `rg --files` |
| `{}` zaczyna się od `./` | prefiks dodawany przy `-x`, `-X`, `-0` | `--strip-cwd-prefix` |
| `fd` nie reaguje na `~/.config/fd/ignore` | `~` zamknięty, plik nie istnieje | `.fdignore` w projekcie lub `--ignore-file` |
| wzorzec z `(`, `+`, `.` dopasowuje za dużo | regex | `-F` (stały tekst) lub `-g` (glob) |

## 9. Checklista

- [ ] Wzorzec: regex (domyślnie), `-g` dla `*.ext`, `-F` dla dosłownego tekstu; `-p` dla ścieżek.
- [ ] Świadomie: ukryte (`-H -E .git`), ignorowane (`-I`/`-u`), poza gitem `--no-require-git`.
- [ ] Destrukcyjne operacje: najpierw lista i `| wc -l`, potem `-X rm`/`-X sd` pod kontrolą git.
- [ ] Nazwy ze spacjami: `-0 | xargs -0` lub `-X`.
- [ ] Opcje `fd` przed `-x`/`-X`; `--batch-size` przed `-X`.
- [ ] Duże drzewa: `-j 4` albo `rg --files`; ciężkie `-x` z ograniczonym `-j`.
- [ ] W skryptach warunki przez `-q`, format przez `--format`.

## 10. Ścieżka nauki

1. **Podstawy (10 min).** Przepisy 1, 3: domyślne filtry, `-e`, `-t`, smart case; porównaj z `find`.
2. **Reguły ignorowania.** Przepisy 1–2, 11: ukryte, `.gitignore` w i poza gitem, `.fdignore`,
   `--ignore-contain`.
3. **Precyzja.** Przepisy 4–5, 10, 13: pełna ścieżka, `--and`, `-F`, daty, rozmiary, `--prune`, głębokość.
4. **Działanie na wynikach.** Przepisy 6–8, 12: `-x`/`-X`, symbole, `--format`, `-q`, łączenie z `sd`,
   `rg`, `ruff`.
5. **Utrzymanie serwera.** Przepisy 9, 14: śmieci w projektach, duże pliki, właściciele plików.
6. **Wydajność.** Rozdział 7: pomiar `hyperfine` na własnym drzewie, dobór `-j`, `rg --files`.

## 11. Licencja

fd — MIT lub Apache-2.0 (do wyboru). Program nie łączy się z siecią.
