---
skill: jpegoptim
danaco-id: danaco-id-0973
program: jpegoptim
plik: references/kody-i-bledy.md
temat: "Kody wyjścia, typowe błędy, CMYK i raport CSV"
---
# Kody wyjścia, typowe błędy, CMYK i raport CSV

Kiedy czytać ten plik: piszesz skrypt wsadowy i musisz rozróżnić „pominięto” od awarii, widzisz
nietypowy komunikat jpegoptim, optymalizujesz JPEG w CMYK do druku albo przygotowujesz klientowi
zestawienie oszczędności z raportu CSV.

## Kody wyjścia (sprawdzone 2026-10-10, jpegoptim 1.4.7)

| Sytuacja | Komunikat | Kod |
|---|---|---|
| optymalizacja albo pominięcie | `optimized` / `skipped` | 0 |
| plik nie jest JPEG-iem albo uszkodzony z `--nofix` | `[ERROR]` | 1 |
| plik docelowy w `-d` już istnieje, brak `-o` | `(target file already exists) [ERROR]` | 1 |
| `--stdin` bez argumentu-zaślepki | `file argument(s) missing` | 1 |
| brak katalogu `-d` | `invalid destination directory` | 3 |
| brak pliku wejściowego | `file not found: nie.jpg` | **0** |

Kod dotyczy całego wywołania: jeden błędny plik w partii daje 1, mimo że reszta przeszła.
Brak pliku nie zmienia kodu — porównuj liczbę plików wejściowych z liczbą wierszy CSV.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `skipped`, 0% zysku | plik już zoptymalizowany | to nie błąd; ewentualnie `-m` |
| metadane zostały po `--strip-all` | plik „skipped”, zapis nie nastąpił | `-f` |
| niepełny katalog `-d` | pominięte pliki nie są kopiowane | `-f` albo skopiuj brakujące |
| zdjęcie bokiem po publikacji | usunięty tag `Orientation` | `mozjpeg-jpegtran -rotate … -perfect` przed `--strip-all` |
| blade kolory | usunięty profil Adobe RGB | `--keep-icc` albo konwersja do sRGB |
| `-m90` nic nie robi | jakość pliku już ≤ 90 | niższe `-m` albo `-S` |
| wynik większy niż `-S` | skokowy dobór jakości | cel z zapasem |
| `[WARNING]`, plik po „optymalizacji” większy | plik ucięty, jpegoptim dopełnił dane | `-n --nofix` do wykrycia, nowa kopia od klienta |
| pliki urosły po systemowym `jpegtran -optimize` | zapis sekwencyjny zamiast progresywnego | `jpegoptim --all-progressive` albo `mozjpeg-jpegtran` |

## JPEG w CMYK

jpegoptim obsługuje JPEG 4-kanałowe (`32bit` w raporcie). Po `-f -m80` plik CMYK zmniejszył się
o 7%, a po `--strip-all` znacznik Adobe z `ColorTransform YCCK` został w pliku i render do sRGB był
identyczny (RMSE 0). Pliki CMYK są dla drukarni; na stronę przelicz je do sRGB
(`magick plik.jpg -colorspace sRGB …` albo z profilem ICC).

## Raport oszczędności z CSV

Wiersz `-b`: `plik,WxH,24bit,P,przed,po,procent,status` (bez nagłówka). Zestawienie w DuckDB:

```bash
jpegoptim -b -f -m80 --strip-all --keep-icc -d web zdjecia/*.jpg > raport.csv
duckdb -c "select status, count(*) pliki, round(sum(przed)/1e6,1) mb_przed, round(sum(po)/1e6,1) mb_po
  from read_csv('raport.csv', header=false, columns={'plik':'VARCHAR','wymiary':'VARCHAR','bity':'VARCHAR',
  'tryb':'VARCHAR','przed':'BIGINT','po':'BIGINT','proc':'DOUBLE','status':'VARCHAR'}) group by status"
```

Wiersze ze statusem `error` mają puste liczby — odfiltruj je przed sumowaniem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jpegoptim` · danaco-id-0973 · plik `references/kody-i-bledy.md`
