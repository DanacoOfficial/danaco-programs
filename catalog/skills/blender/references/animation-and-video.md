---
skill: blender
danaco-id: danaco-id-0006
program: blender
plik: references/animation-and-video.md
temat: "Animacja w Blenderze 5.2: obrót 360°, klucze i interpolacja, render sekwencji, wideo z klatek"
---

# Animacja w Blenderze i wideo z klatek

**Kiedy czytać ten plik.** Gdy produkt ma się obracać (turntable), obiekt ma się poruszać w
scenie budowanej kodem albo z klatek PNG trzeba złożyć MP4 lub WebM. Zawiera też zmianę API
akcji w wersji 5.x, która łamie kod z samouczków do 4.x.

## Obrót ujęcia z koncepcją (puszka, pudełko, logo)

`scripts/ujecie.py --obrot N` obraca produkt wokół osi pionowej o 360° w N klatkach; światła i kamera stoją, więc
odbicia przesuwają się po bryle jak w studiu. Klatki idą do `-o wzor_####`, a wideo składa `ffmpeg`
(`-framerate 24 -i wzor_%04d.png -c:v libx264 -pix_fmt yuv420p`). Zasady: idea i światło wybrane na szkicu
pojedynczym (`references/evaluation-and-selection.md`), 24-48 próbek z odszumianiem (`references/sample-budget.md`),
nadruk z jednym szwem: przy obrocie widać miejsce, gdzie brzegi grafiki się stykają, więc ułóż je na tyle
puszki (kolor tła etykiety po obu stronach szwu musi być ten sam). Pierwsza klatka musi różnić się od ostatniej
o jeden krok obrotu, inaczej pętla zacina się na dwóch identycznych klatkach.

Zmierzone na puszce z aktualną etykietą `assets/etykieta-puszka.png` (11.10.2026: 6 klatek, 320 x 400, 16 próbek,
światło twarde, tło `#e9572b`, ogniskowa 100 mm, `--hdri-energia 0.15`, 4 wątki): render trwa około 30 s, czyli 5 s na
klatkę. Środek nadruku („100%”) patrzy w obiektyw w klatce 1; w klatkach 3-4 kamera widzi ciemnoczerwone pole
boczne i tył, a skraje grafiki mają ten sam kolor po obu stronach szwu, więc szwu nie widać nawet przy
czterokrotnym powiększeniu klatki 4. Różnica sąsiednich klatek (RMSE) mieści się w 6,9-11,1%, a szew pętli
(klatka 6 do 1) wynosi 6,3%, czyli nie przekracza różnicy sąsiednich klatek. Przy 6 klatkach krok to 60°, więc
ruch jest skokowy; do wideo użyj 48-72 klatek, a 6 wystarcza do kontroli szwu i nadruku.

```bash przepis
# limit: 300
S="$SKILL_DIR"
WATKI=4 bash $S/scripts/b8.sh -P $S/scripts/ujecie.py -- --bryla puszka --etykieta $S/assets/etykieta-puszka.png --swiatlo twarde --tlo "#e9572b" --ogniskowa 100 --hdri-energia 0.15 --rozdzielczosc 320x400 --probki 16 --obrot 6 -o "$PWD/k_" > obrot.log 2>&1
ls k_*.png | wc -l
magick identify -format '%wx%h\n' k_0001.png
# oczekiwane: 6
# oczekiwane: 320x400
```

## Obrót produktu 360° (najczęstszy przypadek)

```bash przepis-bez-uruchomienia
# powód: wymaga modelu glb i HDRI z katalogu zasobów serwera oraz programów ffmpeg i magick
M=/danaco-nexus/danaco-programs/assets/3d/gltf-sample-assets/Models/WaterBottle/glTF-Binary/WaterBottle.glb
ROZ=960x960 PROBKI=24 bash $SKILL_DIR/scripts/turntable.sh $M wynik/tt 72 -- --wysokosc 0.26
```

Skrypt `turntable.sh` uruchamia `studio-produkt.py --obrot N`, składa klatki w MP4 (H.264,
`yuv420p`, `+faststart`) i WebM (VP9), a na końcu porównuje szew pętli z różnicą sąsiednich klatek.
Zmienne: `ROZ` (domyślnie 960x960), `PROBKI` (24), `FPS` (24).

Dobór długości przy 24 kl./s:

| Klatki | Czas obrotu | Charakter |
|---|---|---|
| 48 | 2 s | dynamicznie |
| 72 | 3 s | spokojnie, domyślnie |
| 120 | 5 s | luksus, biżuteria |

Jak zbudowana jest pętla: klucze obrotu stoją na pustym obiekcie-rodzicu w klatkach 1 i N+1.
Wartość 360° leży poza zakresem renderowanych klatek, więc ostatnia klatka nie powtarza
pierwszej. Interpolacja jest `LINEAR`, a ziarno szumu stałe (`seed = 0`,
`use_animated_seed = False`), żeby szum nie migotał między klatkami.

Kontrola pętli: szew (ostatnia klatka do pierwszej) powinien różnić się mniej więcej tyle, ile
sąsiednie klatki. Zmierzone: szew 5,87% wobec 6,06% między sąsiednimi (RMSE). Skrypt wypisuje
`OK – pętla bez skoku` albo `SKOK – sprawdź klucze obrotu`, gdy szew przekracza 1,5 raza różnicę
sąsiednich klatek.

## Klucze i interpolacja (Blender 5.2)

```python
o.keyframe_insert("location", frame=1); o.location.z = 2; o.keyframe_insert("location", frame=24)
act = o.animation_data.action
krzywe = [fc for w in act.layers for p in w.strips for kb in p.channelbags for fc in kb.fcurves]
for fc in krzywe:
    for k in fc.keyframe_points:
        k.interpolation = "BEZIER"
```

- `BEZIER` to wartość domyślna (wyhamowanie na końcach). `LINEAR` stosuj do pętli, a `BACK` lub
  `ELASTIC` razem z `k.easing = "EASE_OUT"` dla efektu sprężystości.
- `act.fcurves` w 5.2 nie istnieje; kod z samouczków do 4.x rzuca `AttributeError`.
- Wersja odporna na obie linie API zbiera krzywe z `act.fcurves`, a gdy są puste, schodzi
  przez `layers`, `strips`, `channelbags` (tak robi `$SKILL_DIR/scripts/studio-produkt.py`).

## Render sekwencji i wideo

- Ustaw `scena.render.filepath = "/abs/kat/k_"` i wywołaj `bpy.ops.render.render(animation=True)`;
  powstaną pliki `k_0001.png`, `k_0002.png` i kolejne. Przepis sprawdzalny jest w `SKILL.md`
  (animacja kluczami i sekwencja klatek).
- Szum między klatkami: `scena.cycles.seed = 0`, `scena.cycles.use_animated_seed = False` oraz
  odszumianie.
- Ruch szybki: `scena.render.use_motion_blur = True` (render dłuższy, odbiór płynniejszy).
- Opcjami wiersza poleceń: `-s` i `-e` wskazują zakres, `-a` renderuje animację sceny.

Składanie wideo programem `ffmpeg`:

```bash
ffmpeg -framerate 24 -i k_%04d.png -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -movflags +faststart wyj.mp4
ffmpeg -framerate 24 -i k_%04d.png -c:v libvpx-vp9 -crf 34 -b:v 0 wyj.webm
```

- H.264: `-crf 18–20` to jakość wysoka; `yuv420p` zapewnia odtwarzanie w przeglądarkach.
- WebM VP9: `-crf 32–34` przy `-b:v 0`.
- Wideo z kanałem alfa (`film_transparent`): `-pix_fmt yuva420p` w VP9 albo ProRes 4444.
- Po złożeniu sprawdź `ffprobe`: kodek, `yuv420p`, liczbę klatek i czas trwania.

## Budżet czasu

Przed długą serią policz czas: `bash $SKILL_DIR/scripts/budzet-renderu.sh studio-produkt.py
960x960 48 72 -- --model … --wysokosc 0.26` (czwarty argument to liczba klatek). Skrypt renderuje
dwa małe pomiary w jednej czwartej rozdzielczości z P i 2P próbkami, rozdziela narzut sceny od
kosztu próbkowania i podaje szacunek z zapasem 25%. Długie serie uruchamiaj w tle z `LIMIT`.

```bash
S="$SKILL_DIR/scripts"
M=/danaco-nexus/danaco-programs/assets/3d/gltf-sample-assets/Models/WaterBottle/glTF-Binary/WaterBottle.glb
bash $S/budzet-renderu.sh $S/studio-produkt.py 1600x1600 128 -- --model $M --wysokosc 0.26
```

Zmierzony przykład: szacunek 79 s przy narzucie 1,4 s, rzeczywisty finał 95 s (stąd zapas).

## Gdzie indziej

Animację logo 3D (błysk, kołysanie, wjazd) prowadzi program `logo3d`, animację płaską logo
`lottie-narzedzia`, montaż i dźwięk `ffmpeg`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender` · danaco-id-0006 · plik `references/animation-and-video.md`
