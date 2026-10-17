---
name: pbrt-imgtool
description: "pbrt-imgtool (imgtool z pbrt-v4) obrabia obrazy HDR z renderu bez ponownego liczenia sceny: EXR do PNG z krzywą ACES albo mapowaniem Reinharda, usuwanie świetlików (--despike), przestrzenie barw, kadrowanie, różnica z wzorcem w metrykach MAE, MSE, MRSE i FLIP, średnia serii renderów, statystyki, mapa fałszywych barw i mapa nieba do oświetlenia sceny. Paczka ocenia render, składa arkusz wariantów mapowania do obejrzenia i dobiera liczbę próbek miarą. Sięgaj po nią przy zleceniach: render pbrt z EXR do PNG, obraz płaski albo przepalony, usuń jasne piksele, porównaj render z wzorcem, ile próbek wystarczy, uśrednij kilka renderów, niebo do sceny pbrt. Ogólna obróbka PNG i JPEG to magick, EXR z OpenColorIO oiiotool."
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

## Koncepcja przed obróbką

O wyglądzie renderu decyduje obróbka EXR, nie tylko scena. Przed konwersją:

1. Zmierz render (`scripts/ocena-renderu.sh`): maksimum, udział składowych ponad biel, ryzyko świetlików.
2. Zdecyduj o charakterze obrazu: neutralny (bez mapowania, ekspozycja), fotograficzny (`--tonemap`) czy filmowy (`--aces-filmic`).
3. Obejrzyj arkusz wariantów (`scripts/arkusz-tonow.sh`) i wybierz wzrokiem; ACES nie jest lepszy z zasady (pomiar w `references/mapowanie-tonow-i-barwa.md`).
4. Liczbę próbek dobierz miarą (`scripts/dobor-spp.sh`), nie „na oko”.

Banały do ominięcia: ACES na każdym renderze z przyzwyczajenia, `--despike` na szumie rozproszonym, niebo z domyślną wysokością słońca i bez obrotu osi.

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

Kod 1 przy różnicy pozwala użyć `diff` jako kontroli w skrypcie (z `--difftol` w procentach). Do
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

### Ocena renderu i arkusz wariantów na scenie z niebem

```bash przepis
cp "$SKILL_DIR/assets/scena-niebo.pbrt" .
pbrt-imgtool makesky --elevation 35 --turbidity 3 --resolution 256 --outfile niebo.exr > /dev/null 2>&1
pbrt --nthreads 4 scena-niebo.pbrt > /dev/null 2>&1
bash $SKILL_DIR/scripts/ocena-renderu.sh niebo-render.exr
bash $SKILL_DIR/scripts/arkusz-tonow.sh niebo-render.exr arkusz.png
# oczekiwane: rozdzielczosc 240x160
# oczekiwane: zalecenie: pbrt-imgtool convert --aces-filmic
# oczekiwane: zapisano arkusz.png
```

Niebo z `makesky` ma pionową oś Y, a scena oś Z: scena wzorcowa obraca światło o −90° wokół X, inaczej
tło nad horyzontem jest czarne. Wynik arkusza obejrzyj przed wyborem mapowania.

### Dobór liczby próbek miarą

```bash przepis
cp "$SKILL_DIR/assets/scena-niebo.pbrt" .
pbrt-imgtool makesky --elevation 35 --turbidity 3 --resolution 256 --outfile niebo.exr > /dev/null 2>&1
bash $SKILL_DIR/scripts/dobor-spp.sh scena-niebo.pbrt 2,8 > tabela.txt
cat tabela.txt
python3 -c 'import re; w = [float(x) for x in re.findall(r"^\s+\d+\s+([0-9.]+)", open("tabela.txt").read(), re.M)]; print("blad maleje" if w[1] < w[0] else "blad nie maleje")'
# oczekiwane: wzorzec: 32 spp
# oczekiwane: blad maleje
```

### Poświata z progiem liczonym z obrazu

```bash przepis
cp "$SKILL_DIR/assets/scena-kula.pbrt" .
pbrt --nthreads 4 --outfile kula.exr scena-kula.pbrt > /dev/null 2>&1
pbrt-imgtool bloom --outfile bez.exr kula.exr > /dev/null 2>&1 || true
test -e bez.exr && echo "powstał" || echo "bez poświaty nie powstał"
bash $SKILL_DIR/scripts/bloom-z-progiem.sh kula.exr poswiata.exr
# oczekiwane: bez poświaty nie powstał
# oczekiwane: zapisano poswiata.exr
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `pbrt-imgtool --version` kończy się błędem | opcji nie ma | wersja jak `pbrt` (pbrt-v4) |
| `pbrt-imgtool convert --help` kończy się błędem | pomoc polecenia to `help <polecenie>` | `pbrt-imgtool help convert` |
| skrypt przerywa się po `diff` | kod 1 przy różnicy obrazów | `|| true` albo świadome sprawdzenie kodu |
| PNG płaski albo przepalony | brak mapowania tonów | `--aces-filmic` albo `--tonemap --maxluminance N` |
| `denoise-optix` nie działa | wymaga GPU NVIDIA | więcej próbek w `pbrt`, średnia serii |
| `average` nic nie znajduje | podano nazwę pliku zamiast prefiksu | prefiks wspólny dla serii (`seria-`) |
| tło nad horyzontem czarne po `makesky` | mapa nieba ma oś Y, scena oś Z | `Rotate -90 1 0 0` w bloku światła `infinite` |
| scena z niebem bardzo ciemna | maksimum mapy poniżej 1 | `"float scale" [12]` w świetle `infinite` |
| `--despike` nic nie zmienia | szum rozproszony, nie pojedyncze świetliki | więcej próbek albo średnia serii |
| `bloom` nie zapisuje pliku, następny krok nie widzi obrazu | próg (`--level`) wyższy od maksimum obrazu albo domyślny nieskończony | `scripts/bloom-z-progiem.sh` |
| `cat --list` kończy się `FATAL Check failed` | polecenie obsługuje tylko obrazy jednokanałowe | `cat --csv` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/mapowanie-tonow-i-barwa.md` | wybór mapowania tonów, ekspozycja, przestrzenie barw, świetliki, zmierzone warianty |
| `references/seria-niebo-i-porownanie.md` | dobór spp miarą, średnia serii, porównanie MSE i FLIP, niebo z `makesky` i jego pułapki |
| `references/polecenia-uzupelniajace.md` | gdy potrzebne są `falsecolor`, `bloom`, `error`, `cat`, `info` lub `assemble`: opcje, błędy, sprawdzone zachowania |
| `scripts/ocena-renderu.sh` | przed konwersją: maksimum, przepalenia, ryzyko świetlików, zalecane opcje |
| `scripts/arkusz-tonow.sh` | cztery warianty obróbki jednego renderu na jednym obrazie do wyboru wzrokiem |
| `scripts/dobor-spp.sh` | tabela MSE i czasu dla kolejnych liczb próbek względem wzorca |
| `scripts/bloom-z-progiem.sh` | gdy do renderu ma dojść poświata: próg liczony jako ułamek maksimum, kod 1 przy braku wyniku |
| `assets/scena-kula.pbrt` | szybki render do prób obróbki, porównań i średniej |
| `assets/scena-niebo.pbrt` | scena z niebem z `makesky`, matową, metalową i szklaną kulą; wymaga `niebo.exr` w tym samym katalogu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pbrt-imgtool` · danaco-id-0026 · plik `SKILL.md`
