---
name: iopaint
description: "Usuwa ze zdjęć obiekty, napisy, znaki wodne, przewody i zabrudzenia skanów według maski i domalowuje miejsce treścią dopasowaną do otoczenia: IOPaint 1.6.0 z siecią LaMa na CPU (realistyczne tekstury, kilka do kilkunastu sekund na partię) albo klasycznym algorytmem OpenCV cv2 do szybkiej próby. Działa wsadowo poleceniem iopaint run na katalogach obrazów i masek (biel = do usunięcia), z podglądem oryginał, maska i wynik w jednym pliku. Używaj zawsze, gdy pada „usuń napis albo znak wodny ze zdjęcia”, „usuń przechodnia albo zbędny obiekt z kadru”, „wyczyść rysy na skanie”, także gdy użytkownik nie wymienia IOPaint. Całe tło usuwa rembg albo transparent-background, nową treść z opisu tworzy sd-cpp lub comfyui, ręczny retusz gimp."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0972
  program: iopaint
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "1.6.0"
---

# iopaint — usuwanie obiektów według maski

Jakość wyniku zależy głównie od maski, nie od parametrów silnika: maska ma zakrywać obiekt z
marginesem (półcienie, włosy, cień), inaczej zostaje „duch” obiektu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `iopaint` (nakładka ustawia katalog modeli `/danaco-nexus/danaco-programs/modele/obraz/iopaint`) |
| wersja | IOPaint 1.6.0 |
| modele | `iopaint list`: `lama` (big-lama), `cv2`; innych modeli nie ma |
| czas | obraz 300×200: ok. 12–13 s na wywołanie przy obciążonym serwerze (głównie start i ładowanie); każdy kolejny obraz w tym samym wywołaniu — ułamek sekundy |
| pamięć | `lama` ok. 1 GB, `cv2` ok. 0,5 GB |

| Zadanie | Program |
|---|---|
| usunięcie obiektu, napisu, znaku wodnego, rys | `iopaint` |
| usunięcie całego tła, wycięcie obiektu | `rembg`, `transparent-background` |
| nowa treść z opisu, inpainting z promptem | `sd-cpp`, `comfyui` |
| ręczny retusz z kontrolą piksela | `gimp`, `krita` |
| powiększenie po retuszu | `realesrgan` |

## Wywołanie

```
iopaint run --model=lama|cv2 --device=cpu --image=KATALOG|PLIK --mask=KATALOG|PLIK --output=KATALOG [--concat]
```

- Maska: biel = usuń, czerń = zachowaj; w katalogu masek ta sama nazwa co obraz; pojedynczy plik maski
  działa dla wszystkich obrazów (skalowany do wymiarów).
- Wynik zawsze PNG o nazwie obrazu w katalogu `--output`.
- Wiele obrazów podawaj jednym wywołaniem — model ładuje się raz.
- `OMP_NUM_THREADS=4` i `nice -n 10` na wspólnym serwerze.

## Przepisy

### Przepis 1. Usunięcie napisu siecią LaMa

```bash przepis
# limit: 300
export OMP_NUM_THREADS=4
mkdir we maski
magick -size 300x200 gradient:'#1e3a8a'-'#e0662a' -gravity center -fill white -pointsize 40 -annotate 0 NAPIS we/z.png
magick -size 300x200 xc:black -fill white -draw "rectangle 80,75 220,125" maski/z.png
nice -n 10 iopaint run --model=lama --device=cpu --image=we/ --mask=maski/ --output=wynik/ > run.log 2>&1
for f in we/z.png wynik/z.png; do magick "$f" -crop 140x50+80+75 +repage -colorspace gray -threshold 90% -format "$f biel=%[fx:round(mean*100)]%%\n" info:; done
# oczekiwane: we/z.png biel=14%
# oczekiwane: wynik/z.png biel=0%
```

Białe litery zajmowały 14% obszaru maski, po LaMie — 0%; gradient domalowany w ciągłości.

### Przepis 2. Szybka próba cv2 i podgląd `--concat`

```bash przepis
# limit: 300
export OMP_NUM_THREADS=4
mkdir we maski
magick -size 300x200 gradient:'#1e3a8a'-'#e0662a' -gravity center -fill white -pointsize 40 -annotate 0 NAPIS we/z.png
magick -size 300x200 xc:black -fill white -draw "rectangle 80,75 220,125" maski/z.png
iopaint run --model=cv2 --device=cpu --image=we/ --mask=maski/ --output=podglad/ --concat > run.log 2>&1
vipsheader podglad/z.png
# oczekiwane: podglad/z.png: 900x200
```

`--concat` składa oryginał, maskę i wynik obok siebie (3× szerokość) — szybki przegląd partii przed
oddaniem. `cv2` wystarcza na jednolitym tle; na fakturach rozmazuje obszar w plamę.

### Przepis 3. `--output` jest zawsze katalogiem

```bash przepis
# limit: 300
mkdir we maski
magick -size 300x200 gradient:'#1e3a8a'-'#e0662a' we/z.png
magick -size 300x200 xc:black -fill white -draw "rectangle 80,75 220,125" maski/z.png
iopaint run --model=cv2 --device=cpu --image=we/z.png --mask=maski/z.png --output=wynik.png > run.log 2>&1
test -d wynik.png && echo "wynik.png to katalog"; ls wynik.png
# oczekiwane: wynik.png to katalog
# oczekiwane: z.png
```

### Przepis 4. Brakująca maska w partii

```bash przepis
# limit: 300
mkdir we maski
magick -size 300x200 gradient:'#1e3a8a'-'#e0662a' we/z.png
cp we/z.png we/drugie.png
magick -size 300x200 xc:black -fill white -draw "rectangle 80,75 220,125" maski/z.png
kod=0; iopaint run --model=cv2 --device=cpu --image=we/ --mask=maski/ --output=wynik/ > run.log 2>&1 || kod=$?
echo "kod=$kod"; grep -o 'mask for we/drugie.png not found' run.log; ls wynik
# oczekiwane: kod=0
# oczekiwane: mask for we/drugie.png not found
# oczekiwane: z.png
```

Brak maski to ostrzeżenie, nie błąd — kod 0, a pliku wyniku brakuje. Po partii porównaj liczbę wyników
z liczbą wejść i przejrzyj dziennik pod kątem `not found`.

### Przepis 5. Maska z marginesem

```bash przepis
magick -size 300x200 xc:black -fill white -draw "rectangle 80,75 220,125" obiekt.png
sh "$SKILL_DIR/scripts/maska-z-marginesem.sh" obiekt.png maska0.png 0
sh "$SKILL_DIR/scripts/maska-z-marginesem.sh" obiekt.png maska15.png 15
# oczekiwane: pokrycie kadru 11.98%
# oczekiwane: pokrycie kadru 22.66%
```

Skrypt proguje maskę (także mapę z `transparent-background` albo `rembg`) do czerni i bieli i rozszerza
ją o zadany margines. Dobór marginesu na prawdziwym zdjęciu — `references/prawdziwe-zdjecia.md`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „duch” obiektu, obrys, cień | maska po konturze | margines 10–20 px |
| brak części wyników, kod 0 | maska o innej nazwie | ta sama nazwa bazowa, kontrola dziennika |
| `wynik.png` jest katalogiem | `--output` to zawsze katalog | podawaj katalog |
| rozmazana plama na fakturze | `cv2` | `lama` |
| nic się nie zmieniło | maska w innym miejscu lub rozmiarze | `magick compare -metric AE` na wycinku |
| powtarzane łaty, zgadywana treść | obszar ponad 10–15% kadru | mniejszy obszar albo retusz ręczny |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `scripts/maska-z-marginesem.sh` | progowanie maski i rozszerzenie o margines przed `iopaint run`, z pokryciem kadru |
| `references/prawdziwe-zdjecia.md` | obiekt na prawdziwym zdjęciu: automatyczna maska, dobór marginesu, `cv2` kontra `lama`, ocena bez wzorca, duże obrazy, granice |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `iopaint` · danaco-id-0972 · plik `SKILL.md`
