---
skill: f3d
danaco-id: danaco-id-0014
program: f3d
plik: references/turntable-animacje-tekstury.md
temat: "Serie klatek obrotu (turntable), stan animacji w wybranej sekundzie, tekstury nadpisane z plików"
---

# Turntable, animacje i tekstury z plików

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy z modelu 3D trzeba zrobić obrót do GIF lub wideo, gdy chcesz zobaczyć
model animowany w wybranej chwili albo gdy model nie ma materiałów i trzeba nałożyć tekstury z
osobnych plików.

## Turntable: seria klatek obrotu

Program `f3d` renderuje jeden obraz na wywołanie, więc obrót powstaje w pętli: każda klatka to
osobne wywołanie z innym `--camera-azimuth-angle`. Klatki składa potem `ffmpeg9` (MP4) albo
`gifski` (GIF). Gotowa realizacja to `$SKILL_DIR/scripts/turntable.sh`:

```bash
HDRI=/danaco-nexus/danaco-programs/zasoby/media/blender/polyhaven-hdri-pelne/brown_photostudio_02_2k.hdr \
  bash "$SKILL_DIR/scripts/turntable.sh" model.glb tt 36 1000
```

Parametry skryptu: model, katalog wyjścia, liczba klatek (domyślnie 36) i bok klatki w pikselach
(domyślnie 1000). Skrypt tworzy w katalogu klatki `k_000.png`, `k_001.png` i dalsze oraz film
`obrot.mp4` o wymiarach 500 × 500.

Ten sam obrót wprost w powłoce, z azymutem co 10 stopni:

```bash
mkdir -p tt
for i in $(seq 0 35); do
  f3d --verbose=quiet --output=$(printf 'tt/k_%03d.png' $i) --resolution=1000,1000 \
      --hdri-file=$H --hdri-ambient -t --camera-azimuth-angle=$((i*10)) model.glb
done
```

Film MP4 i GIF z klatek:

```bash
ffmpeg9 -y -framerate 24 -i tt/k_%03d.png -vf scale=500:500 -c:v libx264 -pix_fmt yuv420p -crf 20 obrot.mp4
gifski -o obrot.gif --fps 12 --width 400 tt/k_*.png
```

### Pomiary i uwagi

- Sprawdzone 02.10.2026: 36 klatek po 1000 px powstało w 40 s, czyli około 1,1 s na klatkę, bo każde
  wywołanie od nowa wczytuje HDRI. MP4 500 × 500 miał 498 KB.
- Nazwy klatek z zerami wiodącymi (`%03d`) są konieczne. Bez nich `ffmpeg` i sortowanie powłoki
  mieszają kolejność klatek.
- Kadr nieznacznie przesuwa się między klatkami: bryła obiektu w kadrze miała 724 × 770 px przy 0° i
  822 × 744 px przy 180°. `f3d` kadruje według tej samej kuli otaczającej, więc obrót jest płynny, ale
  trzeba zostawić margines wokół modelu.
- Klatek 0° i 360° nie dubluj. Przy 36 klatkach pętla `seq 0 35` kończy na 350°, a następna klatka po
  zapętleniu filmu to znów 0°.
- Przy dużej liczbie klatek uruchamiaj pętlę przez `nice -n 19`, żeby nie obciążać serwera.
- Ścieżki modeli podawaj w cudzysłowie, szczególnie w zbiorze Kenney, gdzie katalogi mają spacje.

## Animacje: stan w wybranej sekundzie

Opcja `--animation-time` renderuje model w stanie, w jakim jest w podanej sekundzie animacji:

```bash
f3d --verbose=quiet --output=klatka_1_5.png --animation-time=1.5 Fox.glb
```

Sprawdzone na modelu Fox.glb: klatki z 0,5 s i 1,0 s różniły się w 9,8% pikseli, więc opcja działa i
daje różne stany. Sekwencję animacji renderuj pętlą jak w turntable, zmieniając `--animation-time`
zamiast azymutu. Modele próbne z animacjami leżą w
`/danaco-nexus/danaco-programs/zasoby/3d/gltf-sample-assets/Models/*/glTF-Binary/*.glb`.

## Tekstury nadpisane z plików

Model bez materiałów (typowo OBJ z mapami UV) można pokazać z teksturami z osobnych plików:

```bash
f3d --verbose=quiet --output=z_tekstura.png --texture-base-color=kolor.png \
    --texture-normal=normalna.png --texture-material=orm.png model.obj
```

Znaczenie opcji:

| Opcja | Zawartość pliku |
|---|---|
| `--texture-base-color` | kolor podstawowy |
| `--texture-normal` | mapa normalnych |
| `--texture-material` | mapa ORM |

Mapa ORM ma kanały według konwencji glTF: R to occlusion, G to roughness, B to metallic. Plik
zapisany w innej kolejności kanałów da błędne materiały: gładki metal zamieni się w matowy plastik.

Do modeli bez map UV tekstury nie pomogą; wtedy użyj jednolitego materiału przez `--color` i
`--roughness`.

## Potok od eksportu do filmu

1. Eksport modelu z `blender`, `freecadcmd` albo `colmap` z `openmvs`.
2. Kontrola techniczna: `$SKILL_DIR/scripts/kontrola-modelu.sh` (patrz
   `references/kontrola-techniczna-i-regresja.md`).
3. Dobór oświetlenia i kadru na podglądzie roboczym (patrz `references/oswietlenie-i-antyaliasing.md`).
4. Serię klatek renderuje `$SKILL_DIR/scripts/turntable.sh`.
5. Film albo GIF z klatek: `ffmpeg9` i `gifski`; ocena obrazu przez `ssimulacra2`.

Jeśli obrót ma wyglądać jak produkt z cieniem kontaktowym i odbiciami między obiektami, `f3d` się nie
nada, bo nie ma ray tracingu; taki obrót wyrenderuj w `blender`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `f3d` · danaco-id-0014 · plik `references/turntable-animacje-tekstury.md`
