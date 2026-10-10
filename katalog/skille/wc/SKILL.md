---
name: wc
description: "Liczy wiersze (-l), słowa (-w), bajty (-c), znaki (-m, polska litera to jeden znak) i długość najdłuższego wiersza (-L) w plikach albo strumieniu (uutils coreutils 0.10 na danaco-nexus). Sięgaj po ten skill, gdy trzeba sprawdzić, ile wierszy ma plik CSV albo log, zanim trafi do kontekstu, ile wyników zwróciło polecenie, czy liczba rekordów zgadza się przed i po przetworzeniu, ile znaków ma tekst z limitem (SMS, meta description, tytuł), i gdy wc -l zwraca o jeden mniej, niż widać w pliku."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0237
  program: wc
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# wc

`wc` liczy wiersze, słowa, znaki i bajty. Na serwerze to uutils coreutils 0.10.0; wersja GNU:
`gnuwc`. Najczęstsze zastosowanie agenta: zmierzyć wynik, zanim zostanie wypisany.

## Kiedy `wc`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| wiersze, znaki, bajty pliku lub strumienia | `wc` |
| liczba rekordów CSV z polami wielowierszowymi | `qsv count` |
| liczba dopasowań wzorca | `grep -c wzorzec` (wiersze), `rg -c` |
| statystyki kodu (wiersze, komentarze) | `scc` |

## Najczęstsze wywołania

```bash
wc -l < zamowienia.csv               # sama liczba, bez nazwy pliku
wc -l *.csv                          # liczby dla plików + wiersz „total”
wc -l --total=never *.csv            # bez wiersza „total”
printf '%s' "$tekst" | wc -m         # znaki tekstu (bez dopisanego \n)
wc -L plik.txt                       # długość najdłuższego wiersza w znakach
```

## Pułapki

- `-l` liczy znaki końca wiersza: plik `a\nb` bez końcowego `\n` ma według `wc -l` jeden wiersz.
  Plik z eksportu bez końcowego `\n` sprawdzaj `tail -c 1 plik | od -c`.
- `-c` to bajty, `-m` znaki: `echo Zażółć | wc -m -c` → 7 znaków, 11 bajtów (z `\n`). Limity
  tekstów sprawdzaj `-m`, a `echo` dopisuje `\n` — licz `printf '%s'`.
- Nagłówek CSV jest wierszem: liczba rekordów = `wc -l` − 1 (o ile pola nie mają `\n`).
- Kolejność kolumn wyniku jest stała (wiersze, słowa, znaki, bajty), niezależnie od kolejności
  opcji.

## Przepisy

```bash przepis
echo 'Zażółć' | wc -m -c
# oczekiwane: 7      11
```

```bash przepis
printf 'a\nb' | wc -l
printf 'a\nb\n' | wc -l
# oczekiwane: 1
# oczekiwane: 2
```

```bash przepis
printf 'id\n1\n2\n' > a.csv; printf 'id\n3\n' > b.csv
wc -l --total=never a.csv b.csv | paste -sd'|'
wc -l --total=only a.csv b.csv
# oczekiwane: 3 a.csv| 2 b.csv
# oczekiwane: 5
```

```bash przepis
seq 1 1000 > dane.txt
test "$(wc -l < dane.txt)" -eq 1000 && echo liczba-zgodna
# oczekiwane: liczba-zgodna
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wc` · danaco-id-0237 · plik `SKILL.md`
