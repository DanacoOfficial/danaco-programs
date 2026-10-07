# animacja-logo.py – animacja sceny zapisanej przez `logo3d --blend` (Blender, tryb wsadowy).
# Uruchamiaj przez scripts/animuj.sh (ustawia limity, wątki, kodowanie wideo). Bezpośrednio:
#   blender -b scena.blend -t 8 -P animacja-logo.py -- --typ blysk --klatki 72 --fps 24 \
#       --probki 24 --rozdzielczosc 960x540 --wyjscie KATALOG/klatka_
#
# Typy (obiekty z logo3d: "logo", "kamera", softboxy "klucz", "kontra", "gora", "wypelnienie"):
#   blysk     – pas światła przesuwa się po logo (klasyczny „logo sting”); logo stoi, ruch odblasku
#               na fazach. Pętla: NIE (start i koniec różne) – do intro/outro, 2–3 s.
#   kolysanie – logo obraca się ±KAT° wokół osi pionowej sinusoidalnie; zapętla się bez szwu.
#   wjazd     – logo obraca się z 75° do 0° z wyhamowaniem (ease-out „back”, lekkie przestrzelenie),
#               kamera lekko dojeżdża; ostatnie 30% klatek – logo stoi (czas na odczytanie).
#   obrot     – pełny obrót 360° (liniowo, pętla). Uwaga: widać tył (lustrzane litery) – raczej
#               dla sygnetów symetrycznych.
import argparse
import math
import sys

import bpy

a = argparse.ArgumentParser()
a.add_argument("--typ", choices=["blysk", "kolysanie", "wjazd", "obrot"], default="blysk")
a.add_argument("--klatki", type=int, default=72)
a.add_argument("--fps", type=int, default=24)
a.add_argument("--probki", type=int, default=24)
a.add_argument("--rozdzielczosc", default="960x540")
a.add_argument("--kat", type=float, default=20.0, help="amplituda kołysania w stopniach")
a.add_argument("--wyjscie", required=True, help="prefiks klatek PNG, np. /kat/klatka_")
a.add_argument("--rozmycie-ruchu", action="store_true", help="motion blur (dłużej, ale płynniej)")
arg = a.parse_args(sys.argv[sys.argv.index("--") + 1:])

sc = bpy.context.scene
logo = bpy.data.objects["logo"]
kam = bpy.data.objects.get("kamera")
N = arg.klatki
sc.frame_start, sc.frame_end = 1, N
sc.render.fps = arg.fps
w, h = (int(x) for x in arg.rozdzielczosc.lower().split("x"))
sc.render.resolution_x, sc.render.resolution_y = w, h
sc.render.resolution_percentage = 100
sc.cycles.samples = arg.probki
sc.cycles.use_denoising = True
# stały wzór szumu między klatkami = mniej „mrówek” po odszumieniu
sc.cycles.seed = 0
sc.cycles.use_animated_seed = False
sc.render.use_motion_blur = arg.rozmycie_ruchu
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = arg.wyjscie


def klucz(obj, sciezka, klatka, wartosc, indeks=-1):
    if indeks >= 0:
        getattr(obj, sciezka)[indeks] = wartosc
        obj.keyframe_insert(sciezka, index=indeks, frame=klatka)
    else:
        setattr(obj, sciezka, wartosc)
        obj.keyframe_insert(sciezka, frame=klatka)


def ustaw_interpolacje(obj, interp, easing=None):
    """Blender 5.x: akcje warstwowe – krzywe szukamy w kanałach slotów (fallback na .fcurves)."""
    ad = obj.animation_data
    if not ad or not ad.action:
        return
    krzywe = []
    act = ad.action
    if hasattr(act, "fcurves") and len(act.fcurves):
        krzywe = list(act.fcurves)
    else:
        for warstwa in getattr(act, "layers", []):
            for pas in warstwa.strips:
                for kb in pas.channelbags:
                    krzywe += list(kb.fcurves)
    for fc in krzywe:
        for kp in fc.keyframe_points:
            kp.interpolation = interp
            if easing:
                kp.easing = easing


rz = logo.rotation_euler.z
if arg.typ == "blysk":
    # osobny wąski softbox „pas” przed logo, oświetla tylko logo (light linking jak w logo3d),
    # przejeżdża od lewej do prawej – odblask wędruje po czołach i fazach
    k = bpy.data.objects.get("klucz")
    R = max(logo.dimensions)
    ld = bpy.data.lights.new("pas", "AREA")
    ld.shape = "RECTANGLE"
    ld.size, ld.size_y = 0.04 * R, 2.0 * R
    ld.energy = (k.data.energy if k else 1000.0) * 0.6
    ld.color = (1.0, 0.96, 0.9)
    pas = bpy.data.objects.new("pas", ld)
    sc.collection.objects.link(pas)
    pas.visible_camera = False
    kol = bpy.data.collections.get("tylko_logo")
    if kol:
        pas.light_linking.receiver_collection = kol
    # Pionowe czoło metalu odbija to, co leży PRZED nim na podłodze (stąd blenda w logo3d), więc pas
    # leży na podłodze między logo a kamerą, świeci w górę i jedzie w poprzek – w odbiciu to pionowa
    # smuga światła przesuwająca się po literach.
    cel = logo.matrix_world.translation.copy()
    ld.size, ld.size_y = 0.06 * R, 2.5 * R
    pas.rotation_euler = (math.radians(180), 0, 0)
    for f, x in ((1, cel.x - 1.0 * R), (N, cel.x + 1.0 * R)):
        pas.location = (x, cel.y - 1.6 * R, 0.02 * R)
        pas.keyframe_insert("location", frame=f)
    ustaw_interpolacje(pas, "SINE", "EASE_IN_OUT")
    # blenda (stałe jasne odbicie na czołach) przygaszona w trakcie przejazdu, pełna na końcu –
    # inaczej zagłusza wędrującą smugę
    bl = bpy.data.objects.get("blenda")
    if bl and bl.active_material:
        em = next((n for n in bl.active_material.node_tree.nodes if n.type == "EMISSION"), None)
        if em:
            sila = em.inputs["Strength"]
            pelna = sila.default_value
            for f, v in ((1, 0.2), (int(N * 0.65), 0.2), (N, 1.0)):
                sila.default_value = pelna * v
                sila.keyframe_insert("default_value", frame=f)
    # klucz przyciemniony na starcie, rozjaśnia się – „wyłanianie” logo
    if k:
        e = k.data.energy
        k.data.energy = e * 0.15
        k.data.keyframe_insert("energy", frame=1)
        k.data.energy = e
        k.data.keyframe_insert("energy", frame=int(N * 0.6))
elif arg.typ == "kolysanie":
    amp = math.radians(arg.kat)
    for f in range(1, N + 1):
        logo.rotation_euler.z = rz + amp * math.sin(2 * math.pi * (f - 1) / N)
        logo.keyframe_insert("rotation_euler", index=2, frame=f)
    ustaw_interpolacje(logo, "LINEAR")
elif arg.typ == "wjazd":
    stop = max(2, int(N * 0.7))
    klucz(logo, "rotation_euler", 1, rz + math.radians(75), 2)
    klucz(logo, "rotation_euler", stop, rz, 2)
    ustaw_interpolacje(logo, "BACK", "EASE_OUT")
    if kam:
        p1 = kam.location.copy()
        kam.location = p1 * 1.12
        kam.keyframe_insert("location", frame=1)
        kam.location = p1
        kam.keyframe_insert("location", frame=stop)
        ustaw_interpolacje(kam, "SINE", "EASE_OUT")
elif arg.typ == "obrot":
    klucz(logo, "rotation_euler", 1, rz, 2)
    klucz(logo, "rotation_euler", N + 1, rz + 2 * math.pi, 2)
    ustaw_interpolacje(logo, "LINEAR")

bpy.ops.render.render(animation=True)
print(f"animacja-logo: {N} klatek → {arg.wyjscie}*.png")
