---
name: awk
description: "GNU awk (gawk 5.3.2) przetwarza tekst rekordami i polami: filtruje wiersze warunkiem na kolumnie, sumuje, liczy średnie, grupuje w tablicach asocjacyjnych, złącza dwa pliki po kluczu i formatuje raport przez printf, a z opcją --csv poprawnie czyta pola w cudzysłowach. Sięgaj po ten skill, gdy trzeba zsumować albo pogrupować kolumnę z CSV, logu czy wyjścia polecenia, wyciąć i przestawić pola, zmienić separator, usunąć duplikaty z zachowaniem kolejności. Czysta podmiana tekstu to sed, samo wyszukiwanie to grep, CSV z nagłówkiem i złączeniami wygodniej robi mlr lub qsv."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0107
  program: awk
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "5.3.2"
---

# awk

Skill opcjonalny: składnię awk znasz, ten plik podaje tylko to, co zależy od wersji i od tego serwera.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `awk` → `/usr/bin/awk` → `/etc/alternatives/awk` → `/usr/bin/gawk` |
| wersja | GNU Awk 5.3.2 (MPFR 4.2.2, więc działa `-M`/`--bignum`) |
| drugi interpreter | `/usr/bin/mawk` 1.3.4 — szybszy, ale bez rozszerzeń gawk |
| locale | `LANG=pl_PL.UTF-8`: znaki liczone jako znaki, komunikaty błędów po polsku |

Kiedy co innego: podmiana bez logiki polowej — `sed`; samo filtrowanie wierszy — `grep`/`rg`;
CSV z nagłówkiem, złączenia, statystyki — `mlr`, `qsv`, `duckdb`; JSON — `jq`.

## Rozszerzenia gawk warte użycia

- `--csv` (`-k`): parser CSV — przecinki i nowe wiersze w cudzysłowach, cudzysłowy zdejmowane.
  Lepszy niż `FPAT`, który zostawia cudzysłowy w wartości.
- `PROCINFO["sorted_in"] = "@ind_str_asc"` (albo `@val_num_desc`) — kolejność `for (k in t)` bez `| sort`.
- `gensub(re, zam, "g")` — podmiana z grupami `\\1`, zwraca wynik zamiast zmieniać `$0`.
- `strftime`/`mktime`/`systime`, `asort`/`asorti`, `FIELDWIDTHS` (pola stałej szerokości).
- `-N` (`--use-lc-numeric`) — przecinek dziesiętny z locale przy czytaniu i wypisywaniu liczb.

Skrypt z tymi elementami nie zadziała w `mawk` (`function gensub never defined`) — pisz `gawk`
jawnie, gdy skrypt ma trafić gdzie indziej.

## Przepisy

### Suma i grupowanie po kluczu w uporządkowanej kolejności

```bash przepis
printf 'produkt,ilosc,cena\nJablka,10,2.5\nGruszki,4,4.2\nJablka,2,2.5\n' > s.csv
awk -F, 'NR>1 {w[$1] += $2*$3} END {PROCINFO["sorted_in"]="@ind_str_asc"; for (k in w) printf "%s %.2f\n", k, w[k]}' s.csv
# oczekiwane: Gruszki 16.80
# oczekiwane: Jablka 30.00
```

### CSV z przecinkiem w cudzysłowie: `--csv` zamiast `-F,`

```bash przepis
printf 'klient,kwota\n"Kowalski, Jan",10\nNowak,5\n' > k.csv
awk -F, 'NR==2 {print "z -F: NF=" NF}' k.csv
awk --csv 'NR>1 {s += $2; n = $1} END {print "z --csv: suma=" s ", ostatni=" n}' k.csv
# oczekiwane: z -F: NF=3
# oczekiwane: z --csv: suma=15
```

### Polskie litery: `toupper` i `length` zależą od locale

```bash przepis
echo 'zażółć' | LC_ALL=pl_PL.UTF-8 awk '{print toupper($0), length($0)}'
echo 'zażółć' | LC_ALL=C awk '{print toupper($0), length($0)}'
# oczekiwane: ZAŻÓŁĆ 6
# oczekiwane: ZAżółć 10
```

`LC_ALL=C` przyspiesza, ale liczy bajty i nie zmienia wielkości liter poza ASCII — nie używaj go
na polskim tekście, gdy wynik zależy od `length`, `substr`, `toupper` albo `tolower`.

### Liczby z przecinkiem dziesiętnym

```bash przepis
printf '45,20\n4,80\n' > kwoty.txt
awk '{s += $1} END {print "bez zamiany:", s}' kwoty.txt
awk '{gsub(/,/, "."); s += $1} END {printf "po zamianie: %.2f\n", s}' kwoty.txt
LC_ALL=pl_PL.UTF-8 awk -N '{s += $1} END {printf "z -N: %.2f\n", s}' kwoty.txt
# oczekiwane: bez zamiany: 49
# oczekiwane: po zamianie: 50.00
# oczekiwane: z -N: 50,00
```

Bez zamiany awk bierze tylko cyfry przed przecinkiem, bez ostrzeżenia.

### Złączenie dwóch plików po kluczu (`NR==FNR`)

```bash przepis
printf 'Jablka,2.50\nGruszki,4.20\n' > ceny.csv
printf 'Gruszki,3\nJablka,10\nSliwki,1\n' > zam.csv
awk -F, 'NR==FNR {c[$1]=$2; next} {print $1, ($1 in c) ? $2*c[$1] : "BRAK-CENY"}' ceny.csv zam.csv
# oczekiwane: Gruszki 12.6
# oczekiwane: Sliwki BRAK-CENY
```

Sprawdzaj `($1 in c)` — samo `c[$1]` dla brakującego klucza daje 0 i tworzy pusty wpis.

### Zmiana separatora wymaga przebudowy rekordu, unikalne wiersze bez sortowania

```bash przepis
echo 'a b c' | awk 'BEGIN{OFS="|"} {print}'
echo 'a b c' | awk 'BEGIN{OFS="|"} {$1=$1; print}'
printf 'b\na\nb\nc\n' | awk '!seen[$0]++' | paste -sd' '
# oczekiwane: a|b|c
# oczekiwane: b a c
```

`OFS` działa dopiero po przypisaniu do pola (`$1=$1`); `!seen[$0]++` zachowuje kolejność pierwszych
wystąpień, czego `sort -u` nie robi.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `$2` ucięte w CSV | `-F,` dzieli też w cudzysłowach | `--csv` |
| suma za mała, bez błędu | przecinek dziesiętny | `gsub(/,/, ".")` albo `-N` pod `pl_PL.UTF-8` |
| `"10" < "9"` | pole z białym znakiem lub sklejone z tekstem porównuje się tekstowo | wymuś liczbę: `$1+0` |
| kolejność wyniku losowa | `for (k in t)` | `PROCINFO["sorted_in"]` albo `\| sort` |
| `%'d` wstawia nietypowy odstęp | separator tysięcy pl_PL to wąska spacja U+202F | `LC_NUMERIC=C` albo formatowanie ręczne |
| skrypt parsuje komunikat błędu awk | komunikaty są po polsku | sprawdzaj kod wyjścia, nie tekst |
| dzielenie przez zero w `END` | pusty plik | `if (n) print s/n` |
| zmienna z powłoki psuje program | sklejanie `"…$x…"` | `-v x="$x"` |

## Wydajność

Na 1 mln wierszy suma kolumny trwa w gawk około 0,4 s, w `mawk` około 0,15 s; grupowanie z `sort`
około 0,5 s. Przy prostej arytmetyce na wielkich plikach `mawk` bywa opłacalny, przy CSV i polskim
tekście zostań przy gawk.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `awk` · danaco-id-0107 · plik `SKILL.md`
