---
name: join
description: "Łączy dwa posortowane pliki tekstowe po wspólnym polu jak SQL JOIN: wybór separatora (-t), pól klucza (-1, -2), kolumn wyniku (-o), wierszy bez pary (-a jak LEFT JOIN, -v jak anti join) i obsługą nagłówka (--header) — uutils coreutils 0.10 na danaco-nexus. Sięgaj po ten skill, gdy trzeba dołączyć dane z drugiego pliku TSV po identyfikatorze, znaleźć rekordy bez pary w drugim pliku, zestawić dwie listy po kluczu w potoku powłoki, albo gdy join gubi wiersze i zgłasza, że plik nie jest posortowany."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0145
  program: join
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# join

`join PLIK1 PLIK2` łączy wiersze o równym kluczu (domyślnie pierwsze pole, separator — białe
znaki). Oba pliki muszą być posortowane po kluczu. Na serwerze to uutils coreutils 0.10.0; wersja
GNU: `gnujoin`.

## Kiedy `join`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| złączenie dwóch TSV po jednym kluczu w potoku | `join` |
| CSV z cudzysłowami, kilka kolumn klucza, złączenia wielu tabel | `duckdb` (SQL `JOIN`), `mlr join`, `qsv join` |
| sama różnica lub część wspólna list | `comm` |

## Opcje w praktyce

| Opcja | Działanie |
|---|---|
| `-t$'\t'` | separator pól (jeden znak) |
| `-1 N -2 M` | pole klucza w pliku 1 i 2 |
| `-a 1` | dołącz też wiersze z pliku 1 bez pary (LEFT JOIN) |
| `-v 1` | tylko wiersze z pliku 1 bez pary (anti join) |
| `-e TEKST -o auto` | wypełnienie brakujących pól przy `-a` |
| `-o 1.1,2.2` | wybór kolumn wyniku |
| `--header` | pierwszy wiersz każdego pliku to nagłówek |
| `--check-order` | błąd przy nieposortowanym wejściu zamiast cichej utraty par |

## Pułapki

- Na nieposortowanym wejściu `join` wypisuje część par, zgłasza `is not sorted` i kończy się
  kodem 1; bez `pipefail` niepełny wynik idzie dalej. Sortuj `LC_ALL=C sort -t"$T" -k1,1`
  i wołaj `LC_ALL=C join` — ta sama kolacja w obu krokach.
- Klucz powtórzony w obu plikach daje iloczyn wierszy (jak w SQL) — sprawdź liczbę wierszy wyniku.
- Nagłówek CSV bez `--header` jest zwykłym wierszem i psuje kolejność.
- Nie rozumie cudzysłowów CSV; pole `"Kowalski, Jan"` rozpadnie się na dwa.

## Przepisy

```bash przepis
T=$'\t'
printf '1\tAla\n2\tBolek\n3\tCela\n' > klienci.tsv
printf '1\t100\n3\t70\n' > zamowienia.tsv
LC_ALL=C join -t"$T" --check-order -a 1 -e BRAK -o auto klienci.tsv zamowienia.tsv | sed -n 2p
# oczekiwane: 2	Bolek	BRAK
```

```bash przepis
T=$'\t'
printf '1\tAla\n2\tBolek\n' > k.tsv; printf '1\t100\n' > z.tsv
join -t"$T" -v 1 k.tsv z.tsv
# oczekiwane: 2	Bolek
```

```bash przepis
printf 'id,imie\n1,Ala\n' > a.csv; printf 'id,miasto\n1,Kraków\n' > b.csv
join -t, --header a.csv b.csv | paste -sd'|'
# oczekiwane: id,imie,miasto|1,Ala,Kraków
```

```bash przepis
printf '2,b\n1,a\n' > n.csv; printf '1,x\n2,y\n' > m.csv
if join -t, n.csv m.csv > wynik.csv 2>&1; then echo kod=0; else echo "kod=$?"; fi
# oczekiwane: kod=1
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `join` · danaco-id-0145 · plik `SKILL.md`
