---
name: nl
description: "Numeruje wiersze pliku z kontrolą formatu: numerowanie także pustych wierszy (-b a), tylko pasujących do wzorca (-b pREGEX), szerokość (-w), separator (-s), zera wiodące (-n rz), krok i numer startowy (uutils coreutils 0.10 na danaco-nexus). Sięgaj po ten skill, gdy trzeba zacytować fragment pliku z numerami wierszy zgodnymi z edytorem, przygotować ponumerowaną listę do raportu, numerować tylko wybrane wiersze, i gdy numery z nl nie zgadzają się z numerami wierszy w pliku."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0153
  program: nl
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# nl

`nl` dopisuje numery przed wierszami. Na serwerze to uutils coreutils 0.10.0; wersja GNU: `gnunl`.
Domyślnie numeruje tylko niepuste wiersze, z numerem szerokości 6 i tabulatorem po numerze.

## Kiedy `nl`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| numery z formatem (szerokość, separator, zera, tylko wybrane wiersze) | `nl` |
| szybki podgląd z numerami | `cat -n` |
| numery wierszy pasujących do wzorca | `grep -n`, `rg -n` |
| numer i treść jednego zakresu | `sed -n '40,60{=;p}'` albo `nl -b a … \| sed -n '40,60p'` |

## Najczęstsze wywołania

```bash
nl -b a -w 3 -s ': ' umowa.txt | sed -n '40,60p'   # cytat z numerami jak w edytorze
nl -b 'p^##' notatki.md                             # numeruj tylko nagłówki drugiego poziomu
nl -n rz -w 4 lista.txt                             # 0001, 0002, …
nl -v 10 -i 10 kroki.txt                            # 10, 20, 30, …
```

## Pułapki

- Domyślne `-b t` pomija puste wiersze, więc numery rozjeżdżają się z numerami w edytorze.
  Do cytowania zawsze `-b a`.
- Domyślny separator to tabulator; w Markdownie i raporcie ustaw `-s ': '`.
- Wiersze składające się wyłącznie z `\:\:\:`, `\:\:` albo `\:` to znaczniki stron logicznych:
  nl wypisuje je jako puste i zeruje licznik. W takich plikach użyj `cat -n` albo
  `awk '{print NR": "$0}'`.

## Przepisy

```bash przepis
printf 'a\n\nb\n' | nl -b a -w 3 -s ': ' | tail -n 1
# oczekiwane: 3: b
```

```bash przepis
printf 'a\n\nb\n' | nl | tail -n 1
# oczekiwane: 2	b
```

```bash przepis
printf '# Tytuł\n## Wstęp\ntekst\n## Wyniki\n' | nl -b 'p^##' -w 1 -s '. ' | tail -n 1
# oczekiwane: 2. ## Wyniki
```

```bash przepis
printf 'x\ny\n' | nl -n rz -w 4 | head -n 1
# oczekiwane: 0001	x
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `nl` · danaco-id-0153 · plik `SKILL.md`
