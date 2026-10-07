---
skill: touch
danaco-id: danaco-id-0353
program: touch
plik: references/daty-i-strefy.md
temat: "Ustawianie daty przez touch: opcje -d, -t i -r, formaty, strefa czasowa UTC, weryfikacja przez stat"
---

# Daty i strefy w touch

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy ustawiasz czas modyfikacji pliku na wybraną datę, kopiujesz czas z innego pliku
albo wynik jest przesunięty o godziny przez strefę czasową.

## Spis treści

1. Trzy sposoby podania czasu
2. Opcja -d
3. Opcja -t
4. Opcja -r
5. Strefa czasowa
6. Weryfikacja przez stat
7. Skrypt ustaw-czas.sh
8. Typowe błędy

## 1. Trzy sposoby podania czasu

| Opcja | Czas pochodzi z | Przykład |
|---|---|---|
| (brak) | chwila bieżąca | `touch plik` |
| `-d` | opisu daty w tekście | `touch -d '2026-09-01 12:00' plik` |
| `-t` | zapisu `[[CC]RR]MMDDggmm[.ss]` | `touch -t 202609011200 plik` |
| `-r` | czasów innego pliku | `touch -r wzorzec plik` |

## 2. Opcja -d

`-d` przyjmuje datę w postaci tekstu. Przykład z rejestru programów: `touch -d '2026-09-01 12:00' raport.pdf`.
Po poleceniu `stat -c %y raport.pdf` pokazuje `2026-09-01 12:00:00.000000000 +0000` (zmierzone na serwerze).
Zawsze podawaj pełną datę z godziną i, gdy liczy się godzina, strefę.

## 3. Opcja -t

`-t` przyjmuje cyfry: rok, miesiąc, dzień, godzinę i minutę, opcjonalnie sekundy po kropce. Przykład:
`touch -t 202609011200 plik` ustawia 2026-09-01 12:00. Zapis jest sztywny; `-d` jest wygodniejszy.

## 4. Opcja -r

`touch -r wzorzec plik` kopiuje czasy (dostępu i modyfikacji) z pliku `wzorzec` do `plik`. Przydatne, gdy
plik wynikowy ma mieć ten sam czas co plik źródłowy, np. po przetworzeniu. Po `touch -r` `stat -c %Y` obu
plików jest równe.

## 5. Strefa czasowa

`-d` przyjmuje datę w strefie systemu. Na danaco-nexus jest to UTC (odczyt `+0000`). Gdy liczy się godzina,
podawaj strefę jawnie w poleceniu i w raporcie. Wymuszenie strefy dla jednego polecenia: `TZ=UTC touch -d ...`
lub `TZ=Europe/Warsaw touch -d ...`. Liczba sekund od epoki (`stat -c %Y`) nie zależy od strefy: 2026-09-01
12:00 UTC to 1788264000.

## 6. Weryfikacja przez stat

Po ustawieniu daty sprawdź wynik:

```
stat -c %y plik
stat -c %Y plik
```

Pierwsze polecenie pokazuje czas czytelny z nanosekundami i strefą, drugie sekundy od epoki.

## 7. Skrypt ustaw-czas.sh

```
bash $SKILL_DIR/scripts/ustaw-czas.sh plik "2026-09-01 12:00" UTC
```

Skrypt sprawdza, że plik istnieje (używa `touch -c`, więc nie tworzy nowych plików), ustawia czas
modyfikacji i wypisuje wiersze `mtime: ...` oraz `epoka: ...`. Brak pliku kończy się kodem 1. Trzeci argument
(strefa) jest opcjonalny.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| godzina przesunięta o 1–2 h | strefa systemu inna od oczekiwanej | `TZ=...` w poleceniu |
| plik powstał mimo literówki w nazwie | `touch` bez `-c` tworzy plik | `touch -c` |
| `-t` odrzuca datę | zły zapis cyfr | liczba cyfr jak w sekcji 3 albo `-d` |
| czasy plików różne po `-r` | wzorzec zmieniony po poleceniu | powtórz `touch -r` |
| błąd na nazwie od `-` | brak `--` | `touch -- -plik` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `touch` · danaco-id-0353 · plik `references/daty-i-strefy.md`
