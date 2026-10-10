---
name: hugin-executor
description: "Skleja panoramy z serii nakładających się zdjęć bez okna narzędziami Hugin 2025.0: pto_gen tworzy projekt, cpfind szuka punktów kontrolnych, cpclean odrzuca błędne, autooptimiser wyrównuje geometrię i ekspozycję, pano_modify ustawia rzutowanie i kadr, checkpto sprawdza błąd i połączenia, a hugin_executor --stitching rzutuje kadry programem nona i miesza szwy enblend do TIFF z przezroczystością. Używaj zawsze, gdy pada „sklej panoramę z kilku zdjęć”, „panorama wnętrza albo widoku”, „połącz skany dużego formatu”, „wyprostuj horyzont serii”, także gdy użytkownik nie wymienia Hugina. Wyrównanie i fuzję serii z jednego statywu (HDR, stos ostrości) robi align_image_stack z enfuse, samo mieszanie gotowych warstw enblend."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0970
  program: hugin_executor
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "Hugin 2025.0.1"
---

# hugin_executor — panoramy bez okna

`hugin_executor` tylko wykonuje gotowy projekt `.pto`: sam nie szuka punktów ani nie optymalizuje.
Jakość panoramy rozstrzyga się wcześniej — w punktach kontrolnych, kącie widzenia i rzutowaniu —
a kod wyjścia 0 nie znaczy, że szwy są dobre.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `hugin_executor` → `/usr/bin/hugin_executor` (pakiet systemowy Hugin 2025.0.1) |
| narzędzia łańcucha | `pto_gen`, `cpfind`, `cpclean`, `autooptimiser`, `pano_modify`, `checkpto`, `nona` w `/usr/bin` |
| mieszanie | `enblend` (OpenMP) — ogranicz `OMP_NUM_THREADS=4` |
| wątki | `cpfind --ncores=4`, `hugin_executor -t 4`; bez limitów łańcuch zajmuje wszystkie rdzenie |
| wynik | `PREFIKS.tif`, TIFF z kanałem alfa, kompresja LZW |
| czas | 3 kadry 700×600: cały łańcuch ok. 4 s |

| Zadanie | Program |
|---|---|
| panorama z obracanego aparatu, skany do sklejenia | `hugin_executor` z łańcuchem |
| seria ze statywu: HDR, stos ostrości | `align_image_stack`, `enfuse` |
| mieszanie gotowych, wyrównanych warstw | `enblend` |
| skalowanie, JPEG do publikacji | `magick`, `vips` |
| metadane i prawa autorskie wyniku | `exiv2`, `exiftool` |

## Łańcuch

```bash
export OMP_NUM_THREADS=4
pto_gen -f 40 -o p.pto k0.jpg k1.jpg k2.jpg            # -f: kąt poziomy kadru, gdy brak EXIF
cpfind --ncores=4 --linearmatch -o p.pto p.pto         # siatka kadrów: --multirow; niebo: --celeste
cpclean -o p.pto p.pto
checkpto p.pto                                         # „All images are connected.”
autooptimiser -a -m -l -s -o p.pto p.pto               # geometria, fotometria, poziom, rozmiar
pano_modify --projection=1 --canvas=AUTO --crop=AUTO -o p.pto p.pto
hugin_executor -t 4 --stitching --prefix=wynik p.pto   # nona + enblend → wynik.tif
```

Ten sam łańcuch z kontrolą połączeń wykonuje `scripts/panorama.sh PREFIKS KĄT PROJEKCJA KADRY…`.
Rzutowanie: 0 prostoliniowe (do ok. 100°), 1 cylindryczne (szerokie widoki), 2 sfera 360×180° —
dobór i progi jakości w `references/jakosc-i-rzutowanie.md`.

## Przepisy

Kadry testowe tworzy `scripts/kadry-testowe.sh`: wzór fraktalny 1600×600 pocięty na 3 kadry 700×600
z zakładką 250 px (36%).

### Przepis 1. Pełna panorama z kontrolą jakości

```bash przepis
sh "$SKILL_DIR/scripts/kadry-testowe.sh" > /dev/null
sh "$SKILL_DIR/scripts/panorama.sh" wynik 40 1 k0.jpg k1.jpg k2.jpg
vipsheader wynik.tif
magick wynik.tif -alpha extract -format "puste pola: %[fx:mean==1 ? 0 : 1]\n" info:
# oczekiwane: 44 control points
# oczekiwane: zapisano wynik.tif
# oczekiwane: wynik.tif: 1576x582 uchar, 4 bands
# oczekiwane: puste pola: 0
```

Wynik odtworzył wzór 1600×600 z dokładnością do przycięcia krawędzi (`--crop=AUTO`).

### Przepis 2. Bez punktów kontrolnych nie ma panoramy

```bash przepis
sh "$SKILL_DIR/scripts/kadry-testowe.sh" > /dev/null
pto_gen -f 40 -o same.pto k0.jpg k1.jpg k2.jpg > /dev/null 2>&1
checkpto same.pto > spr.txt 2>&1 || true
grep -E 'control points|unconnected' spr.txt
magick -size 700x600 xc:'#88aadd' a.jpg && cp a.jpg b.jpg
kod=0; sh "$SKILL_DIR/scripts/panorama.sh" niebo 40 1 a.jpg b.jpg || kod=$?; echo "kod=$kod"
# oczekiwane: 0 control points
# oczekiwane: Found unconnected images!
# oczekiwane: kod=1
```

Projekt z samego `pto_gen` nie ma punktów — `hugin_executor` złożyłby kadry w złym miejscu.
Jednolita powierzchnia (niebo, biała ściana) nie daje punktów; `autooptimiser` kończy się wtedy
`Panorama have to have control points`.

### Przepis 3. Polecenia sklejania bez wykonania

```bash przepis
sh "$SKILL_DIR/scripts/kadry-testowe.sh" > /dev/null
sh "$SKILL_DIR/scripts/panorama.sh" p 40 1 k0.jpg k1.jpg k2.jpg > /dev/null
hugin_executor -d --stitching --prefix=x p.pto 2>&1 | grep -o -E '^/usr/bin/nona|^enblend' | sort -u
# oczekiwane: /usr/bin/nona
# oczekiwane: enblend
```

`-d` wypisuje polecenia `nona` i `enblend` — tak sprawdzisz rozmiar płótna i pliki pośrednie
(`x0000.tif`…) przed długim sklejaniem dużej serii.

### Przepis 4. JPEG do publikacji

```bash przepis
sh "$SKILL_DIR/scripts/kadry-testowe.sh" > /dev/null
sh "$SKILL_DIR/scripts/panorama.sh" wynik 40 1 k0.jpg k1.jpg k2.jpg > /dev/null
magick wynik.tif -background white -flatten -quality 88 wynik.jpg
vipsheader wynik.jpg
# oczekiwane: wynik.jpg: 1576x582 uchar, 3 bands
```

Bez spłaszczenia kanału alfa przezroczyste rogi w JPEG stają się czarne.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kadry złożone byle jak, kod 0 | brak punktów kontrolnych | `cpfind`, `checkpto` przed sklejaniem |
| `Assuming a HFOV of 50 degrees` | brak EXIF obiektywu | `pto_gen -f KĄT` |
| `Found unconnected images!` | mała zakładka, jednolita powierzchnia | zakładka 25–40%, `--celeste`, kolejność kadrów |
| średni błąd ponad 3 px | paralaksa, zły kąt | punkty z tła, poprawny `-f` |
| łańcuch zajmuje cały serwer | domyślne wątki | `--ncores`, `-t`, `OMP_NUM_THREADS` |
| czarne rogi w JPEG | alfa | `-flatten` |
| `input images too small for coarse mask` | małe obrazy testowe | nieszkodliwe |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `scripts/panorama.sh` | cały łańcuch od kadrów do `PREFIKS.tif` z kontrolą połączeń i ograniczeniem wątków |
| `scripts/kadry-testowe.sh` | kadry z zakładką do próby łańcucha bez zdjęć klienta |
| `references/jakosc-i-rzutowanie.md` | prawdziwa seria zdjęć: zakładka, paralaksa, kąt widzenia, dobór rzutowania, progi `checkpto`, kontrola szwów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hugin-executor` · danaco-id-0970 · plik `SKILL.md`
