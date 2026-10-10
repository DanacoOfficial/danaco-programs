---
name: split
description: "Tnie duży plik na części po N wierszy (-l), N bajtów (-b), N bajtów bez łamania wierszy (-C) albo na N kawałków (-n, z l/N bez łamania wierszy); -d numeruje sufiksy, --additional-suffix dodaje rozszerzenie, --filter przepuszcza każdą część przez polecenie (uutils coreutils 0.10 na danaco-nexus). Sięgaj po ten skill, gdy trzeba podzielić duży CSV na paczki do importu z nagłówkiem w każdej części, plik za duży na załącznik, równe części do przetwarzania równoległego, i gdy części tną wiersze w połowie."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0217
  program: split
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# split

`split [opcje] PLIK [PREFIKS]` zapisuje kolejne kawałki do plików `PREFIKSaa`, `PREFIKSab`… (z `-d`:
`00`, `01`). Wejście ze stdin oznacza się `-`. Na serwerze to uutils coreutils 0.10.0; wersja GNU:
`gnusplit`.

## Kiedy `split`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| równe części po wierszach, bajtach, N kawałków | `split` |
| podział według treści (rozdziały, znaczniki) | `csplit` |
| CSV z polami wielowierszowymi, nagłówek w każdej części | `qsv split` |
| archiwum wieloczęściowe | `7z -v100m` |

## Najczęstsze wywołania

```bash
split -l 50000 -d --additional-suffix=.csv dane.csv czesc_     # po 50 000 wierszy
split -n l/8 -d duzy.log kawalek_                              # 8 części, wiersze całe
split -C 20M -d eksport.jsonl paczka_                          # do 20 MB, wiersze całe
split -b 25M -d archiwum.tar.zst wyslij_                       # kawałki binarne; scalenie: cat wyslij_* > archiwum.tar.zst
```

Nagłówek CSV w każdej części — `--filter` dostaje część na stdin, a nazwę pliku w `$FILE`:

```bash
tail -n +2 dane.csv | split -l 50000 -d --additional-suffix=.csv \
  --filter='{ head -n 1 dane.csv; cat; } > "$FILE"' - czesc_
```

## Pułapki

- `-b` i `-n N` tną po bajtach, także w środku wiersza (zmierzone: `seq 1 10 | split -n 3`
  rozcięło liczbę 4 od końca wiersza). Dla tekstu: `-l`, `-C` albo `-n l/N`.
- Nagłówek trafia tylko do pierwszej części — zdejmij go i dołącz `--filter` jak wyżej.
- Domyślne sufiksy literowe (`aa`…`zz`) kończą się po 676 częściach; przy dużej liczbie części
  zwiększ `-a` albo użyj `-d -a 4`.
- Kolejność scalania wyznacza powłoka (`cat czesc_*`) — z `-d` jest poprawna.

## Przepisy

```bash przepis
seq 1 10 > d.txt
split -n l/3 -d --additional-suffix=.txt d.txt cz_
wc -l cz_*.txt | head -n 3 | awk '{print $1}' | paste -sd,
cat cz_*.txt | cmp - d.txt && echo identyczne
# oczekiwane: 4,3,3
# oczekiwane: identyczne
```

```bash przepis
printf 'id;x\n1;a\n2;b\n3;c\n' > k.csv
tail -n +2 k.csv | split -l 2 -d --additional-suffix=.csv --filter='{ head -n 1 k.csv; cat; } > "$FILE"' - czesc_
paste -sd' ' czesc_01.csv
# oczekiwane: id;x 3;c
```

```bash przepis
seq 1 10 | split -n 3 - b_
head -c 20 b_ab | od -An -c | tr -s ' ' | head -n 1
# oczekiwane: \n 5 \n 6 \n 7 \n
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `split` · danaco-id-0217 · plik `SKILL.md`
