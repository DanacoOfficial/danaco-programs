---
name: tr
description: "Zamienia, usuwa (-d) albo ściska powtórzenia (-s) pojedynczych znaków ze standardowego wejścia: CRLF na LF, średnik na tabulator, wiele spacji na jedną, wyłuskanie cyfr (uutils coreutils 0.10 na danaco-nexus). Działa na bajtach, więc polskie litery w zbiorach znaków niszczą UTF-8, a a-z i [:lower:] ich nie obejmują. Sięgaj po ten skill przy czyszczeniu plików z Windows, zmianie separatorów, ściskaniu spacji, zostawianiu tylko cyfr, i gdy tr popsuł polskie znaki albo nie zmienił wielkości polskich liter."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0226
  program: tr
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# tr

`tr ZBIÓR1 [ZBIÓR2]` czyta wyłącznie stdin i zamienia znaki z pierwszego zbioru na odpowiadające im
znaki drugiego. Na serwerze to uutils coreutils 0.10.0; wersja GNU: `gnutr`.

## Kiedy `tr`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| pojedyncze znaki ASCII: `\r`, separatory, spacje, cyfry | `tr` |
| zamiana słów i wzorców | `sed`, `sd` |
| wielkie/małe polskie litery | `sed 's/.*/\U&/'` (wielkie), `sed 's/.*/\L&/'` (małe) |
| usunięcie polskich znaków (slug, nazwa pliku) | `iconv -f utf-8 -t ascii//TRANSLIT` |
| zmiana kodowania cp1250 → UTF-8 | `iconv -f cp1250 -t utf-8` |

## Najczęstsze wywołania

```bash
tr -d '\r' < z-windows.csv > unix.csv      # CRLF → LF
tr ';' '\t' < eksport.csv > eksport.tsv     # średnik → tabulator (tylko gdy w polach nie ma średników)
tr -s ' ' < kolumny.txt                     # ciągi spacji → jedna spacja
tr -cd '[:digit:]\n' < tekst.txt            # zostaw tylko cyfry i końce wierszy
tr '\n' ',' < lista.txt                     # wiersze → jedna linia z przecinkami
```

## Pułapki

- Bajty, nie znaki: `echo zażółć | tr 'ż' 'z'` → `zazzóz�ć`. Polska litera ma w UTF-8 dwa bajty
  i `tr` mapuje każdy osobno. Nie wpisuj liter spoza ASCII do zbiorów.
- `tr 'a-z' 'A-Z'` i `[:lower:]`/`[:upper:]` obejmują tylko ASCII: `Zażółć` → `ZAżółć`.
  `[:alpha:]` też nie zawiera polskich liter (`tr -d '[:alpha:]'` zostawia `żółć`).
- `-c` (dopełnienie) obejmuje też `\n`: `tr -c 'a' 'x'` zamieni koniec wiersza. Dopisz `\n`
  do zbioru (`tr -cd '[:digit:]\n'`).
- Nie przyjmuje nazwy pliku — tylko `< plik`; `tr ... plik` kończy się błędem `extra operand`.

## Przepisy

```bash przepis
printf 'a;b\r\nc;d\r\n' | tr -d '\r' | tr ';' '\t' | cat -A | head -n 1
# oczekiwane: a^Ib$
```

```bash przepis
echo 'Zażółć gęślą' | tr 'a-z' 'A-Z'
echo 'Zażółć gęślą' | sed 's/.*/\U&/'
# oczekiwane: ZAżółć GęśLą
# oczekiwane: ZAŻÓŁĆ GĘŚLĄ
```

```bash przepis
echo 'tel. +48 600-100-200' | tr -cd '[:digit:]\n'
echo 'a   b    c' | tr -s ' '
# oczekiwane: 48600100200
# oczekiwane: a b c
```

```bash przepis
printf 'x\ny\nz\n' | tr '\n' ',' | sed 's/,$/\n/'
# oczekiwane: x,y,z
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tr` · danaco-id-0226 · plik `SKILL.md`
