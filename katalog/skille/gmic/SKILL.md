---
name: gmic
description: "G'MIC 4.0.5 — programowalny silnik filtrów obrazu w wierszu poleceń: odszumianie nielokalne (denoise), wyostrzanie, rozmycia, winieta, halftone, efekty malarskie i komiksowe (fx_painting, cartoon), tekst i znak wodny, CLUT-y kolorystyczne, własne potoki w plikach .gmic na liście obrazów w pamięci; zapis PNG, JPEG z jakością, WebP. Używaj zawsze, gdy pada „odszum zdjęcie bez rozmycia detali”, „efekt obrazu olejnego albo halftone”, „ten sam potok filtrów na całym katalogu”, „filtr, którego nie ma w magick ani vips”, także gdy użytkownik nie wymienia G'MIC. Skill podaje pułapki: wartości poza 0–255 zapisywane jako PNG 16-bit, ignorowana orientacja EXIF, utrata profilu ICC, powolna pełna pomoc. Proste skalowanie i konwersje robi vips albo magick, RAW darktable-cli lub rawtherapee-cli, powiększanie AI realesrgan, usuwanie obiektów iopaint."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0968
  program: gmic
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "4.0.5"
---

# gmic — programowalny silnik filtrów obrazu

G'MIC wczytuje obrazy na **listę w pamięci** (`[0]`, `[1]`…, wartości `float32`, zwykle 0–255),
kolejne polecenia zmieniają wybrane obrazy, `o` (`output`) zapisuje. Ma kilkaset filtrów — od
rozmyć i odszumiania nielokalnego po efekty malarskie — i własny język wyrażeń, w którym da się
napisać filtr niedostępny gdzie indziej.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `gmic` → nakładka `/danaco-nexus/danaco-programs/obraz/gmic/gmic.sh` → `program/bin/gmic` |
| wersja | G'MIC 4.0.5 (paczka gmic.eu dla Ubuntu 26.04); `gmic version` |
| stary pakiet | `/usr/bin/gmic` 2.9.4 z 2020 r. — nie używaj, składnia części filtrów inna |
| okno | nakładka usuwa `DISPLAY`: potok bez `o` kończy się kodem 0 zamiast czekać na okno |
| pomoc | offline: `gmic h denoise`; pełne `gmic h` trwa minutami — pytaj o konkretne polecenie |
| zasoby | CLUT-y i próbki (`clut summer`, `sp lena`) pobierane przy pierwszym użyciu do `$XDG_CACHE_HOME/gmic` |
| wątki | OpenMP na wszystkich rdzeniach — zawsze `OMP_NUM_THREADS=4` |

Czasy (640×853, 4 wątki): potok `denoise 10,3 sharpen 15 vignette` 0,5 s; `fx_painting 3,60,0,0,3`
na małym obrazie 1,9 s.

Kiedy co innego: skalowanie, kadrowanie, konwersja, miniatury — `vips`, `magick` (zachowują ICC
i orientację); RAW — `darktable-cli`, `rawtherapee-cli`; powiększanie z dorysowaniem detalu —
`realesrgan`; usuwanie obiektów — `iopaint`; wycinanie tła — `rembg`; ocena jakości —
`ssimulacra2`, `butteraugli`.

## Składnia w pigułce

- `gmic a.jpg b.jpg blur[1] 3 o[1] b2.png` — `[i]` ogranicza polecenie do obrazu `i`.
- `+blur 3` dodaje wynik jako nowy obraz, oryginał zostaje na `[0]`; zapis kilku obrazów jednym
  `o x.png` daje `x_000000.png`, `x_000001.png`.
- `o wynik.jpg,90` — JPEG z jakością; `o wynik.webp,80` — WebP; bez liczby JPEG ma jakość 100.
- `-v -1` wycisza dziennik; do diagnozy pomiń i dodaj `print` (wymiary, min, max).

| Polecenie | Parametry | Uwagi |
|---|---|---|
| `blur σ` | odchylenie w px | `blur 1` lekko, `blur 5` mocno |
| `sharpen A` | siła | po zmniejszeniu 10–20; od 50 aureole |
| `denoise σs,σr` | przestrzenne, tonalne | 10,3 przy szumie σ≈15 |
| `resize W,H,1,3,interp` | 1 najbliższy, 3 liniowa, 5 sześcienna, 6 Lanczos; `200%` | 5 i 6 wychodzą poza 0–255 |
| `vignette siła,r_min,r_max` | w % | 15–25 subtelnie |
| `text "napis",x,y,wys,krycie,R,G,B` | px, krycie 0–1 | krój wbudowany |
| `clut nazwa` | wbudowane LUT-y (`summer`, …) | pobierane przy pierwszym użyciu |
| `cut 0,255` | przycięcie zakresu | zawsze przed zapisem 8-bit |

## Przepisy

### Przepis 1. Potok i zapis JPEG z jakością

```bash przepis
export OMP_NUM_THREADS=4
gmic -v -1 sp lena resize 256,256 o zrodlo.png
gmic -v -1 zrodlo.png denoise 10,3 sharpen 15 vignette 15,70,95 cut 0,255 o wynik.jpg,90
vipsheader wynik.jpg
# oczekiwane: wynik.jpg: 256x256 uchar, 3 bands
```

### Przepis 2. Wartości poza zakresem: `cut` przed zapisem

```bash przepis
export OMP_NUM_THREADS=4
gmic -v -1 sp lena resize 128,128 o z.png
gmic -v -1 z.png resize 200%,200%,1,3,6 o bez-cut.png
gmic -v -1 z.png resize 200%,200%,1,3,6 cut 0,255 o z-cut.png
vipsheader bez-cut.png z-cut.png
# oczekiwane: bez-cut.png: 256x256 ushort
# oczekiwane: z-cut.png: 256x256 uchar
```

Interpolacja sześcienna i Lanczos, mocne wyostrzanie i własne formuły dają wartości poza 0–255;
PNG takiego obrazu zapisuje się jako 16-bit z innym zakresem i wygląda źle w każdej przeglądarce.

### Przepis 3. Odszumianie dobrane pomiarem

```bash przepis
export OMP_NUM_THREADS=4
gmic -v -1 sp lena resize 256,256 o czysty.png
gmic -v -1 czysty.png noise 15 cut 0,255 o szum.png
for a in "blur 1" "denoise 10,3" "denoise 30,20"; do
  gmic -v -1 szum.png $a cut 0,255 o d.png
  echo "$(ssimulacra2 czysty.png d.png) $a"
done | sort -rn | head -1 | cut -d' ' -f2-
# oczekiwane: denoise 10,3
```

Wybieraj ustawienie z najwyższym `ssimulacra2`, nie PSNR — PSNR rośnie także przy przesadnym
wygładzaniu, które niszczy faktury (`denoise 30,20` i `blur 1` wypadły gorzej niż sam szum).
Na zdjęciu bez wzorca zrób 2–3 warianty i obejrzyj wycinek 100% z fakturą i gładką powierzchnią.

### Przepis 4. Własny potok marki w pliku `.gmic`

```bash przepis
export OMP_NUM_THREADS=4
cat > styl.gmic <<'EOF'
styl_firmowy :
  denoise 10,3 sharpen 15 vignette 15,70,95 cut 0,255
EOF
gmic -v -1 sp lena resize 200,200 m styl.gmic styl_firmowy o styl.webp,85
vipsheader styl.webp
# oczekiwane: styl.webp: 200x200 uchar, 3 bands
```

`m plik.gmic` (`command`) wczytuje definicje; jedna nazwa wywołuje cały, powtarzalny potok.

### Przepis 5. Pomoc konkretnego polecenia offline

```bash przepis
gmic h denoise > pomoc.txt 2>&1
grep -o 'std_deviation_s' pomoc.txt | head -1
# oczekiwane: std_deviation_s
```

Filtry `fx_*` (np. `fx_painting`) działają, ale nie mają pomocy w wierszu poleceń — parametry dobieraj
próbami na małej kopii.

### Wsad katalogu i efekty

```bash
mkdir -p wynik
for f in wejscie/*.jpg; do
  vips autorot "$f" obr.jpg
  OMP_NUM_THREADS=4 nice -n 10 timeout 300 gmic -v -1 obr.jpg denoise 10,3 cut 0,255 \
    o "wynik/$(basename "$f"),90" || echo "BŁĄD: $f"
done
gmic -v -1 m.png fx_painting 3,60,0,0,3 cut 0,255 o olej.png
gmic -v -1 m.png halftone 8 o raster.png
gmic -v -1 m.png cartoon o komiks.png
```

Rozmiar pędzla i rastra jest w pikselach: parametry ustal na pomniejszonej kopii, efekt renderuj
w docelowej rozdzielczości.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| PNG 16-bit, dziwne kolory | wartości poza 0–255 | `cut 0,255` przed `o` |
| pionowe zdjęcie z telefonu leży | G'MIC ignoruje orientację EXIF (sprawdzone na `Orientation=6`) | najpierw `vips autorot` |
| inne kolory po zapisie | profil ICC i EXIF nie są przenoszone | `vips icc_transform … srgb` przed, `exiftool -tagsFromFile` po |
| ogromny JPEG | domyślna jakość 100 | `o x.jpg,85` |
| `gmic h` trwa minutami | budowa pełnej pomocy | `gmic h <polecenie>` |
| proces czeka bez końca | `/usr/bin/gmic` z `DISPLAY` bez `o` | używaj `gmic` z katalogu programów |
| obciążony serwer | OpenMP na wszystkich rdzeniach | `OMP_NUM_THREADS=4`, `nice -n 10` |
| `clut` zawodzi bez sieci | zasób pobierany przy pierwszym użyciu | uruchom raz z siecią (pamięć konta) |

Kontrola końcowa: kod 0, plik istnieje, `uchar` w `vipsheader`, wycinek 100% obejrzany; przy
odszumianiu i wyostrzaniu `ssimulacra2` względem wzorca.

## Pliki paczki

Paczka składa się wyłącznie z tego pliku `SKILL.md`; wszystkie przepisy są powyżej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gmic` · danaco-id-0968 · plik `SKILL.md`
