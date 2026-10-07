---
skill: date
danaco-id: danaco-id-0263
program: date
plik: references/formaty-i-daty-wzgledne.md
temat: "Formatowanie daty i czasu (+FORMAT, -I), daty względne (-d), znaczniki uniksowe, język nazw dni i miesięcy"
---

# Formaty, daty względne i znaczniki uniksowe

## Kiedy czytać ten plik

Czytaj go, gdy budujesz format daty do nazwy pliku, logu albo raportu, gdy przeliczasz datę względną („za 14
dni”, „tydzień temu”), gdy zamieniasz znacznik uniksowy na datę i odwrotnie albo gdy nazwy dni i miesięcy
wychodzą w nieoczekiwanym języku.

## Wersja programu

`date` na serwerze pochodzi z uutils coreutils 0.10. Zegar serwera działa w UTC. Niżej podano składnię
potwierdzoną w rejestrze oraz powszechne dyrektywy formatu stosowane we wszystkich implementacjach `date`.

## Format wyjścia: +FORMAT

Argument zaczynający się od plusa ustawia format wyjścia.

| Dyrektywa | Znaczenie | Przykład |
|---|---|---|
| `%F` | data w formie `RRRR-MM-DD` | `2026-10-15` |
| `%T` | czas w formie `GG:MM:SS` | `20:26:40` |
| `%Y`, `%m`, `%d` | rok, miesiąc, dzień | `2026`, `10`, `15` |
| `%H`, `%M`, `%S` | godzina, minuta, sekunda | `20`, `26`, `40` |
| `%s` | znacznik uniksowy (sekundy od 1970-01-01 UTC) | `1780000000` |
| `%Z` | skrót strefy czasowej | `UTC` |
| `%z` | przesunięcie strefy | `+0000` |

Połączenia stosowane w nazwach plików:

```bash
date +%F
date +%Y%m%d-%H%M%S
```

Pierwsza daje `2026-10-15`, druga `20261015-202640`. Do nazw plików używaj wyłącznie formatów liczbowych: nie
zależą od języka sesji.

## Format ISO 8601: -I

Opcja `-I` wypisuje datę w formacie ISO 8601. Z argumentem `seconds` dodaje czas z przesunięciem strefy:

```bash
date -d @1780000000 -u -Iseconds
```

Wynik: `2026-05-28T20:26:40+00:00`. Opcja `-u` wymusza UTC.

## Daty względne: -d

Opcja `-d` przyjmuje opis daty zamiast bieżącego czasu. Potwierdzone przykłady:

| Polecenie | Wynik |
|---|---|
| `date -d '2026-10-01 +14 days' +%F` | `2026-10-15` |
| `date -d '2026-01-01 +7 days' +%F` | `2026-01-08` |
| `date -d @1780000000 -u -Iseconds` | `2026-05-28T20:26:40+00:00` |

Wzorzec: data bazowa, liczba ze znakiem, jednostka (`days`, `weeks`, `hours`). Dla terminów podawaj datę
bazową jawnie, żeby wynik nie zależał od dnia uruchomienia.

## Znaczniki uniksowe

- Znacznik na datę: `date -d @1780000000 -u '+%F %T'`.
- Data na znacznik: `date -u -d '2026-01-01 00:00:00' +%s` zwraca `1767225600`.
- Różnica w dniach: `echo $(( ($(date -u -d 2026-12-24 +%s) - $(date -u -d 2026-10-01 +%s)) / 86400 ))`
  zwraca `84`.

Znacznik uniksowy liczony jest w UTC, więc przy obliczeniach dodawaj `-u`, żeby uniknąć wpływu strefy
sesji.

## Język nazw dni i miesięcy

Nazwy dni i miesięcy (`%A`, `%B`) zależą od zmiennej `LANG`. W sesji po polsku wypisują się po polsku, a w
środowisku wyczyszczonym (`env -i`) po angielsku. W skryptach i nazwach plików używaj formatów liczbowych.
Gdy potrzebna jest stała nazwa, ustaw `LC_ALL=C`.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| nazwa miesiąca po angielsku w skrypcie | środowisko bez `LANG` | formaty liczbowe albo `LC_ALL=C` |
| wynik różny o jeden dzień | wspólne użycie czasu lokalnego i UTC | `-u` w obliczeniach |
| `invalid date` | opis daty nierozpoznany | data w formie `RRRR-MM-DD` i jawna jednostka |
| termin zależy od dnia uruchomienia | brak daty bazowej | jawna data bazowa w `-d` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `date` · danaco-id-0263 · plik `references/formaty-i-daty-wzgledne.md`
