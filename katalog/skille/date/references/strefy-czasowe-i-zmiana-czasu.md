---
skill: date
danaco-id: danaco-id-0263
program: date
plik: references/strefy-czasowe-i-zmiana-czasu.md
temat: "Strefy czasowe: UTC serwera, TZ=Europe/Warsaw, zmiana czasu, terminy dla klienta, zapis z przesunięciem"
---

# Strefy czasowe i zmiana czasu

## Kiedy czytać ten plik

Czytaj go, gdy godzina w raporcie lub terminie jest przesunięta o jedną albo dwie godziny, gdy termin ma być
podany w czasie polskim, gdy zbliża się zmiana czasu albo gdy zapisujesz znacznik czasu w logu.

## Zegar serwera

Zegar serwera `danaco-nexus` działa w UTC. Strefa systemu to UTC (`timedatectl show -p Timezone --value`).
`date` bez zmian wypisuje więc czas UTC. Godzina „9:00” dla klienta w Polsce wymaga jawnej strefy.

## Czas polski: TZ=Europe/Warsaw

Zmienna `TZ` ustawia strefę dla jednego polecenia:

```bash
TZ=Europe/Warsaw date '+%F %T %Z'
TZ=Europe/Warsaw date -d '2026-10-25 01:30 UTC' '+%F %T %Z'
```

Drugie polecenie zwraca `2026-10-25 02:30:00` w czasie środkowoeuropejskim (po zmianie czasu 25.10.2026).
Skrót strefy (`CET`, `CEST`) zależy od implementacji i daty; do porównań używaj formatów liczbowych.

## Zmiana czasu

Czas zimowy wraca w ostatnią niedzielę października. 25.10.2026 godzina 02:30 lokalna występuje dwa razy.
Zapis terminu w czasie lokalnym bywa więc dwuznaczny. Zasady:

1. Terminy i znaczniki w logach zapisuj w UTC (`date -u`) albo z przesunięciem strefy (`+%FT%T%:z`, a w
   `-I` argument `seconds`).
2. Konwersję na czas polski wykonuj dopiero przy wyświetlaniu dla klienta.
3. Dla terminów w okolicy zmiany czasu zawsze podawaj przesunięcie strefy.

## Wejście w określonej strefie

Strefę wejścia podaje się w zmiennej `TZ` przy poleceniu, a nie jako nazwę strefy na końcu opisu daty.
Zapis `date -d '2026-10-25 02:30 Europe/Warsaw'` może zakończyć się `invalid date`. Poprawnie:

```bash
TZ=Europe/Warsaw date -d '2026-10-25 02:30' '+%F %T %z'
```

oraz konwersja na UTC przez `-u`:

```bash
TZ=Europe/Warsaw date -u -d '2026-10-25 02:30' '+%F %T'
```

Wynik takich poleceń zależy od implementacji; przy wątpliwości porównaj z `python3`, który ma pełną bazę
stref (`zoneinfo`).

## Znaczniki w logach i nazwach plików

| Zastosowanie | Format |
|---|---|
| nazwa pliku | `+%Y%m%d-%H%M%S` (UTC albo jawna strefa w nazwie) |
| log | `-Iseconds` z `-u` |
| termin dla klienta | `TZ=Europe/Warsaw date ...` |
| obliczenia | znacznik uniksowy `+%s` z `-u` |

## Obliczenia na wielu datach

Obliczenia na wielu datach z pliku (różnice, grupowanie) wykonuj w `python3` albo `mlr`, nie w pętli
`date`. Pojedyncze polecenie `date` uruchamia osobny proces, co przy tysiącach dat jest wolne.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| godzina przesunięta o 1 lub 2 godziny | serwer w UTC | `TZ=Europe/Warsaw` |
| termin dwuznaczny w nocy zmiany czasu | czas lokalny bez przesunięcia | zapis w UTC lub z `%:z` |
| `invalid date` przy nazwie strefy w opisie | strefa nie jest częścią opisu | `TZ=...` przed poleceniem |
| różne wyniki na dwóch maszynach | inna strefa systemowa | jawne `TZ` w skrypcie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `date` · danaco-id-0263 · plik `references/strefy-czasowe-i-zmiana-czasu.md`
