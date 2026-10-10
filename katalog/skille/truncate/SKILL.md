---
name: truncate
description: "Ustawia rozmiar pliku: -s 0 zeruje zawartość bez zmiany i-węzła (dziennik otwarty przez proces), -s 1G tworzy plik rzadki, -s N przycina, -s +N i -s -N zmieniają rozmiar względnie, -c nie tworzy brakujących plików (uutils coreutils 0.10). Używaj przy zerowaniu rosnącego dziennika bez restartu procesu, tworzeniu pliku testowego o zadanym rozmiarze i przycinaniu pliku do długości w bajtach, a także gdy du i ls pokazują różne rozmiary. Ucięte dane znikają bez kosza — pliki do usunięcia kasuj rm."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0354
  program: truncate
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# truncate

`truncate` (uutils coreutils 0.10.0) zmienia rozmiar pliku w miejscu: skraca (dane przepadają) albo
wydłuża dziurą zer, która nie zajmuje miejsca (plik rzadki). I-węzeł się nie zmienia.

## Kiedy użyć, a kiedy innego programu

- Wyzerowanie dziennika, który usługa trzyma otwarty: `truncate -s 0`.
- Plik testowy o zadanym rozmiarze: `truncate -s 1G` (bez zapisu danych).
- Plik ma zniknąć: `rm` (kosz); zmiana pliku czytanego przez inny proces: zapis atomowy `mktemp` + `mv`.
- Przycięcie tekstu po wierszach lub znakach: `head -n`, `cut` — `truncate` liczy bajty.

## Rozmiary

| Wywołanie | Efekt |
|---|---|
| `-s 0` | pusty plik (tworzy go, jeśli nie ma — chyba że `-c`) |
| `-s 1G`, `-s 10M` | plik rzadki o tym rozmiarze logicznym |
| `-s +10` / `-s -5` | wydłuża / skraca o podaną liczbę bajtów |
| `-r WZOR` | rozmiar jak w pliku wzorcowym |

## Pułapki

- **Bez kosza.** Ucięta treść znika natychmiast, także w projektach (nakładka `rm` tu nie działa).
- **Proces bez trybu dopisywania** pisze dalej od starej pozycji: po `-s 0` plik dostaje dziurę zer
  i znowu ma dawny rozmiar. Działa poprawnie dla dzienników otwartych w trybie dopisywania (`>>`).
- **Plik rzadki**: `ls -l` i `stat -c %s` pokazują 1 GB, `du` — 0. Kopia `cp` zachowuje rzadkość,
  `cp --sparse=never` i potoki zapisują pełny rozmiar.
- **Cięcie w bajtach** może przeciąć znak UTF-8 (polskie litery mają 2 bajty).
- **Literówka tworzy pusty plik** — przy samym przycinaniu dodaj `-c`.

## Przepisy

### Zerowanie bez zmiany i-węzła

```bash przepis
printf 'a\nb\n' > t.log
przed=$(stat -c %i t.log); truncate -s 0 t.log
[ "$przed" = "$(stat -c %i t.log)" ] && echo "ten-sam-inode $(stat -c %s t.log)"
# oczekiwane: ten-sam-inode 0
```

### Plik rzadki: rozmiar logiczny i zajętość

```bash przepis
truncate -s 1G rzadki.bin
stat -c %s rzadki.bin
du -s rzadki.bin | cut -f1
# oczekiwane: 1073741824
# oczekiwane: 0
```

### Dziennik otwarty bez dopisywania i z dopisywaniem

```bash przepis
exec 3> zwykly.log; echo linia >&3; truncate -s 0 zwykly.log; echo po >&3; exec 3>&-
exec 4>> dopisywany.log; echo linia >&4; truncate -s 0 dopisywany.log; echo po >&4; exec 4>&-
stat -c '%s %n' zwykly.log dopisywany.log
# oczekiwane: 9 zwykly.log
# oczekiwane: 3 dopisywany.log
```

### Zmiana względna i -c

```bash przepis
printf abcdef > p.txt
truncate -s -3 p.txt && cat p.txt && echo
truncate -c -s 0 brak.txt; [ ! -e brak.txt ] && echo nie-utworzono
# oczekiwane: abc
# oczekiwane: nie-utworzono
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `truncate` · danaco-id-0354 · plik `SKILL.md`
