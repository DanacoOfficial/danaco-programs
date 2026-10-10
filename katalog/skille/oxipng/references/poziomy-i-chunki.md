---
skill: oxipng
danaco-id: danaco-id-0982
program: oxipng
plik: references/poziomy-i-chunki.md
temat: "oxipng — tabela poziomów kompresji i przewodnik po chunkach PNG"
---
# oxipng — tabela poziomów kompresji i przewodnik po chunkach PNG

Kiedy czytać ten plik: gdy dobierasz poziom `-o` do konkretnej grafiki albo sprawdzasz, które chunki PNG
(profil barw, animacja, EXIF) usuwa `-s`, a które `--strip all`.

## Pełna tabela poziomów `-o` (zmierzona na tym serwerze)

Plik testowy: `plaski.png` (800×600, gradient + tekst, 27 731 B oryginał), z `-s` (strip safe) na
każdym poziomie, dla porównywalności:

| Poziom | Rozmiar wyniku | Zysk vs oryginał | Czas | Uwaga |
|---|---|---|---|---|
| `0` | 21 693 B | 21,8% | 0,028 s | `--zc 5 -f 0,5 --fast` — tylko szybki podgląd |
| `1` | 21 222 B | 23,5% | 0,052 s | `--zc 10 -f 0,7 --fast` |
| `2` (domyślny) | 21 159 B | 23,7% | 0,066 s | `--zc 11 -f 0,1,6,7 --fast` |
| `3` | 17 554 B | 36,7% | 0,151 s | pierwszy poziom z `--brute-level 1` — wyraźny skok jakości |
| `4` | 17 271 B | 37,7% | 0,230 s | **zalecany punkt startowy dla produkcji** |
| `5` | 17 565 B | 36,7% | 0,301 s | na tej próbce gorzej niż `4` — poziomy wyższe nie zawsze wygrywają |
| `6`/`max` | 17 204 B | 38,0% | 0,274 s | najlepszy wynik na tej próbce, ale różnica względem `4` to 67 B |

**Wniosek**: skok jakości między `2` a `3`/`4` jest wyraźny (36–38% zamiast 22–24%) i tani czasowo (od
0,07 s do 0,23 s na obrazie 800×600). Skok między `4` a `6` bywa marginalny albo wręcz odwrotny — warto
testować `4` i `max` na docelowej grafice i wybrać mniejszy, zamiast zakładać, że wyższy poziom zawsze
wygrywa (kompresja to przeszukiwanie heurystyczne, nie monotoniczna funkcja).

Na małych plikach (ikony, favicony) dodaj `-z`/`--zopfli` do najlepszego poziomu — koszt czasowy (sekundy)
jest akceptowalny dla plików serwowanych z każdej strony, a Zopfli bije zwykły DEFLATE nawet na `max`
(na ikonie 64×64 kilka procent zysku ponad `-o max`).

## Chunki PNG — co `oxipng` może usunąć, a czego nie rusza

PNG to sekwencja „chunków” (fragmentów) — każdy ma 4-literowy typ. `oxipng` optymalizuje **dane pikseli**
(`IDAT`) niezależnie od strip; opcje `-s`/`--strip` decydują tylko o chunkach **metadanych**:

| Chunk | Wpływa na wygląd? | Domyślnie (bez `--strip`) | Ze `--strip safe` (`-s`) | Ze `--strip all` |
|---|---|---|---|---|
| `IHDR`, `IDAT`, `IEND` | tak (krytyczne) | zawsze zachowane | zawsze zachowane | zawsze zachowane |
| `PLTE`, `tRNS` | tak (paleta/przezroczystość) | zachowane | zachowane | zachowane |
| `cICP`, `iCCP`, `sRGB` | tak (profil/przestrzeń barw) | zachowane | zachowane | **usunięte** |
| `pHYs` | pośrednio (DPI/proporcje druku) | zachowane | zachowane | **usunięte** |
| `acTL`, `fcTL`, `fdAT` | tak (klatki APNG) | zachowane | zachowane | **usunięte → statyczny PNG** |
| `tEXt`, `zTXt`, `iTXt` | nie (komentarze, autor, oprogramowanie) | zachowane | **usunięte** | **usunięte** |
| `tIME` | nie (data modyfikacji) | zachowane | **usunięte** | **usunięte** |
| `eXIf` | nie (metadane EXIF — aparat, GPS) | zachowane | **usunięte** | **usunięte** |
| `bKGD`, `sBIT`, `hIST` | częściowo | zachowane, **chyba że unieważnione** | jw. | jw. |

Wiersz `bKGD`/`sBIT`/`hIST`: te chunki są automatycznie usuwane, gdy optymalizacja zmienia typ koloru
lub głębię bitową i stary chunk przestaje mieć sens względem nowych danych — to źródło komunikatu
„Removing bKGD chunk as it no longer matches the image data”, widocznego w niemal każdym przebiegu na
tym serwerze. To nieszkodliwe i oczekiwane.

**Rekomendacja Danaco**: `-s` (strip safe) jako domyślny wybór dla web/interfejsu — usuwa realny balast
(komentarze, EXIF, znacznik czasu — te bywają nawet kilkaset bajtów na plik, a nie mają żadnej wartości
po stronie klienta) i zachowuje wszystko, co wpływa na wygląd albo na drukarski profil barw. `--strip
all` tylko wtedy, gdy z góry wiadomo, że plik nie jest animowany i profil ICC nie jest potrzebny (np.
ikony interfejsu w sRGB bez animacji).

## Format porównawczy: `oxipng` vs `optipng` (kontekst)

W rejestrze programów jest tylko `oxipng`: `optipng` i `ect` wycofano 02.10.2026, `pngcrush` nie jest zainstalowany; systemowy `/usr/bin/optipng` jeszcze leży na dysku.
`oxipng` to nowsza implementacja tej samej idei (przeszukiwanie strategii filtrów + kompresor DEFLATE),
napisana w Rust, wielowątkowa z automatu i z opcjonalnym silnikiem Zopfli — nie ma powodu sięgać po
starsze narzędzia równoległe, których i tak nie ma na tym serwerze.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `oxipng` · danaco-id-0982 · plik `references/poziomy-i-chunki.md`
