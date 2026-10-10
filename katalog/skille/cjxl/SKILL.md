---
name: cjxl
description: "Koduje obrazy do JPEG XL koderem cjxl z libjxl 0.12.0: bezstratne przepakowanie istniejącego JPEG-a o około 15–20% mniejsze i odwracalne bit w bit, kodowanie stratne sterowane odległością percepcyjną (-d 1 wizualnie bezstratnie), matematycznie bezstratny PNG, kanał alfa, animacje z GIF i APNG, wejście 16-bitowe i HDR. Używaj zawsze, gdy pada „zmniejsz archiwum zdjęć bez straty”, „przepakuj JPEG-i”, „zapisz w formacie JXL”, „najmniejszy plik przy tej samej jakości”, „archiwum wzorców bezstratnie”, także gdy użytkownik nie wymienia JPEG XL. Dekodowanie robi djxl, podgląd parametrów jxlinfo, zgodny JPEG na strony cjpegli, publikację WWW avifenc i cwebp."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0953
  program: cjxl
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "0.12.0"
---

# cjxl

Koder JPEG XL. Ma trzy tryby, które trzeba rozróżniać, bo dają zupełnie inne pliki:

| Wejście i opcje | Wynik |
|---|---|
| JPEG, domyślnie (`--lossless_jpeg=1`) | przepakowanie bez dekodowania pikseli; `djxl` odtwarza **identyczny** plik JPEG |
| JPEG z `--lossless_jpeg=0 -d D` | nowe kodowanie stratne z pikseli JPEG-a |
| PNG, PPM, PFM, GIF, APNG z `-d 0` (albo `-q 100`) | matematycznie bezstratnie |
| PNG i inne z `-d D` (domyślnie `-d 1`) | stratnie, `D` = odległość percepcyjna w jednostkach JND |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `cjxl` → `/danaco-nexus/danaco-programs/grafika/libjxl/program/cjxl` |
| wersja | `cjxl --version` → `cjxl v0.12.0 4128790 [_AVX2_,SSE4,SSE2]` |
| wejście | JXL, PPM, PNM, PFM, PAM, PGX, PNG, APNG, GIF, JPEG |
| wątki | domyślnie wszystkie 32 — na współdzielonym serwerze dawaj `--num_threads=4` |

Kiedy co innego: dekodowanie i odtworzenie JPEG-a — `djxl`; parametry pliku bez dekodowania —
`jxlinfo`; zwykły JPEG na stronę — `cjpegli`; publikacja WWW (Chrome i Firefox nie wyświetlają JXL
domyślnie) — `avifenc`, `cwebp`; porównanie wielu ustawień na zestawie zdjęć — `benchmark_xl`;
miniatury i konwersje ze skalowaniem — `vips` (zapisuje też `.jxl`).

## Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `-d D`, `--distance=D` | 0 bezstratnie, 1 wizualnie bezstratnie, zalecane 0,5–3,0, maksimum 25 |
| `-q Q`, `--quality=Q` | 0–100, 90 ≈ `-d 1`, 100 bezstratnie; wyklucza się z `-d` (`Must not set both --distance and --quality.`) |
| `-e E`, `--effort=E` | 1–10, domyślnie 7; `-e 3` szybciej i około 5% większy plik, `-e 9` około 7% mniejszy i wielokrotnie wolniej |
| `-j 0\|1`, `--lossless_jpeg` | przepakowanie JPEG (1, domyślnie) albo kodowanie pikseli (0) |
| `-p`, `--progressive` | plik progresywny (około 5% większy) |
| `-a D`, `--alpha_distance` | osobna jakość kanału alfa |
| `--photon_noise_iso=ISO` | syntetyczne ziarno filmowe zamiast kodowania szumu |
| `--num_threads=N`, `--quiet` | wątki; tylko błędy na wyjściu |

Pełna lista: `cjxl -h -v -v -v`.

## Przepisy

### Przepakowanie JPEG-a bez straty i kontrola odwracalności

```bash przepis
# opcja-spoza-pomocy: --num_threads — pełna pomoc `cjxl -h -v -v`
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg zdjecie.jpg
cjxl zdjecie.jpg zdjecie.jxl --num_threads=4 2>&1 | grep -o 'lossless transcode'
echo "JPEG $(stat -c%s zdjecie.jpg) B -> JXL $(stat -c%s zdjecie.jxl) B"
djxl zdjecie.jxl odtworzony.jpg --num_threads=4 --quiet
cmp zdjecie.jpg odtworzony.jpg && echo "identyczny bit w bit"
# oczekiwane: lossless transcode
# oczekiwane: identyczny bit w bit
```

Na tym zdjęciu 63 484 B → 53 596 B (−16%). To najbezpieczniejsza optymalizacja archiwum: oryginał
da się odzyskać w każdej chwili. `jxlinfo` potwierdza ją wierszem
`JPEG bitstream reconstruction data available`.

### Kodowanie stratne z kontrolą jakości

```bash przepis
# opcja-spoza-pomocy: --num_threads — pełna pomoc `cjxl -h -v -v`
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg zdjecie.jpg
magick zdjecie.jpg -resize 75% wzorzec.png
for d in 1 2 3; do
  cjxl wzorzec.png d$d.jxl -d $d --num_threads=4 --quiet
  djxl d$d.jxl d$d.png --num_threads=4 --quiet
  echo "d=$d $(stat -c%s d$d.jxl) B ssimulacra2=$(ssimulacra2 wzorzec.png d$d.png)"
done | tee wynik.txt
LC_ALL=C awk '{split($4,a,"="); if (NR>1 && a[2]>=p) zle=1; p=a[2]} END{if(!zle) print "jakosc maleje z odlegloscia"}' wynik.txt
# oczekiwane: d=1
# oczekiwane: jakosc maleje z odlegloscia
```

Na zdjęciu 480×360: `-d 1` 32 867 B i ssimulacra2 89,7, a `magick -quality 85` 38 204 B i 85,7 —
mniejszy plik i lepsza jakość jednocześnie. Wzorcem jest obraz przeskalowany, nie zdekodowany JPEG
(ta sama siatka bloków zawyża wynik koderów JPEG).

### Bezstratny PNG, alfa i animacja

```bash przepis
# opcja-spoza-pomocy: --num_threads — pełna pomoc `cjxl -h -v -v`
magick -size 320x240 gradient:navy-orange -fill white -pointsize 40 -annotate +20+130 'Danaco' grafika.png
cjxl grafika.png grafika.jxl -d 0 --num_threads=4 --quiet
djxl grafika.jxl powrot.png --quiet
magick compare -metric AE grafika.png powrot.png null: 2>&1; echo
magick -size 200x200 radial-gradient:'#e0662a'-none alfa.png
cjxl alfa.png alfa.jxl --quiet && jxlinfo alfa.jxl | head -1
magick -size 100x100 xc:red xc:blue -loop 0 -delay 50 anim.gif
cjxl anim.gif anim.jxl --quiet && jxlinfo anim.jxl | head -1
# oczekiwane: 0
# oczekiwane: 8-bit RGB+Alpha
# oczekiwane: JPEG XL animation
```

`compare -metric AE` = 0 potwierdza bezstratność. GIF jest domyślnie kodowany bezstratnie
(`-d 0`), alfa zachowana bez dodatkowych opcji.

### Pułapka: `-d` i `-q` razem

```bash przepis
magick -size 64x64 xc:gray szary.png
cjxl szary.png x.jxl -q 90 -d 1 2>&1 || echo "kod=$?"
# oczekiwane: Must not set both --distance and --quality.
# oczekiwane: kod=
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| JPEG „skompresował się” tylko o 15–20% | przepakowanie bezstratne jest domyślne dla JPEG | to zamierzone; stratnie: `--lossless_jpeg=0 -d 1` |
| po `--lossless_jpeg=0` plik gorszy od oryginału | drugie kodowanie stratne kumuluje błędy | do archiwum zostaw przepakowanie bezstratne |
| obraz nie wyświetla się na stronie | brak obsługi JXL w Chrome i Firefoksie | publikuj AVIF albo WebP, JXL trzymaj jako archiwum |
| serwer zwalnia przy wsadzie | 32 wątki na plik | `--num_threads=4` i `nice -n 10`, kilka plików równolegle |
| `vips`/`magick` zamiast `cjxl` | `magick` na serwerze nie ma JPEG XL | do JXL używaj `cjxl` albo `vips copy we 'wy.jxl[Q=80]'` |

## Powiązane programy

`djxl`, `jxlinfo`, `benchmark_xl`, `cjpegli`, `ssimulacra2`, `butteraugli`, `vips`, `avifenc`, `cwebp`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cjxl` · danaco-id-0953 · plik `SKILL.md`
