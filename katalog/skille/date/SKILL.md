---
name: date
description: "Wypisuje i formatuje datę i czas, przelicza daty względne i znaczniki uniksowe (uutils coreutils 0.10; zegar serwera w UTC). Używaj przy zleceniach: znacznik czasu w nazwie pliku albo logu, data za 14 dni albo tydzień temu, ile dni do terminu, zamiana timestampu na datę i odwrotnie, data w ISO 8601, godzina w czasie polskim, przeliczenie wokół zmiany czasu, data modyfikacji pliku. Obliczenia na wielu datach z pliku rób w python3 albo mlr, czas pliku ustawia touch."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0263
  program: date
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# date

`date` (uutils coreutils 0.10.0) wypisuje bieżący albo podany (`-d`) czas w wybranym formacie. Serwer
działa w strefie UTC, sesje mają `LANG=pl_PL.UTF-8` (nazwy dni i miesięcy po polsku).

## Kiedy użyć, a kiedy innego programu

- Jedna data: format, przesunięcie, timestamp, strefa — `date`.
- Setki dat z pliku (różnice, grupowanie): `python3` (`datetime`, `zoneinfo`) albo `mlr`.
- Ustawienie czasu pliku: `touch -d`; wyszukiwanie po czasie: `find -newermt`.
- Zegara systemu nie zmieniaj (`date -s`) — to zadanie administratora i NTP.

## Najczęstsze formaty

| Cel | Polecenie | Przykład |
|---|---|---|
| nazwa pliku | `date +%Y%m%d-%H%M%S` | `20261010-030229` |
| katalog dzienny | `date +%F` | `2026-10-10` |
| log techniczny | `date -u -Iseconds` | `2026-10-10T03:02:29+00:00` |
| nagłówek poczty | `date -R` | `Sat, 10 Oct 2026 03:02:29 +0000` |
| timestamp | `date +%s`; odwrotnie `date -u -d @1780000000` | |
| data pliku | `date -r PLIK +%F` | |

## Pułapki

- **UTC.** Godzina dla klienta w Polsce: `TZ=Europe/Warsaw date …`. W obliczeniach różnic dodawaj `-u`.
- **Język.** `%A`, `%B` zależą od `LANG` (`poniedziałek` w sesji, `Saturday` z `LC_ALL=C`) — w nazwach
  plików tylko formaty liczbowe.
- **`-d` rozumie tylko angielskie opisy**: `next monday`, `+14 days`, `yesterday`; `jutro` → `invalid date`;
  `last day of month` też nie działa — ostatni dzień miesiąca: `date -d "$(date +%Y-%m-01) +1 month -1 day"`.
- **Przepełnienie miesiąca.** `2026-01-31 +1 month` daje `2026-03-03`, nie koniec lutego.
- **Datę bazową podawaj jawnie**, żeby termin nie zależał od dnia uruchomienia.

## Przepisy

### Data względna i liczba dni do terminu

```bash przepis
date -d '2026-10-01 +14 days' +%F
echo dni=$(( ($(date -u -d 2026-12-24 +%s) - $(date -u -d 2026-10-01 +%s)) / 86400 ))
# oczekiwane: 2026-10-15
# oczekiwane: dni=84
```

### Timestamp w obie strony

```bash przepis
date -u -d @1780000000 -Iseconds
date -u -d '2026-01-01 00:00:00' +%s
# oczekiwane: 2026-05-28T20:26:40+00:00
# oczekiwane: 1767225600
```

### Czas polski wokół zmiany czasu

```bash przepis
TZ=Europe/Warsaw date -d '2026-03-29 01:30 UTC' '+%F %T %Z'
TZ=Europe/Warsaw date -d '2026-10-25 01:30 UTC' '+%F %T %Z'
# oczekiwane: 2026-03-29 03:30:00 CEST
# oczekiwane: 2026-10-25 02:30:00 CET
```

### Ostatni dzień miesiąca i przepełnienie

```bash przepis
date -d '2026-02-01 +1 month -1 day' +%F
date -d '2026-01-31 +1 month' +%F
# oczekiwane: 2026-02-28
# oczekiwane: 2026-03-03
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `date` · danaco-id-0263 · plik `SKILL.md`
