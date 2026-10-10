---
name: rev
description: "Odwraca kolejność znaków w każdym wierszu, poprawnie także dla polskich liter w UTF-8 (rev z util-linux 2.41 na danaco-nexus, pakiet bsdextrautils). Sięgaj po ten skill, gdy trzeba wyciągnąć ostatnie pole przy zmiennej liczbie pól (rev | cut -d. -f1 | rev), zebrać rozszerzenia plików z listy ścieżek, odciąć ostatni element ścieżki, odwrócić napis w skrypcie albo posortować wiersze od końca (np. domeny). Do odwrócenia kolejności wierszy służy tac, nie rev."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0210
  program: rev
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "util-linux 2.41.3"
---

# rev

`rev [-0] [plik…]` wypisuje każdy wiersz od końca. To program z util-linux 2.41.3
(`/usr/bin/rev`, pakiet `bsdextrautils`), nie z coreutils; pomoc jest po polsku (`rev --help`).
Znaki liczy według locale, więc przy `pl_PL.UTF-8` polskie litery zostają całe.

## Kiedy `rev`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| ostatnie pole przy zmiennej liczbie pól, w czystym potoku | `rev \| cut -dX -f1 \| rev` |
| ostatnie pole z możliwością warunków | `awk -F. '{print $NF}'` |
| odwrócenie kolejności wierszy | `tac` |
| nazwa pliku bez katalogu / katalog | `basename`, `dirname` |

## Najczęstsze wywołania

```bash
find . -type f | rev | cut -d. -f1 | rev | sort | uniq -c | sort -rn   # statystyka rozszerzeń
rev domeny.txt | sort | rev                                            # grupowanie po końcówce domeny
printf 'a\0b\0' | rev -0                                               # rekordy rozdzielone NUL
```

## Pułapki

- Odwraca znaki, nie pola: ostatnie pole daje dopiero `rev | cut | rev`.
- Plik w cp1250 albo pod `LC_ALL=C` jest odwracany bajtowo i polskie litery się psują —
  najpierw `iconv -f cp1250 -t utf-8`, a w skryptach nie ustawiaj `LC_ALL=C` dla `rev`.
- Plik bez rozszerzenia przechodzi przez `rev | cut -d. -f1 | rev` w całości (jako „rozszerzenie”
  wychodzi cała ścieżka) — odfiltruj go wcześniej (`find -name '*.*'`).

## Przepisy

```bash przepis
echo 'Łódź' | rev
# oczekiwane: źdóŁ
```

```bash przepis
printf 'a/b/raport.tar.gz\nnotatki.txt\n' | rev | cut -d. -f1 | rev | paste -sd,
# oczekiwane: gz,txt
```

```bash przepis
printf 'www.example.com\napi.danaco.pl\nsklep.danaco.pl\n' | rev | sort | rev | paste -sd' '
# oczekiwane: api.danaco.pl sklep.danaco.pl www.example.com
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rev` · danaco-id-0210 · plik `SKILL.md`
