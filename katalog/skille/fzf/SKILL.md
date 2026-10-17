---
name: fzf
description: "Filtruje i porządkuje dowolną listę wierszy (pliki, gałęzie git, commity, trafienia rg, wiersze CSV) dopasowaniem rozmytym z rankingiem (fzf 0.74.4). Dla agenta i skryptów tryb bez interfejsu --filter: składnia rozszerzona (^początek, koniec$, 'dokładnie, !wyklucz, lub |), pola --nth i --accept-nth, kod 1 przy braku dopasowań. Używaj zawsze, gdy nazwa pliku, gałęzi, klienta albo programu jest znana tylko w przybliżeniu („coś z kosz i rabat”), gdy skrypt ma wybrać najlepszy element z długiej listy albo gdy trzeba przefiltrować listę kilkoma kawałkami z wykluczeniami."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/fzf), offline; w sesji agenta wyłącznie tryb --filter (interfejs wymaga terminala); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0707
  program: fzf
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.74.4"
---

# fzf — rozmyte filtrowanie list

fzf czyta wiersze ze standardowego wejścia i ocenia je względem zapytania: litery zapytania muszą
wystąpić w wierszu w tej kolejności, ale nie muszą sąsiadować (`krab` pasuje do
`internal/kosz/rabat_kwotowy.go`). Wynik jest posortowany od najlepszego dopasowania.

Dwa tryby:

- `--filter ZAPYTANIE` (`-f`) — bez interfejsu: wypisuje dopasowane wiersze i kończy pracę.
  **Jedyny tryb dla agenta i skryptów.**
- interaktywny (bez `--filter`) — okno wyboru z podglądem; wymaga terminala. W sesji agenta kończy
  się komunikatem `inappropriate ioctl for device` i kodem 2.

## Kiedy sięgać, a kiedy po inny program

- Nazwa znana w przybliżeniu, kilka kawałków naraz, wykluczenia bez pisania regexu — `fzf --filter`.
- Wzorzec znany dokładnie — `rg` na liście albo w plikach (prostsze i szybsze).
- Szukanie w treści plików — `rg`; źródło listy plików — `fd` (często wejście dla fzf).
- Obliczenia na kolumnach (sumy, porównania liczb) — `duckdb` albo `awk`; fzf porównuje tekst.

## Składnia zapytania

| Zapis | Znaczenie |
|---|---|
| `kosz rab` | wszystkie kawałki muszą pasować (I), każdy rozmyty |
| `'rabat` | dokładny podciąg |
| `^src` / `.go$` | początek / koniec wiersza |
| `!_test` | wyklucz wiersze zawierające |
| `csv \| xml` | alternatywa (LUB) |

Smart case: zapytanie małymi literami ignoruje wielkość, z wielką literą — nie. Litery łacińskie są
normalizowane: `zolta` znajduje `Żółta faktura zaległa.pdf` (`--literal` to wyłącza).

## Sposób użycia

```bash przepis
printf '%s\n' src/koszyk/rabat.go src/koszyk/rabat_test.go src/faktury/eksport_csv.go \
  src/faktury/eksport_xml.go internal/kosz/rabat_kwotowy.go 'Żółta faktura zaległa.pdf' > lista.txt
fzf --filter 'kosz rab' < lista.txt | head -1
fzf --filter '^src .go$ !_test' < lista.txt | wc -l
fzf --filter 'csv | xml' < lista.txt | tail -1
fzf --filter zolta < lista.txt
# oczekiwane: src/koszyk/rabat.go
# oczekiwane: 3
# oczekiwane: src/faktury/eksport_xml.go
# oczekiwane: Żółta faktura zaległa.pdf
```

W podwójnym cudzysłowie powłoki pisz `\$` (`"^src .go\$"`), w pojedynczym apostrof zapytania
dokładnego zapisz jako `'\''` albo przejdź na cudzysłów podwójny.

### Kod wyjścia i powtarzalność

```bash przepis
printf 'alfa\nbeta\n' > l.txt
fzf --filter qqq < l.txt || echo "brak dopasowan, kod $?"
FZF_DEFAULT_OPTS='--exact' fzf --filter 'aa' < l.txt || echo "z --exact z sesji: brak"
FZF_DEFAULT_OPTS= fzf --filter 'aa' < l.txt
# oczekiwane: brak dopasowan, kod 1
# oczekiwane: z --exact z sesji: brak
# oczekiwane: alfa
```

Kody: 0 — są dopasowania, 1 — brak, 2 — błąd (zła opcja, brak terminala w trybie interaktywnym).
`FZF_DEFAULT_OPTS` działa także w `--filter`, więc w skryptach zeruj go przed wywołaniem — wynik
nie zależy wtedy od ustawień czyjejś sesji. W `set -e` dopisuj `|| true` tam, gdzie brak wyniku
jest dopuszczalny. `… | head -1` kończy się sukcesem nawet przy pustym wejściu — dołóż `| grep .`,
gdy brak wyniku ma dać kod 1.

### Kolumny: szukaj w jednej, wypisz inną

```bash przepis
printf 'PL1234\tKowalski Jan\tWarszawa\nPL5678\tNowak Anna\tKraków\n' > klienci.tsv
fzf -d '\t' --nth 2 --accept-nth 1 --filter nowak < klienci.tsv
printf '%s\n' src/kosz/rabat.go src/kosz/vat.go > p.txt
fzf -d / --nth -1 --filter kosz < p.txt || echo "kosz tylko w katalogach"
printf 'a b\0c d\0' | fzf --read0 --print0 --filter c | tr '\0' '\n'
# oczekiwane: PL5678
# oczekiwane: kosz tylko w katalogach
# oczekiwane: c d
```

`-d` przyjmuje wyrażenie regularne, `--nth` ogranicza dopasowanie do pól (`-1` ostatnie, `3..` od
trzeciego), `--accept-nth` wybiera pola do wypisania. `--with-nth` zmienia tylko wyświetlanie
w oknie — w `--filter` wypisywany jest cały wiersz. Nazwy z odstępami: `fd -0 | fzf --read0
--print0 | xargs -0`.

## Typowe zastosowania

- Plik po przybliżonej nazwie: `fd -t f . | FZF_DEFAULT_OPTS= fzf --scheme=path --filter 'fakt test' | head -1`.
- Gałąź: `git branch --format='%(refname:short)' | fzf --filter rabat | head -1`.
- Commit z zachowaniem kolejności: `git log --oneline -200 | fzf --no-sort --filter 'faktur csv' --accept-nth 1`.
- Trafienia rg tylko po treści: `rg -n wzorzec . | fzf -d ':' --nth 3.. --accept-nth 1,2 --filter oplac`
  (dla jednego pliku rg nie wypisuje nazwy — wtedy `--nth 2..`).
- „Czy chodziło o…”: `ls /danaco-nexus/danaco-programs/bin | fzf --filter mdlint | head -3`.

## Kolejność wyników

`--no-sort` zachowuje kolejność wejścia (historia, logi, commity od najnowszych). `--tiebreak=index`
rozstrzyga remisy kolejnością wejścia, `--scheme=path` premiuje dopasowania w nazwie pliku,
`--scheme=history` — świeższe wiersze. W `--filter` opcja `--tac` nie odwraca wyniku; odwróć wejście
programem `tac`. `--header-lines=N` wyłącza pierwsze wiersze (nagłówek) z dopasowania i wyniku,
`--print-query` wypisuje zapytanie jako pierwszy wiersz.

## Pułapki

- Bez `--filter` fzf otwiera interfejs i w sesji agenta kończy się kodem 2. `-1 -0 -q ZAPYTANIE`
  zwraca wynik bez okna tylko wtedy, gdy dopasowanie jest jedno albo żadne — przydatne w skryptach
  uruchamianych przez ludzi.
- Dopasowanie rozmyte jest hojne (na 700 tys. ścieżek `danaco-quality-check glowny` daje ponad 2 tys. trafień) —
  zawężaj kolejnymi kawałkami, `'`, `^`, `$`, `!` albo `-e` (cały tryb dokładny).
- Pliki historii (`--history=PLIK`) i listy robocze trzymaj w `$TMPDIR`; `~` jest zamknięty do
  zapisu.
- Podgląd z `bat` (`--preview`) i skróty powłoki (`eval "$(fzf --bash)"`) służą tylko człowiekowi
  w terminalu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fzf` · danaco-id-0707 · plik `SKILL.md`
