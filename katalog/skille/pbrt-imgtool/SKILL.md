---
name: pbrt-imgtool
description: "pbrt-imgtool (imgtool z pbrt-v4) obrabia obrazy HDR z renderu bez ponownego liczenia sceny: EXR do PNG z krzywą ACES albo mapowaniem Reinharda, usuwanie świetlików (--despike), przestrzenie barw sRGB, DCI-P3, Rec2020, ACES, kadrowanie, różnica z wzorcem w metrykach MAE, MSE, MRSE i FLIP z kodem wyjścia, średnia serii renderów, statystyki obrazu, mapa fałszywych barw i mapa nieba do oświetlenia sceny. Sięgaj po ten skill przy zleceniach: render pbrt z EXR do PNG, obraz z renderu wygląda płasko albo przepalony, usuń jasne piksele z renderu, porównaj render z wzorcem, ile próbek wystarczy, uśrednij kilka renderów, wygeneruj niebo do sceny pbrt. Ogólna obróbka PNG i JPEG to magick, EXR z OpenColorIO oiiotool."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, bez okna); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0026
  program: pbrt-imgtool
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "pbrt-v4 b4ce968"
---

# pbrt-imgtool — obróbka obrazów z renderu pbrt

`pbrt-imgtool` to `imgtool` z pbrt-v4: działa na obrazach z renderu (EXR, PNG, PFM), a nie na
scenach. Zamienia HDR na obraz do pokazania, mierzy różnicę względem wzorca, uśrednia serie
i przygotowuje mapę nieba dla `pbrt`. Nie odszumia — mniej szumu daje tylko więcej próbek.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/pbrt-imgtool` → `3d/pbrt-v4/program/imgtool` |
| pomoc | `pbrt-imgtool` bez argumentów (lista poleceń), `pbrt-imgtool help <polecenie>`; `--version` nie istnieje |
| polecenia | `convert`, `diff`, `error`, `average`, `info`, `cat`, `bloom`, `falsecolor`, `assemble`, `makesky`, `denoise-optix` (wymaga GPU NVIDIA — na serwerze nie działa) |
| kody wyjścia `diff` | 0 obrazy zgodne w granicy `--difftol`, 1 obrazy różne |

## Kiedy pbrt-imgtool, a kiedy inny program

| Zadanie | Program |
|---|---|
| EXR z `pbrt` do PNG, despike, porównanie renderów, średnia serii, niebo do sceny | `pbrt-imgtool` |
| render sceny | `pbrt` |
| EXR z OpenColorIO, zmiana przestrzeni barw w potokach VFX | `oiiotool` |
| skalowanie, napisy, kompozycja PNG i JPEG | `magick` |
| percepcyjne metryki jakości obrazów 8-bitowych | `ssimulacra2`, `butteraugli` |

## Najważniejsze polecenia i opcje

| Polecenie | Opcje | Działanie |
|---|---|---|
| `convert` | `--outfile`, `--aces-filmic`, `--tonemap`, `--maxluminance`, `--despike V`, `--colorspace`, `--crop`, `--scale`, `--gamma`, `--clamp`, `--bw`, `--fp16`, `--flipy` | zmiana formatu i obróbka pikseli |
| `diff` | `--reference`, `--metric MAE\|MSE\|MRSE\|FLIP`, `--difftol`, `--crop`, `--outfile` | różnica z wzorcem, opcjonalnie obraz różnicy |
| `average` | `--outfile`, prefiks plików | średnia wszystkich plików o danym prefiksie |
| `info` | — | rozdzielczość, format pikseli, przestrzeń barw, czas renderu |
| `makesky` | `--elevation`, `--turbidity`, `--albedo`, `--resolution`, `--outfile` | mapa nieba do `LightSource "infinite"` |
| `falsecolor` | `--maxvalue`, `--outfile` | mapa fałszywych barw jasności (diagnoza przepaleń) |

## Przepisy

Przepisy renderują scenę `assets/scena-kula.pbrt` poleceniem `pbrt` (około 0,5 s) i obrabiają wynik.

### EXR do PNG z krzywą ACES i usuwaniem świetlików

```bash przepis
cp "$SKILL_DIR/assets/scena-kula.pbrt" .
pbrt --nthreads 4 --outfile kula.exr scena-kula.pbrt > /dev/null 2>&1
pbrt-imgtool convert --aces-filmic --despike 8 --outfile kula.png kula.exr
python3 -c 'import struct; d = open("kula.png", "rb").read(24); print("png", *struct.unpack(">II", d[16:24]))'
# oczekiwane: despiked
# oczekiwane: png 160 120
```

`--despike 8` zastępuje medianą 3×3 każdy piksel jaśniejszy niż 8; wypisuje liczbę zmienionych
pikseli. Bez `--aces-filmic` (albo `--tonemap`) jasne partie są po prostu obcinane do bieli.

### Różnica z wzorcem i kod wyjścia

```bash przepis
cp "$SKILL_DIR/assets/scena-kula.pbrt" .
pbrt --nthreads 4 --spp 64 --outfile wzorzec.exr scena-kula.pbrt > /dev/null 2>&1
pbrt --nthreads 4 --spp 4 --outfile szybki.exr scena-kula.pbrt > /dev/null 2>&1
pbrt-imgtool diff --metric MSE --reference wzorzec.exr szybki.exr > roznica.txt 2>&1 || echo "kod=$?"
grep -o 'MSE = 0\.00[0-9]' roznica.txt
pbrt-imgtool diff --metric MSE --reference wzorzec.exr wzorzec.exr && echo "identyczne: kod 0"
# oczekiwane: kod=1
# oczekiwane: MSE = 0.00
# oczekiwane: identyczne: kod 0
```

Kod 1 przy różnicy pozwala użyć `diff` jako bramki w skrypcie (z `--difftol` w procentach). Do
doboru liczby próbek porównuj render N spp z renderem 4× dłuższym.

### Średnia serii renderów z różnymi ziarnami

```bash przepis
cp "$SKILL_DIR/assets/scena-kula.pbrt" .
pbrt --nthreads 4 --spp 64 --outfile wzorzec.exr scena-kula.pbrt > /dev/null 2>&1
for z in 1 2 3; do pbrt --nthreads 4 --spp 4 --seed $z --outfile "seria-$z.exr" scena-kula.pbrt > /dev/null 2>&1; done
pbrt-imgtool average --outfile srednia.exr seria-
pbrt-imgtool diff --metric MSE --reference wzorzec.exr seria-1.exr > jeden.txt 2>&1 || true
pbrt-imgtool diff --metric MSE --reference wzorzec.exr srednia.exr > sredni.txt 2>&1 || true
python3 -c 'import re; j, s = (float(re.search(r"MSE = ([0-9.]+)", open(f).read()).group(1)) for f in ("jeden.txt", "sredni.txt")); print("srednia lepsza" if s < j else "srednia gorsza")'
# oczekiwane: srednia lepsza
```

Średnia trzech renderów po 4 spp (różne `--seed`) ma około 2,5× mniejsze MSE niż jeden render —
sposób na dokończenie renderu przerwanego w częściach albo liczonego na kilku maszynach.

### Mapa nieba do oświetlenia sceny

```bash przepis
pbrt-imgtool makesky --elevation 30 --turbidity 3 --resolution 128 --outfile niebo.exr
pbrt-imgtool info niebo.exr > info.txt 2>&1; grep resolution info.txt | head -1
# oczekiwane: resolution (128, 128)
```

W scenie: `LightSource "infinite" "string filename" "niebo.exr"`; do finału `--resolution 2048`
(domyślna).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `pbrt-imgtool --version` kończy się błędem | opcji nie ma | wersja jak `pbrt` (pbrt-v4) |
| `pbrt-imgtool convert --help` kończy się błędem | pomoc polecenia to `help <polecenie>` | `pbrt-imgtool help convert` |
| skrypt przerywa się po `diff` | kod 1 przy różnicy obrazów | `|| true` albo świadome sprawdzenie kodu |
| PNG płaski albo przepalony | brak mapowania tonów | `--aces-filmic` albo `--tonemap --maxluminance N` |
| `denoise-optix` nie działa | wymaga GPU NVIDIA | więcej próbek w `pbrt`, średnia serii |
| `average` nic nie znajduje | podano nazwę pliku zamiast prefiksu | prefiks wspólny dla serii (`seria-`) |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `assets/scena-kula.pbrt` | gdy potrzebujesz szybkiego renderu do prób obróbki, porównań i średniej |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pbrt-imgtool` · danaco-id-0026 · plik `SKILL.md`
