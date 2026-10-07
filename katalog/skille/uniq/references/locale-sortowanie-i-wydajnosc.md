---
skill: uniq
danaco-id: danaco-id-0230
program: uniq
plik: references/locale-sortowanie-i-wydajnosc.md
temat: "Sortowanie przed uniq: locale pl_PL i LC_ALL=C, wersje uutils i GNU, sort -f, sort -h, szybkość sortowania dużych plików"
---

# Locale, sortowanie i wydajność przed `uniq`

**Kiedy czytać ten plik.** Sięgnij po niego, gdy `uniq` nie scala wierszy, które wyglądają tak samo, gdy sortowanie list z polskimi znakami daje nieoczekiwaną kolejność, gdy `sort -h` układa wartości z jednostkami błędnie albo gdy potrzebujesz oszacować czas deduplikacji dużego pliku. Pomiary wykonano 01.10.2026 na danaco-nexus.

## Która implementacja

- Polecenia `sort`, `uniq`, `cut`, `tr`, `head`, `join` i pokrewne to **uutils coreutils 0.10.0** (Rust). Sprawdzono: `sort --version` daje `sort (uutils coreutils) 0.10.0`, pakiet `coreutils-from-uutils`.
- Wersje GNU 9.7 są obok z przedrostkiem `gnu`: `gnusort`, `gnucut`, `gnutr`, `gnujoin`, `gnunumfmt`.
- Locale domyślne: `LANG=pl_PL.UTF-8`.
- Po wersję `gnu*` sięgaj, gdy zachowanie uutils różni się od dokumentacji GNU (przykład: `sort -f`) albo skrypt musi zachowywać się jak na innych dystrybucjach.

## Dlaczego `uniq` zależy od sortowania

`uniq` porównuje wyłącznie sąsiednie wiersze. Wszystko, co ma stać obok siebie, musi być obok siebie po `sort`. Dwa kroki potoku muszą przy tym stosować tę samą regułę porównywania, inaczej grupy się rozjadą. Dlatego:

1. Przy przetwarzaniu maszynowym (deduplikacja, porównanie list, zliczanie) ustaw `LC_ALL=C` dla wszystkich kroków potoku: `LC_ALL=C sort | LC_ALL=C uniq -c`.
2. Przy wyniku dla człowieka (lista nazwisk, miast) użyj `sort` w `pl_PL`, ale pamiętaj o wspólnym locale w całym potoku.
3. Opcja `uniq -i` (ignorowanie wielkości liter) wymaga, żeby `sort` zbliżył do siebie `B` i `b`; w locale bajtowym litery wielkie i małe są rozdzielone.

## Kolejność w różnych sposobach sortowania

Lista wejściowa: `Żory Zabrze Łódź Lublin ząbki Ania ala Ćmielów Czersk zebra`. Kolejności dla `sort` w `pl_PL`, `LC_ALL=C sort`, `sort -f` i `gnusort -f` zestawiono w `SKILL.md`, w rozdziale 4.

Decyzja:

- wynik dla człowieka: `sort` w `pl_PL` bez `-f`; gdy potrzebne `-f`, użyj `gnusort -f`;
- przetwarzanie maszynowe (`join`, `comm`, `uniq`, deduplikacja, porównanie dwóch list): `LC_ALL=C` we wszystkich krokach, bo to szybsze i powtarzalne.

## Sortowanie liczb z jednostkami

- `sort -h` w `pl_PL` oczekuje przecinka dziesiętnego.
- `printf '1.5M\n900K\n2G\n' | sort -h` daje `1.5M 900K 2G`, czyli błędną kolejność.
- To samo z `LC_ALL=C` daje `900K 1.5M 2G`.
- Wartości zapisane z przecinkiem (`1,5M`) sortują się dobrze w `pl_PL`.
- Zawsze ustawiaj locale zgodne z formatem danych.

## Szybkość

Pomiar na 2 mln wierszy (35,5 MB), `/usr/bin/time`:

| Wywołanie | Czas | Pamięć |
|---|---|---|
| `sort` w pl_PL | 2,09 s | 160 MB |
| `gnusort` w pl_PL | 1,31 s | 284 MB |
| `LC_ALL=C sort` | 0,35 s | 90 MB |
| `LC_ALL=C gnusort` | 0,43 s | |

Wnioski:

- Przy dużych plikach `LC_ALL=C sort` jest nawet sześciokrotnie szybszy od `sort` w `pl_PL`.
- Deduplikację bez sortowania (kolejność pierwszych wystąpień) daje `awk '!s[$0]++'`, ale trzyma w pamięci wszystkie unikalne wiersze.
- Do zliczeń po kolumnie w CSV użyj `qsv frequency` albo `duckdb` z `GROUP BY`.

## Drobne różnice, które psują porównanie

- Spacje na końcu wiersza sprawiają, że wiersze identyczne z wyglądu są różne.
- Znak powrotu karetki (`\r`) z plików Windows działa tak samo; usuń go przed `uniq`: `tr -d '\r'`.
- Puste wiersze są zwykłymi wierszami i też są scalane, gdy sąsiadują.
- Wielkość liter rozróżnia `uniq` bez `-i`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `uniq` · danaco-id-0230 · plik `references/locale-sortowanie-i-wydajnosc.md`
