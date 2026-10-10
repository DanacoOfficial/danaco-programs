---
skill: zopflipng
danaco-id: danaco-id-0998
program: zopflipng
plik: references/opcje-i-przeplyw.md
temat: "Opcje zopflipng i zopfli, łańcuch pngquant, oxipng i zopflipng oraz wybór formatu przed kompresją"
---
# Opcje i przepływ

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy dobierasz opcje zopflipng, układasz łańcuch optymalizacji PNG albo oceniasz, czy PNG jest w ogóle
właściwym formatem pliku.

## Opcje zopflipng

| Opcja | Działanie |
|---|---|
| `-m` | więcej iteracji (dobierane do rozmiaru); typowo 2,5 razy dłużej niż bez `-m` |
| `--iterations=N` | ręczna liczba iteracji; wysokie wartości dają ułamek procenta |
| `--filters=01234mepb` | próbuje wskazane strategie filtrów PNG z powolną kompresją; bez opcji program sam zgaduje najlepszą |
| `--lossy_transparent` | usuwa kolor pod pikselami o alfa 0 (niewidoczne, ale kasuje ukryte dane) |
| `--lossy_8bit` | zamienia 16 bitów na kanał na 8 |
| `--keepchunks=tEXt,iCCP` | zachowuje wskazane chunki metadanych |
| `--prefix=[PRZEDROSTEK]` | wiele plików w jednym wywołaniu; wynik `PRZEDROSTEKnazwa.png` |
| `-y` | nie pytaj o nadpisanie |
| `-d` | próba bez zapisu (statystyka na konsoli); wymaga nazwy wejścia i wyjścia: `zopflipng -d wejscie.png nic.png` |
| `-q` | szybka, słabsza kompresja (do sprawdzenia filtrów) |
| `--always_zopflify` | zapisuje wynik także gdy jest większy (tylko do pomiarów) |

Zopflipng nie zmienia liczby kolorów ani rozmiaru. `-d` pokazuje wielkość wejścia i wyniku bez zapisu (`Input size`, `Result size`), więc
służy do szacowania opłacalności na dużym pliku.

## Opcje zopfli

`zopfli plik` zapisuje `plik.gz`; `-c` wypisuje na stdout; `--zlib` i `--deflate` zmieniają kontener; `--i50` zwiększa liczbę iteracji
(domyślnie 15). Próba: plik JSON 110 000 B dał 407 B (zopfli) wobec 423 B (`gzip -9`), a surowy deflate 389 B.

## Kolejność w łańcuchu PNG

1. Format: czy to nie zdjęcie? Dla zdjęć wybierz WebP, AVIF lub JPEG (`rimage`), a PNG zostaw dla grafiki płaskiej.
2. Stratna paleta (jeśli akceptowalna): `pngquant --quality 70-90 plik.png` — pomniejsza najbardziej.
3. `oxipng -o max -z -s plik.png` — bezstratne domknięcie, wielowątkowe.
4. (opcjonalnie) `scripts/porownaj-png.sh` — sprawdza, czy zopflipng nie wyjdzie mniejszy.

## Kiedy zopflipng ma sens

- potrzebujesz `--lossy_transparent`, `--lossy_8bit` lub `--keepchunks` w jednym kroku;
- tryb wsadowy `--prefix` w istniejących skryptach;
- porównanie wyniku z drugim niezależnym kompresorem przed publikacją kluczowego pliku (favicon, logo w nagłówku).

## Entropia pliku

Obrazy z dziesiątkami tysięcy kolorów (zdjęcia, szum, rendery) kompresują się bezstratnie o ułamki procenta: szum 326 814 B
dał 324 507 B (0,7%). Sprawdź `magick identify -format %k plik.png`; powyżej kilku tysięcy kolorów zmień format.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zopflipng` · danaco-id-0998 · plik `references/opcje-i-przeplyw.md`
