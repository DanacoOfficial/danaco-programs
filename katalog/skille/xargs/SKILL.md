---
name: xargs
description: "Buduje i uruchamia polecenia z argumentów czytanych ze standardowego wejścia (GNU findutils 4.10): -0 z find -print0 bezpiecznie dla spacji w nazwach, -n liczba argumentów na wywołanie, -P równolegle na kilku rdzeniach, -I {} argument w środku polecenia, -r bez uruchamiania przy pustej liście. Używaj przy operacji na liście plików z find albo fd, równoległym przetwarzaniu plików, wywołaniu polecenia dla każdego wiersza wejścia i podaniu listy plików narzędziu, które samo jej nie czyta. Kolejność wyników, wznawianie i podstawienia części nazw daje parallel."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0369
  program: xargs
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "GNU findutils 4.10.0"
---

# xargs

`xargs` (GNU findutils 4.10.0) czyta argumenty ze standardowego wejścia i dokleja je do polecenia,
dzieląc bardzo długie listy na kilka wywołań.

## Kiedy użyć, a kiedy innego programu

- Lista plików z `find`/`fd` dla programu, który przyjmuje pliki w argumentach: `xargs -0`.
- Proste przetwarzanie równoległe: `xargs -0 -P 8 -n 1`.
- Zachowana kolejność wyników, wznawianie (`--joblog`), podstawienia `{.}`: `parallel`.
- `find` sam wystarczy, gdy nie trzeba równoległości: `find … -exec polecenie {} +`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-0` | separator NUL (z `find -print0`, `basename -z`, `ls --zero`) |
| `-r` | nie uruchamia polecenia przy pustym wejściu |
| `-n N` | najwyżej N argumentów na wywołanie |
| `-P N` | do N wywołań jednocześnie (serwer ma 32 wątki — zostaw zapas) |
| `-I {}` | argument w miejsce `{}`, jedno wywołanie na wiersz |
| `-t` | wypisuje każde polecenie przed uruchomieniem (podgląd) |

## Pułapki

- **Bez `-0` nazwy rozpadają się na spacjach** i cudzysłowach — zawsze `find -print0 | xargs -0`.
- **Pusta lista uruchamia polecenie raz** bez argumentów (GNU) — w skryptach `-r`.
- **`-P` bez `-n` nic nie zrównolegla** — wszystkie argumenty trafiają do jednego procesu.
- **Wyjście procesów równoległych się przeplata** — wyniki do osobnych plików albo `parallel -k`.
- **Polecenia niszczące najpierw na sucho**: `… | xargs -0 -r echo rm`, potem właściwe. `rm` przenosi
  do kosza; `xargs` nie uruchamia funkcji powłoki (w sesji Claude `find`, `grep` to funkcje), tylko pliki z PATH.
- Kod wyjścia 123 oznacza, że któreś wywołanie zakończyło się błędem.

## Przepisy

### Nazwa ze spacją: z -0 i bez

```bash przepis
touch "raport roczny.txt"
find . -name '*.txt' -print0 | xargs -0 -n1 echo
find . -name '*.txt' | xargs -n1 echo | wc -l
# oczekiwane: ./raport roczny.txt
# oczekiwane: 2
```

### Pusta lista z -r i bez

```bash przepis
printf '' | xargs echo uruchomiono-bez-r
printf '' | xargs -r echo uruchomiono-z-r
echo koniec
# oczekiwane: uruchomiono-bez-r
# oczekiwane: koniec
```

### Równolegle tylko z -n

```bash przepis
printf 'a\0b\0' | xargs -0 -P2 echo
printf 'a\0b\0' | xargs -0 -P2 -n1 echo | sort | paste -sd,
# oczekiwane: a b
# oczekiwane: a,b
```

### Argument w środku polecenia i kod błędu

```bash przepis
mkdir kopie && touch a.csv b.csv
printf '%s\n' a.csv b.csv | xargs -I {} cp {} kopie/{}.bak
ls kopie | paste -sd' '
printf '1\n2\n' | xargs -n1 sh -c 'exit $0' || echo "kod=$?"
# oczekiwane: a.csv.bak b.csv.bak
# oczekiwane: kod=123
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `xargs` · danaco-id-0369 · plik `SKILL.md`
