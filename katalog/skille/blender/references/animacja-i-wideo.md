# Animacja w Blenderze i wideo z klatek

## Turntable produktu (najczęstsze)

```bash
ROZ=960x960 PROBKI=24 bash scripts/turntable.sh model.glb wynik/tt 72 -- --wysokosc 0.26
```
72 klatki @ 24 fps = 3 s na pełny obrót (spokojnie; 48 kl. = 2 s – dynamicznie, 120 kl. – luksus/
biżuteria). Skrypt: klucze obrotu na pustym obiekcie-rodzicu w klatkach 1 i N+1 (wartość 360° leży
poza zakresem → ostatnia klatka nie dubluje pierwszej), interpolacja `LINEAR`, stały seed szumu.
Kontrola pętli: szew (ostatnia→pierwsza) ≈ różnica sąsiednich klatek (zmierzone 5,87% vs 6,06%).

## Klucze i interpolacja (Blender 5.2)

```python
o.keyframe_insert("location", frame=1); o.location.z = 2; o.keyframe_insert("location", frame=24)
act = o.animation_data.action
krzywe = [fc for w in act.layers for p in w.strips for kb in p.channelbags for fc in kb.fcurves]
for fc in krzywe:
    for k in fc.keyframe_points:
        k.interpolation = "BEZIER"     # domyślne; "LINEAR" pętle, "BACK"/"ELASTIC" + k.easing = "EASE_OUT" – sprężystość
```
`act.fcurves` w 5.2 nie istnieje (sprawdzone) – kod z tutoriali do 4.x rzuca `AttributeError`.

## Render sekwencji i wideo

- `s.render.filepath = "/abs/kat/k_"` + `bpy.ops.render.render(animation=True)` → `k_0001.png…`.
- Szum między klatkami: `s.cycles.seed = 0; s.cycles.use_animated_seed = False` + odszumianie.
- Ruch szybki: `s.render.use_motion_blur = True` (dłuższy render, płynniejszy odbiór).
- Wideo: `ffmpeg -framerate 24 -i k_%04d.png -c:v libx264 -crf 18–20 -preset slow -pix_fmt yuv420p -movflags +faststart wyj.mp4`;
  WebM VP9 `-crf 32–34 -b:v 0`; z alfą (`film_transparent`) – `-pix_fmt yuva420p` (VP9) lub ProRes 4444.
- Budżet: `scripts/budzet-renderu.sh … KLATKI` przed startem; długie serie w tle z `LIMIT`.

## Gdzie indziej

Animacja logo 3D (błysk, kołysanie, wjazd): skill `logo3d` (`animuj.sh`). Animacja płaska logo:
`lottie-narzedzia`. Montaż i dźwięk: `ffmpeg`.
