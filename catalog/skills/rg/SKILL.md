---
name: rg
description: "Przeszukuje treść plików całego drzewa wyrażeniem regularnym (ripgrep 15.2.0 z PCRE2): równolegle, z pominięciem wpisów .gitignore, plików ukrytych i binarnych, z filtrami typów (-t py), globami, kontekstem, trybem wieloliniowym, wyciąganiem grup (-o -r) i wynikiem --json. Używaj zawsze, gdy trzeba znaleźć tekst, nazwę funkcji, znacznik HACK albo konfigurację w repozytorium lub katalogu, policzyć wystąpienia, wypisać pliki zawierające wzorzec albo przefiltrować log — zamiast grep -r, także gdy użytkownik mówi tylko „znajdź, gdzie to jest”. Pliki ripgrep dla linux-arm64, macOS i Windowsa są w katalogu rg-targets."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/rg), offline, bez okna; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0849
  program: rg
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "15.2.0"
---

# rg — wyszukiwanie wzorca w treści plików

ripgrep przechodzi drzewo równolegle i dopasowuje wyrażenie regularne wiersz po wierszu. Domyślnie
pomija to, co pomija git (`.gitignore`, `.ignore`, `.rgignore`), pliki ukryte i binarne — dlatego
w repozytorium wynik nie tonie w `node_modules`, `target/` ani w danych. Niczego nie zapisuje
i nie ma pamięci podręcznej. Wersja na serwerze ma PCRE2 (`-P`).

## Kiedy sięgać, a kiedy po inny program

- Tekst, identyfikator, znacznik, adres, klucz konfiguracji w drzewie plików — `rg`.
- Pliki po nazwie, rozszerzeniu, dacie, rozmiarze — `fd` (`rg --files` to tylko namiastka).
- Konstrukcja składni (wywołanie z dwoma argumentami, `==` tylko w kodzie, nie w napisach) —
  `ast-grep`; dla języków bez gramatyki — `comby`.
- Wiele zapytań po tym samym ogromnym zbiorze repozytoriów — indeks `zoekt`.
- Zamiana w plikach — `rg` tylko wskazuje pliki (`-l`), zmienia `sd`; `rg -r` niczego nie zapisuje.
- Jeden mały plik albo strumień — `grep` wystarczy, różnica znika.

## Zasada pierwsza: zawsze podawaj ścieżkę

Bez ścieżki rg sprawdza, czy standardowe wejście jest terminalem. W skrypcie, potoku i w sesji
agenta zwykle nie jest — wtedy rg czyta stdin zamiast katalogu. Z pustym potokiem kończy się kodem 1
bez trafień, choć pliki zawierają wzorzec. Pisz `rg wzorzec .` albo `rg wzorzec src/`.

Kody wyjścia: 0 — są trafienia, 1 — brak trafień, 2 — błąd (np. zły regex). W `set -e` dopisz
`|| true` tam, gdzie brak trafień jest dopuszczalny.

## Sposób użycia

Reguły ignorowania działają tylko w repozytorium git; poza nim `.gitignore` jest zwykłym plikiem.

```bash przepis
mkdir -p src node_modules/x
printf 'def foo():\n    pass  # HACK\n' > src/a.py
printf 'const foo = 2; // HACK\n' > src/b.js
printf 'foo\n' > node_modules/x/i.js
printf 'node_modules/\n' > .gitignore
echo "bez gita: $(rg -l foo . | wc -l) pliki"
git init -q
echo "w repozytorium: $(rg -l foo . | wc -l) pliki"
rg -n -t py foo .
# oczekiwane: bez gita: 3 pliki
# oczekiwane: w repozytorium: 2 pliki
# oczekiwane: ./src/a.py:1:def foo():
```

Poza gitem wyklucz katalogi jawnie: `-g '!node_modules'` albo plik `.ignore` (działa zawsze).
Pełne przeszukanie: `-uu` (= `--no-ignore --hidden`), `-uuu` dodaje pliki binarne. Uwaga:
`--hidden` wchodzi także do `.git/` — dodaj `-g '!.git'`.

### Wyciąganie wartości, PCRE2, wiele wierszy

```bash przepis
echo 'wersja=1.2.3' | rg -o -r '$1' 'wersja=([0-9.]+)'
printf 'foobar\nfoobaz\n' | rg -P 'foo(?!bar)'
printf 'foobar\n' | rg 'foo(?!bar)' 2>&1 | rg -o 'look-around.*not supported' || true
printf 'a{\n b\n}\n' | rg -U -c 'a\{[^}]*\}'
# oczekiwane: 1.2.3
# oczekiwane: foobaz
# oczekiwane: look-around, including look-ahead and look-behind, is not supported
```

Domyślny silnik (Rust) nie ma lookaround ani odwołań wstecznych (`\1`) — wtedy `-P`, kosztem
prędkości. `-U` pozwala dopasować przez granice wierszy, `--multiline-dotall` każe `.` łapać `\n`.
`-o` wypisuje samo dopasowanie, `-r` podmienia je na wyjściu (grupy `$1`, `${nazwa}`).

### Liczenie i wynik do skryptu

```bash przepis
printf 'foo foo\nfoo\n' > a.txt
echo "wiersze: $(rg -c foo a.txt)"
echo "trafienia: $(rg --count-matches foo a.txt)"
rg --json foo a.txt | python3 -c 'import sys, json
for d in map(json.loads, sys.stdin):
    if d["type"] == "match": print("json", d["data"]["path"]["text"], d["data"]["line_number"])'
# oczekiwane: wiersze: 2
# oczekiwane: trafienia: 3
# oczekiwane: json a.txt 1
```

`-c` liczy pasujące wiersze, `--count-matches` wszystkie trafienia — w metrykach to różne liczby.
`--json` daje strumień zdarzeń `begin`/`match`/`end`/`summary`; do skryptów stabilniejszy niż tekst.

### Lista plików do dalszej obróbki

```bash przepis
mkdir -p d && printf 'api/v1/x\n' > 'd/z spacja.txt' && printf 'nic\n' > d/inny.txt
rg -l -0 -F 'api/v1/' d | xargs -0 -r wc -l
rg --files-without-match -F 'api/v1/' d
# oczekiwane: d/z spacja.txt
# oczekiwane: d/inny.txt
```

`-l -0` z `xargs -0` jest bezpieczne dla nazw ze spacjami (`$(rg -l …)` rozbija je na słowa).
`-F` traktuje wzorzec dosłownie — używaj go dla tekstu z `. ( ) [ ] $ *`.

## Najczęstsze opcje

| Opcja | Działanie |
|---|---|
| `-n` / `-N` | numery wierszy włącz / wyłącz |
| `-t TYP` / `-T TYP` | tylko / bez typu plików (`rg --type-list`); własny typ `--type-add 'web:*.{html,css}'` |
| `-g GLOB` | filtr globem, `!` wyklucza (`-g '!**/test/**'`) |
| `-i` / `-S` / `-s` | bez wielkości liter / smart case / z wielkością liter |
| `-w` / `-x` / `-F` | całe słowo / cały wiersz / tekst dosłowny |
| `-A/-B/-C N` | kontekst po / przed / wokół |
| `-l` / `--files-without-match` / `-c` | pliki z trafieniem / bez / liczba wierszy |
| `--files` | pliki, które byłyby przeszukane (bez wzorca) |
| `--sort path` | stała kolejność (wyłącza równoległość) |
| `-m N` | najwyżej N trafień na plik |
| `-z` | przeszukuje gzip, bzip2, xz, zstd, lz4 bez rozpakowania |
| `--pre PROGRAM` | przepuszcza plik przez konwerter (np. PDF na tekst) przed szukaniem |
| `--passthru -r ZAMIANA` | cały plik z podmianą na wyjściu — podgląd zmiany bez zapisu |
| `--stats` | podsumowanie: trafienia, pliki, czas |
| `--debug` | które reguły ignorowania wykluczyły plik |
| `--threads N` | mniej wątków, gdy serwer jest obciążony |

## Pułapki

- Brak ścieżki w skrypcie = czytanie stdin (wyżej). To najczęstszy powód „pustego” wyniku.
- „rg wchodzi w `node_modules`” — katalog nie jest repozytorium git; dodaj `-g '!node_modules'`
  albo `.ignore`.
- „rg nie widzi `.env`” — pliki ukryte są pomijane; `--hidden -g '!.git'`.
- Regex z `.` lub `(` dopasowuje za dużo albo wcale — `-F`.
- `-r` nie zmienia plików; do zmiany `rg -l -0 … | xargs -0 sd …`.
- Wynik zapisuj do `$TMPDIR` albo katalogu projektu; `~` jest zamknięty do zapisu.
- `RIPGREP_CONFIG_PATH` nie jest ustawiony — nie ustawiaj go globalnie, bo zmieni wyniki innych
  skryptów; opcje podawaj w wywołaniu.

## Pliki dla innych systemów

Katalog `/danaco-nexus/danaco-programs/code/narzedzia/rg-targets` zawiera ripgrep 15.2.0 dla pozostałych celów
budowy Danaco Code CLI: `rg-linux-arm64`, `rg-darwin-x64`, `rg-darwin-arm64` i `rg-windows-x64.exe`; cel linux-x64
to `rg-linux-x64`, dowiązanie do programu `/danaco-nexus/danaco-programs/code/narzedzia/rg`. Pliki innych systemów
nie uruchamiają się na tym serwerze i nie mają dowiązań w `/danaco-nexus/danaco-programs/bin` — służą do budowy
i dystrybucji, a polecenie `rg` działa jak dotąd. Suma SHA-256 każdego
pliku zgadza się z manifestem komponentów Code CLI, a suma każdego archiwum z wydaniem producenta (tabela w
`README.md` katalogu).

```bash przepis
cd /danaco-nexus/danaco-programs/code/narzedzia/rg-targets
sha256sum -c SHA256SUMS
head -c 2 rg-windows-x64.exe; echo
od -An -tx1 -j18 -N2 rg-linux-arm64
# oczekiwane: rg-linux-arm64: OK
# oczekiwane: rg-windows-x64.exe: OK
# oczekiwane: MZ
# oczekiwane: b7 00
```

Plik Windowsa zaczyna się od znaków `MZ`, a w pliku Linuksa ARM64 pole `e_machine` nagłówka ELF zawiera `b7 00`.
Po zmianie wersji ripgrep zaktualizuj `SHA256SUMS` razem z tym skillem.

## Współpraca z innymi programami

- `git diff --name-only -z | xargs -0 -r rg -n 'HACK|console\.log' --` — znaczniki w zmienionych
  plikach przed commitem.
- `rg -n wzorzec . | fzf -d ':' --nth 3.. --filter 'zapytanie'` — rozmyty wybór trafienia.
- `rg -l … | xargs -0 sd …` — zamiana tylko w plikach z trafieniem.
- `bat --paging=never -n -r LINIA::3 plik` — kontekst trafienia z numerami.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rg` · danaco-id-0849 · plik `SKILL.md`
