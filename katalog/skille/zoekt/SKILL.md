---
name: zoekt
description: "Przeszukuje kod po zbudowanym indeksie trygramowym Zoekt (Sourcegraph): wyrażenia regularne i filtry w zapytaniu (file:, -file:, lang:, repo:, branch:, case:, sym:), wiele repozytoriów naraz, wynik tekstowy, lista plików albo JSON Lines. Używaj zawsze, gdy ten sam duży zbiór kodu (setki MB, wiele repozytoriów klienta) będzie przeszukiwany wielokrotnie, gdy potrzebna jest definicja symbolu z indeksu z ctags albo wyszukiwanie po kilku gałęziach — po zbudowaniu indeksu programem zoekt-index, zoekt-git-index lub zoekt-archive-index. Jednorazowe szukanie w jednym repozytorium szybciej zrobi rg."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/zoekt), offline, bez okna; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0924
  program: zoekt
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "commit z go install, bez numeru wydania"
---

# zoekt — wyszukiwanie kodu po indeksie

zoekt czyta shardy indeksu (`*.zoekt`) z katalogu `-index_dir` i odpowiada na zapytanie
w milisekundach niezależnie od rozmiaru zaindeksowanego kodu. Indeks budują osobne polecenia:
`zoekt-index` (zwykły katalog), `zoekt-git-index` (repozytorium git, gałęzie),
`zoekt-archive-index` (archiwum tar). Jeden katalog indeksu może trzymać shardy wielu repozytoriów —
jedno zapytanie przeszukuje wszystkie. Binarki pochodzą z `go install` i nie mają numeru wersji
(`-version` zwraca pusty napis).

## Kiedy sięgać, a kiedy po inny program

- Wielokrotne zapytania po dużym, rzadko zmienianym zbiorze (setki MB, wiele repozytoriów) —
  `zoekt`. Pomiar na serwerze: 359 MB źródeł — indeks 14 s, zapytanie 0,02 s wobec 0,03 s `rg`;
  56 MB — `rg` szybszy (0,008 s) i bez budowy indeksu.
- Jednorazowe szukanie w jednym repozytorium — `rg`.
- Konstrukcje składni (wywołania z argumentami) — `ast-grep`.
- Nawigacja po definicjach i odwołaniach z pełną semantyką — indeks `scip` albo serwer języka
  (`gopls`, `serena`).
- Wyszukiwarka w przeglądarce albo API HTTP dla zespołu — `zoekt-webserver` na tym samym indeksie.

## Sposób użycia

```bash przepis
mkdir -p projekt/src
printf 'def oblicz_vat(kwota):\n    return kwota * 0.23\n\n\nclass Kalkulator:\n    pass\n' > projekt/src/vat.py
printf 'def test_vat():\n    assert oblicz_vat(100)\n' > projekt/src/test_vat.py
CTAGS_COMMAND=/usr/bin/ctags zoekt-index -index idx projekt 2>/dev/null
zoekt -index_dir idx 'oblicz_vat lang:python -file:test'
zoekt -index_dir idx -r 'sym:Kalkulator'
zoekt -index_dir idx -l oblicz_vat | sort | tail -1
# oczekiwane: src/vat.py:1:def oblicz_vat(kwota):
# oczekiwane: projekt/src/vat.py:5:class Kalkulator:
# oczekiwane: src/vat.py
```

`-r` poprzedza ścieżkę nazwą repozytorium (przy indeksie z kilkoma repozytoriami — konieczne).
Nazwą repozytorium jest nazwa katalogu podanego przy indeksowaniu (tu `projekt`). `sym:` działa
tylko na indeksie zbudowanym z `CTAGS_COMMAND=/usr/bin/ctags` (Universal Ctags 6.2.1); bez tej
zmiennej indeks powstaje bez symboli i `sym:` nic nie zwraca.

### Składnia zapytania

```bash przepis
mkdir -p a b
printf 'def oblicz_vat(k):\n    return k\n\ndef inna():\n    oblicz = 1\n' > a/vat.py
printf 'func OBLICZ() {}\n' > b/x.go
zoekt-index -index idx a b 2>/dev/null
echo "bez cudzyslowu: $(zoekt -index_dir idx 'def oblicz' | wc -l)"
echo "fraza: $(zoekt -index_dir idx '"def oblicz"' | wc -l)"
zoekt -index_dir idx 'case:yes OBLICZ'
zoekt -index_dir idx -r 'oblicz repo:b'
zoekt -index_dir idx 'oblicz_vat(' || echo "zly regex, kod $?"
# oczekiwane: bez cudzyslowu: 3
# oczekiwane: fraza: 1
# oczekiwane: x.go:1:func OBLICZ() {}
# oczekiwane: b/x.go:1:func OBLICZ() {}
# oczekiwane: zly regex, kod 1
```

| Element | Znaczenie |
|---|---|
| `a b` | oba słowa w **pliku** (I), wypisane wszystkie wiersze z którymkolwiek — to nie fraza |
| `"a b"` | fraza |
| regex domyślnie | `Obl.cz`, `oblicz_vat\(`; niezrównoważony `(` to błąd i kod 1 |
| `file:WZORZEC`, `-file:WZORZEC` | ścieżka pasuje / nie pasuje (regex) |
| `lang:python`, `repo:NAZWA`, `branch:GAŁĄŹ` | język, repozytorium, gałąź (indeks z gita) |
| `case:yes`, `case:no`, `case:auto` | wielkość liter; domyślnie auto (małe litery = bez rozróżniania) |
| `sym:NAZWA` | symbol (definicja) z ctags |
| `a or b`, `-słowo` | alternatywa; pominięcie plików zawierających słowo |

### Wynik do skryptu

```bash przepis
mkdir a && printf 'def oblicz_vat(k):\n    return k\n' > a/vat.py
zoekt-index -index idx a 2>/dev/null
zoekt -index_dir idx -jsonl oblicz_vat | python3 -c 'import base64, json, sys
for p in map(json.loads, sys.stdin):
    for m in p["LineMatches"]:
        print(p["Repository"], p["FileName"], m["LineNumber"], base64.b64decode(m["Line"]).decode().strip())'
zoekt -index_dir idx nic_takiego; echo "bez trafien: $?"
# oczekiwane: a vat.py 1 def oblicz_vat(k):
# oczekiwane: bez trafien: 0
```

`-jsonl`: obiekt na plik z `FileName`, `Repository`, `Language`, `LineMatches` (`LineNumber`,
`LineFragments`, treść wiersza **w base64** w polu `Line`).

## Opcje

| Opcja | Działanie |
|---|---|
| `-index_dir KATALOG` | katalog shardów — podawaj zawsze |
| `-r` | nazwa repozytorium przed ścieżką |
| `-l` | tylko nazwy plików |
| `-jsonl` | JSON Lines |
| `-shard PLIK` | tylko jeden shard |
| `-sym` | całe zapytanie jako wyszukiwanie symbolu (eksperymentalne; wygodniej `sym:` w zapytaniu) |
| `-v` | rozbiór zapytania i statystyki (`MatchCount`, `FilesConsidered`) — diagnoza pustych wyników |

Opcje stawiaj **przed** zapytaniem — po nim są ignorowane.

## Pułapki

- Bez `-index_dir` zoekt czyta `~/.zoekt` (zamknięty, nie istnieje) i kończy się kodem 1 bez
  żadnego komunikatu. Brak trafień przy poprawnym indeksie to kod 0 i puste wyjście.
- Indeks nie odświeża się sam — po zmianach przebuduj go (`zoekt-git-index` robi to przyrostowo).
- Kompletność: pliki ponad 2 MB (`-file_limit`), pliki z ponad 20000 trygramów (zminifikowane JS,
  `-max_trigram_count`) i pliki z za małą liczbą trygramów są pomijane po cichu (w `-v`: `NOT-INDEXED`).
  Przy audycie porównaj z `rg -c` na tym samym zbiorze.
- Indeks zajmuje tyle co źródła (do 1,1×) — trzymaj go w `$TMPDIR` albo w katalogu danych projektu,
  nie w `~`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zoekt` · danaco-id-0924 · plik `SKILL.md`
