---
name: date
description: "date (uutils coreutils 0.10) wypisuje i formatuje datę i czas (+%F, -Iseconds, -u), przelicza daty względne (-d '2026-10-01 +7 days') i znaczniki uniksowe (-d @1780000000); zegar serwera działa w UTC, czas polski wymaga TZ=Europe/Warsaw. Sięgaj po ten skill przy zleceniach: znacznik czasu w nazwie pliku albo logu, data za 14 dni albo tydzień temu, zamiana znacznika uniksowego na datę, data w formacie ISO 8601, ile dni do terminu, godzina w czasie polskim, zmiana czasu. Obliczenia na wielu datach z pliku (różnice, grupowanie) to python3 lub mlr."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program date (uutils coreutils): MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0263
  program: date
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10"
---

# date

Skill programu `date`: data, czas, strefy i arytmetyka dat w powłoce. Ten plik jest rdzeniem i mapą paczki;
szczegóły tematyczne leżą w plikach `references/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `date`

`date` (uutils coreutils 0.10) wypisuje bieżącą datę i czas albo datę podaną przez `-d`, w wybranym formacie.
Zegar serwera `danaco-nexus` działa w UTC.

Co robi `date`:

- wypisuje datę i czas w formacie `+FORMAT` (na przykład `+%F`, `+%Y%m%d-%H%M%S`),
- wypisuje datę w ISO 8601 (`-I`, `-Iseconds`),
- przelicza daty względne (`-d '2026-10-01 +14 days'`),
- zamienia znaczniki uniksowe (`-d @1780000000`) i odwrotnie (`+%s`),
- przelicza strefy czasowe przez zmienną `TZ`.

Czego `date` nie robi:

- nie służy do obliczeń na wielu datach z pliku (różnice, grupowanie): to `python3` albo `mlr`,
- nie ustawia zegara serwera (zmiana czasu należy do operatora),
- nie wypisuje nazw dni i miesięcy w stałym języku: zależą od `LANG`.

## 2. Kiedy użyć `date`, a kiedy innego programu

| Zadanie | Wybór |
|---|---|
| znacznik czasu w nazwie pliku albo logu | `date +%Y%m%d-%H%M%S` |
| data za 14 dni albo tydzień temu | `date -d 'DATA +14 days' +%F` |
| zamiana znacznika uniksowego na datę | `date -d @ZNACZNIK -u '+%F %T'` |
| data w formacie ISO 8601 | `date -Iseconds` |
| ile dni do terminu | arytmetyka na `date +%s` |
| godzina w czasie polskim | `TZ=Europe/Warsaw date` |
| ustawienie czasu pliku | `touch` |
| obliczenia na wielu datach z pliku | `python3`, `mlr` |

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `date` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/date` |
| implementacja | uutils coreutils 0.10 |
| strefa serwera | UTC |
| dziedzina w rejestrze | devops |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| test działania | `date -d '2026-01-01 +7 days' +%F` zwraca `2026-01-08` |
| powiązane programy | `touch`, `python3`, `mlr` |

Gdzie działa:

- na `danaco-nexus` polecenie `date` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

## 4. Składnia

```bash
date [opcje] [+FORMAT]
date -d '2026-10-01 +14 days' +%F
```

### Opcje

| Opcja | Znaczenie |
|---|---|
| `+FORMAT` | format wyjścia, na przykład `+%F`, `+%Y%m%d-%H%M%S` |
| `-d OPIS` | użyj podanej daty zamiast bieżącej; obsługuje `@ZNACZNIK` |
| `-u` | czas UTC |
| `-I`, `-Iseconds` | ISO 8601, z czasem i przesunięciem strefy |

Formaty, dyrektywy i daty względne: `references/formaty-i-daty-wzgledne.md`. Strefy i zmiana czasu:
`references/strefy-czasowe-i-zmiana-czasu.md`.

## 5. Zasady działania

1. Zegar serwera działa w UTC. Dla czasu polskiego dodaj `TZ=Europe/Warsaw date ...`.
2. Nazwy dni i miesięcy zależą od `LANG`. W sesji po polsku wychodzą po polsku, w środowisku bez `LANG`
   (`env -i`) po angielsku. W nazwach plików używaj formatów liczbowych: `+%F` i `+%Y%m%d-%H%M%S`.
3. Dla terminów podawaj datę bazową jawnie, żeby wynik nie zależał od dnia uruchomienia.
4. W obliczeniach dodawaj `-u`, żeby strefa sesji nie przesuwała wyniku.
5. Zapisuj terminy w UTC albo z przesunięciem strefy (`-Iseconds`), szczególnie w okolicy zmiany czasu.
6. Dla wielu dat z pliku użyj `python3` albo `mlr`; pętla `date` uruchamia osobny proces dla każdej daty.

## 6. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu.

### Przepis 1: test działania

```bash przepis
date -d '2026-01-01 +7 days' +%F
# oczekiwane: 2026-01-08
```

### Przepis 2: data za 14 dni

```bash przepis
date -d '2026-10-01 +14 days' +%F
# oczekiwane: 2026-10-15
```

### Przepis 3: znacznik uniksowy na datę ISO

```bash przepis
date -d @1780000000 -u -Iseconds
# oczekiwane: 2026-05-28T20:26:40+00:00
```

### Przepis 4: data na znacznik uniksowy

```bash przepis
date -u -d '2026-01-01 00:00:00' +%s
# oczekiwane: 1767225600
```

### Przepis 5: liczba dni do terminu

```bash przepis
echo dni=$(( ($(date -u -d 2026-12-24 +%s) - $(date -u -d 2026-10-01 +%s)) / 86400 ))
# oczekiwane: dni=84
```

### Przepis 6: znacznik w nazwie pliku

```bash przepis
nazwa="raport-$(date +%Y%m%d-%H%M%S).txt"
echo "$nazwa" | grep -Eq '^raport-[0-9]{8}-[0-9]{6}\.txt$' && echo nazwa-poprawna
# oczekiwane: nazwa-poprawna
```

### Przepis 7: czas polski po zmianie czasu

```bash przepis
TZ=Europe/Warsaw date -d '2026-10-25 01:30 UTC' '+%F %T'
# oczekiwane: 2026-10-25 02:30:00
```

### Przepis 8: strefa serwera

```bash przepis
date -u +%Z
# oczekiwane: UTC
```

### Przepis 9: ustawienie zegara systemu

```bash przepis-bez-uruchomienia
# powód: zmiana zegara serwera wymaga uprawnień administratora i należy do operatora
date -s '2026-10-01 12:00:00'
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| godzina przesunięta o 1 lub 2 godziny | serwer w UTC | `TZ=Europe/Warsaw` |
| nazwa miesiąca po angielsku | środowisko bez `LANG` | format liczbowy albo `LC_ALL=C` |
| termin zależy od dnia uruchomienia | brak daty bazowej | jawna data w `-d` |
| `invalid date` | opis daty nierozpoznany | data `RRRR-MM-DD` i jawna jednostka |
| wynik o dzień inny | mieszanie czasu lokalnego i UTC | `-u` w obliczeniach |
| nazwa pliku z polskimi znakami | format z `%B` lub `%A` | `+%Y%m%d` |
| termin dwuznaczny w nocy zmiany czasu | czas lokalny bez przesunięcia | UTC albo `-Iseconds` |

## 8. Weryfikacja wyniku

1. Wynik zgodny z oczekiwanym dla daty bazowej (na przykład `2026-10-01 +14 days` to `2026-10-15`).
2. Strefa jawna: UTC (`-u`) albo `TZ=...`.
3. Format liczbowy w nazwach plików.
4. Liczba dni do terminu zgodna z ręcznym sprawdzeniem granic miesięcy.
5. Znacznik uniksowy odwracalny: `date -d @ZNACZNIK -u` zwraca oryginalną datę.

## 9. Scenariusze zleceń

### Scenariusz A: znacznik czasu do nazwy pliku

1. `date +%Y%m%d-%H%M%S`.
2. Dołącz do nazwy: `raport-$(date +%Y%m%d-%H%M%S).txt`.

### Scenariusz B: termin za określoną liczbę dni

1. Ustal datę bazową.
2. `date -d 'DATA_BAZOWA +N days' +%F`.
3. Dla terminu w czasie polskim dodaj `TZ=Europe/Warsaw`.

### Scenariusz C: zamiana znacznika z logu

1. `date -d @ZNACZNIK -u '+%F %T'` albo `-Iseconds`.
2. Dla wielu wierszy użyj `python3` lub `mlr`.

### Scenariusz D: ile dni do daty

1. Różnica `date -u -d DATA +%s` minus `date -u +%s`.
2. Podziel przez 86400.

### Scenariusz E: godzina dla klienta w Polsce

1. `TZ=Europe/Warsaw date -d 'DATA GODZINA UTC' '+%F %T'`.
2. W okolicy zmiany czasu podaj przesunięcie strefy.

## 10. Lista kontrolna

- [ ] strefa wiadoma (UTC albo `TZ`),
- [ ] data bazowa jawna dla dat względnych,
- [ ] format liczbowy w nazwach plików,
- [ ] `-u` w obliczeniach na znacznikach,
- [ ] wynik porównany z ręcznym sprawdzeniem granic miesięcy.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| znacznik uniksowy | liczba sekund od 1970-01-01 00:00:00 UTC |
| ISO 8601 | zapis daty i czasu `RRRR-MM-DDTGG:MM:SS+00:00` |
| UTC | czas uniwersalny, strefa serwera |
| `TZ` | zmienna ustawiająca strefę czasową dla polecenia |
| `LANG` | zmienna ustawiająca język nazw dni i miesięcy |
| data względna | opis daty od daty bazowej, na przykład `+14 days` |

## 12. Mapa: cel i polecenie

| Cel | Polecenie |
|---|---|
| bieżąca data | `date +%F` |
| bieżący czas | `date +%T` |
| nazwa pliku z czasem | `date +%Y%m%d-%H%M%S` |
| ISO 8601 | `date -Iseconds` |
| UTC | `date -u` |
| data za N dni | `date -d 'DATA +N days' +%F` |
| data N dni temu | `date -d 'DATA -N days' +%F` |
| znacznik na datę | `date -d @ZNACZNIK -u '+%F %T'` |
| data na znacznik | `date -u -d 'DATA' +%s` |
| czas polski | `TZ=Europe/Warsaw date` |

## 13. Wzorce wywołań

Znacznik czasu dla logu:

```bash
date -u -Iseconds
```

Nazwa kopii z czasem:

```bash
cp plik "plik-$(date +%Y%m%d-%H%M%S)"
```

Termin za 14 dni od dnia dzisiejszego, jako data:

```bash
date -d "$(date +%F) +14 days" +%F
```

Godzina w Polsce dla zlecenia:

```bash
TZ=Europe/Warsaw date '+%F %T'
```

Dni między dwiema datami:

```bash
echo $(( ($(date -u -d 2026-12-24 +%s) - $(date -u -d 2026-10-01 +%s)) / 86400 ))
```

Daty i nazwy plików zastąp wartościami ze zlecenia.

## 14. Diagnoza problemów w kolejności kontroli

1. **Zła godzina.** Sprawdź strefę: serwer w UTC, klient w Polsce.
2. **`invalid date`.** Zapisz datę jako `RRRR-MM-DD` z jawną jednostką.
3. **Nazwy po angielsku.** Środowisko bez `LANG`; użyj formatów liczbowych.
4. **Wynik o dzień inny.** Dodaj `-u` do obliczeń.
5. **Niespójne wyniki między maszynami.** Podaj `TZ` jawnie.
6. **Wolne przetwarzanie wielu dat.** `python3` lub `mlr`.

## 15. Szablon notatki z obliczenia daty

Dla każdego obliczenia zapisz w tej samej kolejności:

1. Data bazowa i strefa.
2. Operacja (dodanie dni, różnica, zamiana znacznika).
3. Polecenie dosłownie.
4. Wynik.
5. Sprawdzenie niezależne (ręczne albo drugi sposób).

Zasady notatki: strefę zawsze zapisuj jawnie.

## 16. Decyzje przy niejednoznacznej sytuacji

| Sytuacja | Decyzja |
|---|---|
| termin w okolicy zmiany czasu | UTC albo z przesunięciem strefy |
| nazwa pliku | format liczbowy |
| wiele dat z pliku | `python3`, `mlr` |
| wymagana stała nazwa miesiąca | `LC_ALL=C` |
| termin dla klienta w Polsce | `TZ=Europe/Warsaw` |
| log techniczny | UTC, `-Iseconds` |

## 17. Czego nie robić

- Nie używaj nazw miesięcy ani dni w nazwach plików.
- Nie zakładaj, że serwer działa w czasie polskim.
- Nie ustawiaj zegara systemu: należy do operatora.
- Nie przetwarzaj tysięcy dat pętlą `date`.
- Nie mieszaj czasu lokalnego i UTC w jednym obliczeniu.

## 18. Pomiary

Sprawdzone 01 i 02.10.2026:

| Polecenie | Wynik |
|---|---|
| `date -d '2026-10-01 +14 days' +%F` | `2026-10-15` |
| `date -d @1780000000 -u -Iseconds` | `2026-05-28T20:26:40+00:00` |
| `date -d '2026-01-01 +7 days' +%F` | `2026-01-08` |

## 19. Łączenie z innymi programami

- `touch`: ustawienie czasu pliku z wynikiem `date`.
- `python3`, `mlr`: obliczenia na wielu datach.
- `find`: filtry po czasie (`-newermt`, `-mtime`).
- `cron`, `systemd`: terminy zadań (w UTC).

## 20. Przykładowe zlecenia i sposób wykonania

| Zlecenie | Wykonanie |
|---|---|
| „Dodaj znacznik czasu do nazwy pliku” | `date +%Y%m%d-%H%M%S` |
| „Jaka data za 14 dni” | `date -d 'DATA +14 days' +%F` |
| „Zamień timestamp z logu” | `date -d @ZNACZNIK -u '+%F %T'` |
| „Ile dni do terminu” | arytmetyka na `+%s` z `-u` |
| „Podaj godzinę w Polsce” | `TZ=Europe/Warsaw date` |

Po każdym zleceniu zapisz w raporcie: polecenie, strefę i wynik.

## 21. Kolejność pracy od początku

1. Ustal strefę i datę bazową.
2. Wybierz format (liczbowy do nazw, ISO do logów).
3. Wykonaj polecenie i porównaj z ręcznym sprawdzeniem.
4. Zapisz wynik razem ze strefą.

## 21a. Wartości kontrolne

Wartości do sprawdzenia, że `date` zwraca poprawne wyniki (obliczone z definicji znacznika uniksowego i
potwierdzone w rejestrze):

| Polecenie | Oczekiwany wynik |
|---|---|
| `date -d '2026-01-01 +7 days' +%F` | `2026-01-08` |
| `date -d '2026-10-01 +14 days' +%F` | `2026-10-15` |
| `date -d @1780000000 -u -Iseconds` | `2026-05-28T20:26:40+00:00` |
| `date -u -d '2025-01-01 00:00:00' +%s` | `1735689600` |
| `date -u -d '2026-01-01 00:00:00' +%s` | `1767225600` |
| `date -d @1735689600 -u '+%F %T'` | `2025-01-01 00:00:00` |

Różnica między dwoma ostatnimi znacznikami to 31 536 000 s, czyli 365 dni po 86 400 s: rok 2025 nie jest
przestępny.

## 21b. Arytmetyka na sekundach

| Jednostka | Sekundy |
|---|---|
| minuta | 60 |
| godzina | 3600 |
| doba | 86 400 |
| tydzień | 604 800 |
| rok zwykły | 31 536 000 |

Wzorzec: odejmij dwa znaczniki (`+%s` z `-u`) i podziel przez liczbę sekund jednostki. Dzielenie całkowite w
powłoce (`$(( ... ))`) odcina część ułamkową, więc „ile pełnych dni” liczy się poprawnie.

## 21c. Wzorce nazw plików i logów

| Zastosowanie | Format | Przykład |
|---|---|---|
| kopia z dokładnym czasem | `+%Y%m%d-%H%M%S` | `20261015-202640` |
| katalog dzienny | `+%F` | `2026-10-15` |
| log techniczny | `-u -Iseconds` | `2026-10-15T20:26:40+00:00` |
| nazwa miesięczna | `+%Y-%m` | `2026-10` |
| znacznik do sortowania | `+%s` | `1780000000` |

Format `+%Y%m%d-%H%M%S` sortuje się alfabetycznie zgodnie z chronologią, więc `ls` i `sort` porządkują pliki
we właściwej kolejności.

## 21d. Kiedy wynik `date` wymaga weryfikacji

1. Terminy w okolicy zmiany czasu (ostatnia niedziela marca i października).
2. Daty względne z jednostką miesiąca lub roku (różna długość miesięcy).
3. Wejście z nazwą strefy w opisie daty (może dać `invalid date`).
4. Wyniki z nazwami dni i miesięcy (zależą od `LANG`).
5. Skróty stref (`CET`, `CEST`), które mogą różnić się między implementacjami.

W tych przypadkach porównaj wynik z drugim sposobem, na przykład `python3` z modułem `zoneinfo`.

## 21e. Rola `date` w pracy serwera

- Zegar serwera ustawia operator; skrypty nie zmieniają czasu systemowego.
- Zadania zaplanowane i dzienniki systemowe używają UTC.
- Dla klienta w Polsce konwertuj czas przy wyświetlaniu, nie w zapisanych danych.
- Pliki i logi zadań zapisuj z czasem w UTC albo z jawnym przesunięciem strefy.

## 21f. Pytania do zleceniodawcy

1. W jakiej strefie ma być wynik: UTC czy czas polski?
2. Do czego służy wynik: nazwa pliku, log, termin dla klienta?
3. Czy data bazowa jest znana, czy ma to być dzień uruchomienia?
4. Czy termin przypada w okolicy zmiany czasu?
5. Ile dat trzeba przeliczyć: jedną, kilka czy plik?

Odpowiedzi przesądzają o strefie, formacie (liczbowy lub ISO) i o tym, czy użyć `date`, czy `python3`.

## 21g. Typowe skutki pomyłek

| Pomyłka | Skutek |
|---|---|
| strefa serwera (UTC) uznana za czas polski | termin przesunięty o 1 lub 2 godziny |
| nazwa miesiąca w nazwie pliku | różne nazwy w różnych sesjach |
| `date` bez `-u` w obliczeniach na znacznikach | różnica o dzień przy granicy doby |
| brak daty bazowej w dacie względnej | termin zależny od dnia uruchomienia |
| pętla `date` na tysiącach dat | bardzo wolne przetwarzanie |
| zapis terminu w czasie lokalnym w nocy zmiany czasu | dwuznaczność godziny |

## 22. Licencja programu

uutils coreutils (w tym `date`): MIT, bez ograniczeń użycia komercyjnego.

## 23. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/formaty-i-daty-wzgledne.md` | gdy budujesz format daty, przeliczasz datę względną albo znacznik uniksowy |
| `references/strefy-czasowe-i-zmiana-czasu.md` | gdy godzina jest przesunięta, termin ma być w czasie polskim albo zbliża się zmiana czasu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `date` · danaco-id-0263 · plik `SKILL.md`
