---
name: fd
description: "Znajduje pliki i katalogi po nazwie (regex, glob albo tekst dosłowny), rozszerzeniu, typie, rozmiarze, dacie zmiany i właścicielu (fd 10.5.0); w repozytorium git pomija wpisy .gitignore, zawsze pomija ukryte; -x i -X uruchamiają polecenie dla wyników, --format i -q służą skryptom. Używaj zawsze, gdy trzeba znaleźć pliki .py lub .svg w projekcie, pliki zmienione w ostatnich dniach, duże pliki, puste katalogi albo wykonać polecenie na każdym znalezionym pliku — zamiast find, także gdy użytkownik mówi tylko „gdzie jest ten plik”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/fd), offline, bez okna; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0703
  program: fd
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "10.5.0"
---

# fd — wyszukiwanie plików po nazwie i atrybutach

fd przechodzi drzewo równolegle i wypisuje wpisy, których **nazwa** pasuje do wzorca (domyślnie
wyrażenie regularne, smart case: małe litery ignorują wielkość). Pomija pliki i katalogi ukryte
(w tym `.git/`), a w repozytorium git także wpisy `.gitignore`, `.ignore`, `.fdignore`. Niczego
nie zapisuje; pliki zmienia dopiero polecenie podane w `-x`/`-X`.

## Kiedy sięgać, a kiedy po inny program

- Pliki po rozszerzeniu, nazwie, typie, rozmiarze, dacie — `fd`.
- Treść plików — `rg`; sama lista plików w ogromnym drzewie — `rg --files -g '*.js'` jest
  szybsze.
- Warunki POSIX (`-perm`, `-newer PLIK`, `-inum`, złożone `-o`/`-a`) — `find`.
- Pliki śledzone przez git (z indeksu, nie z dysku) — `git ls-files`.
- Zamiana tekstu w znalezionych plikach — `fd … -X sd 'stare' 'nowe'`.

## Sposób użycia

```bash przepis
git init -q && mkdir -p src/sub node_modules/p pusty
printf 'x\n' > src/a.py; printf 'x\n' > src/b_test.py; printf 'x\n' > src/sub/c.py
printf 'x\n' > node_modules/p/i.js; printf 'node_modules/\n' > .gitignore; printf 'k\n' > .env
fd -e py | sort
echo "js: $(fd -e js | wc -l), js z -u: $(fd -u -e js | wc -l)"
fd -t e
fd -H '^\.env$'
# oczekiwane: src/sub/c.py
# oczekiwane: js: 0, js z -u: 1
# oczekiwane: pusty/
# oczekiwane: .env
```

`-e` dopasowuje rozszerzenie, a `.env` go nie ma — plik z kropką na początku szukaj wzorcem nazwy
z `-H`. `-u` (= `-H -I`) zdejmuje wszystkie filtry. Przy `-H` dodawaj `-E .git`, inaczej wynik
zaleje zawartość katalogu `.git`.

### Data, rozmiar, polecenie dla wyników

```bash przepis
mkdir -p src "moje dokumenty"
printf 'x\n' > src/a.py; printf 'x\n' > src/stary.py; touch -d '3 days ago' src/stary.py
head -c 2000000 /dev/zero > src/duzy.log; printf 'raport\n' > "moje dokumenty/raport roczny.txt"
fd -e py --changed-before 2d
fd -S +1M
fd -e py -x echo '{} | {/} | {//} | {.} | {/.}' | sort | head -1
fd -e txt -X wc -c
# oczekiwane: src/stary.py
# oczekiwane: src/duzy.log
# oczekiwane: ./src/a.py | a.py | ./src | src/a | a
# oczekiwane: 7 ./moje dokumenty/raport roczny.txt
```

`-x` uruchamia polecenie raz na wynik, **równolegle** (kolejność dowolna; `-j 1` szeregowo).
`-X` uruchamia je raz z całą listą — nazwy ze spacjami przechodzą bez rozbijania. Symbole:
`{}` ścieżka, `{/}` nazwa, `{//}` katalog, `{.}` bez rozszerzenia, `{/.}` nazwa bez rozszerzenia.
Bez symbolu fd dokleja ścieżkę na końcu polecenia. Czas: `30min`, `2h`, `2d`, `2weeks` albo data
`2026-09-01`. Rozmiar: `+1M` więcej, `-10k` mniej.

### Skrypty: kod wyjścia, format, wynik bez trafień

```bash przepis
mkdir -p src && printf 'x\n' > src/a.py
fd -q -e rs || echo "rust: brak, kod $?"
fd -q -e py && echo "projekt Pythona"
fd nic_takiego; echo "bez trafien: $?"
fd -e py --format '{/.} w {//}'
# oczekiwane: rust: brak, kod 1
# oczekiwane: projekt Pythona
# oczekiwane: bez trafien: 0
# oczekiwane: a w src
```

Zwykłe `fd` kończy się kodem 0 także bez wyników — do warunków służy `-q` (0 = jest, 1 = brak).

## Najczęstsze opcje

| Opcja | Działanie |
|---|---|
| `-g` / `-F` | glob / tekst dosłowny zamiast regexu |
| `-s` / `-i` | wielkość liter rozróżniana / ignorowana |
| `-p` | wzorzec dopasowany do całej ścieżki, nie tylko nazwy |
| `--and WZORZEC` | dodatkowy warunek na nazwę |
| `-t f/d/l/x/e` | plik, katalog, dowiązanie, wykonywalny, pusty |
| `-E GLOB` | wyklucz (powtarzalne) |
| `--no-require-git` | stosuj `.gitignore` także poza repozytorium |
| `--prune` | nie wchodź do katalogów, które same pasują |
| `--ignore-contain NAZWA` | pomiń katalogi zawierające wpis o tej nazwie (np. `CACHEDIR.TAG`) |
| `-d N`, `--min-depth N`, `--exact-depth N` | głębokość |
| `-o UŻYTKOWNIK[:GRUPA]` | właściciel (`!` neguje) |
| `-0` | separator NUL dla `xargs -0` |
| `--batch-size N` | podział `-X` na partie; podawaj **przed** `-X` |
| `--max-results N` | limit wyników |
| `-C KATALOG`, `--search-path ŚCIEŻKA` | katalog bazowy, kilka ścieżek startowych |
| `-j N` | liczba wątków |

## Pułapki

- Wzorzec dotyczy nazwy: `fd '^src'` znajdzie katalog `src/`, nie pliki w nim — `-p` albo
  `fd . src/`.
- Opcje fd po `-x`/`-X` stają się argumentami polecenia (`-X echo P --batch-size 2` wypisze
  `--batch-size` jako tekst). Wszystkie opcje fd stawiaj przed `-x`/`-X`.
- Poza gitem `.gitignore` nie działa — `--no-require-git` albo `-E node_modules`.
- Na 32 rdzeniach domyślna liczba wątków przy dużych drzewach (dziesiątki tysięcy plików) zwiększa
  czas systemowy — podawaj `-j 4`; ciężkie polecenia w `-x` (ffmpeg, kompresja) też ograniczaj `-j`.
- Globalny plik wykluczeń `~/.config/fd/ignore` nie istnieje, a `~` jest zamknięty do zapisu —
  wykluczenia trzymaj w `.fdignore` projektu albo podawaj `--ignore-file`.
- Usuwanie: najpierw lista i `| wc -l`, potem `-X rm` (`rm` przenosi do kosza
  `/danaco-nexus/danaco-trash`, więc pomyłkę da się cofnąć przez dobę).

## Tłumaczenie z find

| find | fd |
|---|---|
| `find . -name '*.py'` | `fd -e py` |
| `find . -iname '*logo*'` | `fd logo` |
| `find . -type d -empty` | `fd -t e -t d` |
| `find . -size +1M` | `fd -S +1M` |
| `find . -mtime -2` | `fd --changed-within 2d` |
| `find . -maxdepth 2` | `fd -d 2` |
| `find . -name '*.py' -exec wc -l {} +` | `fd -e py -X wc -l` |
| `find . -print0 \| xargs -0` | `fd -0 \| xargs -0` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fd` · danaco-id-0703 · plik `SKILL.md`
