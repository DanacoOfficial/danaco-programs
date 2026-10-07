# skill: blender
# danaco-id: danaco-id-0006
# program: blender
# plik: scripts/studio-produkt.py
#
# studio-produkt.py – packshot produktu z modelu 3D (glb/gltf/obj/stl/fbx/ply) w studiu: cyklorama,
# oświetlenie trójpunktowe (klucz, wypełnienie, kontra), HDRI do odbić, kamera z automatycznym
# kadrem i głębią ostrości, opcjonalnie przezroczyste tło z cieniem albo obrót 360° (turntable).
#
# Uruchamianie (przez scripts/b8.sh – 8 wątków, nice, timeout):
#   bash b8.sh -P studio-produkt.py -- --model butelka.glb --wysokosc 0.26 -o packshot.png
#   bash b8.sh -P studio-produkt.py -- --model zegarek.glb --tlo "#e9e4dc" --kat 30 --elewacja 18 \
#        --rozdzielczosc 2000x2000 --probki 128 -o zegarek.png
#   bash b8.sh -P studio-produkt.py -- --model but.glb --obrot 72 --rozdzielczosc 960x960 --probki 24 -o kl/k_
#   bash b8.sh -P studio-produkt.py -- --model x.glb --przezroczyste -o x-alfa.png      (cień w alfie)
#
# Skala ma znaczenie: --wysokosc to RZECZYWISTA wysokość produktu w metrach (butelka 0,26; zegarek
# 0,045; but 0,12). Od niej zależą odległość kamery, głębia ostrości, wielkość świateł i miękkość cieni.
import argparse
import math
import os
import sys

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HDRI_KAT = "/danaco/programy/zasoby/media/blender/polyhaven-hdri-pelne"

ap = argparse.ArgumentParser(prog="studio-produkt")
ap.add_argument("--model", required=True)
ap.add_argument("--wysokosc", type=float, default=None, help="rzeczywista wysokość w m (domyślnie: jak w pliku)")
ap.add_argument("-o", "--wyjscie", required=True)
ap.add_argument("--tlo", default="#d9d6d0", help="barwa cykloramy (sRGB)")
ap.add_argument("--hdri", default="studio_small_08", help="nazwa z polyhaven-hdri-pelne (bez _2k.hdr)")
ap.add_argument("--hdri-moc", type=float, default=0.4)
ap.add_argument("--kat", type=float, default=25.0, help="azymut kamery w stopniach (0 = na wprost)")
ap.add_argument("--elewacja", type=float, default=12.0, help="wysokość kamery w stopniach nad horyzontem")
ap.add_argument("--ogniskowa", type=float, default=85.0)
ap.add_argument("--przyslona", type=float, default=8.0, help="f-stop; 0 = bez głębi ostrości")
ap.add_argument("--margines", type=float, default=1.35, help="zapas kadru (1 = styk)")
ap.add_argument("--rozdzielczosc", default="1600x1600")
ap.add_argument("--probki", type=int, default=128)
ap.add_argument("--klucz", type=float, default=1.0, help="mnożnik mocy światła kluczowego")
ap.add_argument("--przezroczyste", action="store_true", help="PNG RGBA: bez cykloramy, cień na shadow catcherze")
ap.add_argument("--obrot", type=int, default=0, help="liczba klatek obrotu 360° (turntable); 0 = jedno ujęcie")
ap.add_argument("--blend", help="zapisz scenę .blend")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])


def lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# --- import -----------------------------------------------------------------------------------
przed = set(bpy.data.objects)
ext = os.path.splitext(a.model)[1].lower()
if ext in (".glb", ".gltf"):
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(a.model))
elif ext == ".obj":
    bpy.ops.wm.obj_import(filepath=os.path.abspath(a.model))
elif ext == ".stl":
    bpy.ops.wm.stl_import(filepath=os.path.abspath(a.model))
elif ext == ".ply":
    bpy.ops.wm.ply_import(filepath=os.path.abspath(a.model))
elif ext == ".fbx":
    bpy.ops.import_scene.fbx(filepath=os.path.abspath(a.model))
else:
    sys.exit(f"studio-produkt: nieobsługiwany format {ext}")
nowe = [o for o in bpy.data.objects if o not in przed]
for o in nowe:   # kamery i światła z pliku modelu psują studio
    if o.type in ("CAMERA", "LIGHT"):
        bpy.data.objects.remove(o, do_unlink=True)
nowe = [o for o in bpy.data.objects if o not in przed]
siatki = [o for o in nowe if o.type == "MESH"]
if not siatki:
    sys.exit("studio-produkt: model nie zawiera siatek")

produkt = bpy.data.objects.new("produkt", None)
sc.collection.objects.link(produkt)
for o in nowe:
    if o.parent is None:
        o.parent = produkt
bpy.context.view_layer.update()


def obwiednia(obiekty):
    bpy.context.view_layer.update()
    p = [o.matrix_world @ Vector(c) for o in obiekty for c in o.bound_box]
    return (Vector((min(v.x for v in p), min(v.y for v in p), min(v.z for v in p))),
            Vector((max(v.x for v in p), max(v.y for v in p), max(v.z for v in p))))


mn, mx = obwiednia(siatki)
if a.wysokosc:
    s = a.wysokosc / max(mx.z - mn.z, 1e-9)
    produkt.scale = (s, s, s)
mn, mx = obwiednia(siatki)
produkt.location = (-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z)   # stoi na z = 0, środek w osi
mn, mx = obwiednia(siatki)
H = mx.z - mn.z
R = max(mx.x - mn.x, mx.y - mn.y, H)            # skala sceny
cel = Vector((0, 0, H * 0.5))
print(f"studio-produkt: wymiary {mx.x - mn.x:.3f} × {mx.y - mn.y:.3f} × {H:.3f} m")

# --- otoczenie --------------------------------------------------------------------------------
w = bpy.data.worlds.new("swiat")
sc.world = w
w.use_nodes = True
nt = w.node_tree
bg = nt.nodes["Background"]
plik_hdri = os.path.join(HDRI_KAT, a.hdri if a.hdri.endswith(".hdr") else a.hdri + "_2k.hdr")
if os.path.exists(plik_hdri):
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(plik_hdri)
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
else:
    print(f"studio-produkt: brak HDRI {plik_hdri} – jednolite otoczenie")
    bg.inputs["Color"].default_value = (0.5, 0.5, 0.5, 1)
bg.inputs["Strength"].default_value = a.hdri_moc

if a.przezroczyste:
    bpy.ops.mesh.primitive_plane_add(size=R * 20)
    podl = bpy.context.object
    podl.is_shadow_catcher = True
    sc.render.film_transparent = True
else:
    # cyklorama: podłoga przechodząca łukiem w ścianę (brak linii horyzontu)
    y0, r = R * 1.2, R * 1.5
    prof = [(-R * 10, 0.0), (y0, 0.0)] + [(y0 + r * math.sin(math.radians(90 * i / 24)),
                                             r - r * math.cos(math.radians(90 * i / 24))) for i in range(1, 25)]
    prof.append((y0 + r, R * 8))
    me = bpy.data.meshes.new("cyklorama")
    bm = bmesh.new()
    L = [bm.verts.new((-R * 10, y, z)) for y, z in prof]
    P = [bm.verts.new((R * 10, y, z)) for y, z in prof]
    for i in range(len(prof) - 1):
        bm.faces.new((L[i], P[i], P[i + 1], L[i + 1]))
    bm.to_mesh(me)
    bm.free()
    for f in me.polygons:
        f.use_smooth = True
    cyk = bpy.data.objects.new("cyklorama", me)
    sc.collection.objects.link(cyk)
    m = bpy.data.materials.new("cyklorama")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin(a.tlo), 1)
    b.inputs["Roughness"].default_value = 0.55
    me.materials.append(m)


# --- światła: moc ∝ R² (odległość), rozmiar ∝ R (miękkość cieni); STUDIO_E=200 dobrane pomiarem:
#     900 → tło 240/255 i 37% pikseli przepalonych, 400 → 0,40%, 200 → tło 209 (#d9d6d0 = 217), 0,16%
def area(nazwa, moc, poz, rozm, kolor=(1, 0.98, 0.95)):
    d = bpy.data.lights.new(nazwa, "AREA")
    d.shape = "RECTANGLE"
    d.size, d.size_y = rozm
    d.energy = moc
    d.color = kolor
    o = bpy.data.objects.new(nazwa, d)
    sc.collection.objects.link(o)
    o.location = poz
    o.rotation_euler = (cel - Vector(poz)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    return o


E = float(os.environ.get("STUDIO_E", "200")) * R * R   # moc bazowa (W na m² skali sceny)
area("klucz", E * a.klucz, (-1.6 * R, -1.6 * R, 1.9 * R), (1.2 * R, 1.6 * R))
area("wypelnienie", E * 0.25, (2.0 * R, -1.2 * R, 0.7 * R), (1.6 * R, 1.6 * R), (0.95, 0.97, 1.0))
area("kontra", E * 0.9, (0.8 * R, 1.8 * R, 1.6 * R), (0.3 * R, 2.0 * R))   # pasek z tyłu: obrys krawędzi

# --- kamera z kadrem liczonym z rzutu narożników -------------------------------------------------
W, Hh = (int(x) for x in a.rozdzielczosc.lower().split("x"))
sc.render.resolution_x, sc.render.resolution_y = W, Hh
cd = bpy.data.cameras.new("kamera")
cd.lens = a.ogniskowa
cd.sensor_width = 36
cd.clip_start = R * 0.01
kam = bpy.data.objects.new("kamera", cd)
sc.collection.objects.link(kam)
sc.camera = kam
az, el = math.radians(a.kat), math.radians(a.elewacja)
kier = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
rogi = [o.matrix_world @ Vector(c) for o in siatki for c in o.bound_box]
dyst = R * 4
for _ in range(12):
    kam.location = cel + kier * dyst
    kam.rotation_euler = (cel - kam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    p = [world_to_camera_view(sc, kam, v) for v in rogi]
    czyn = max(max(q.x for q in p) - min(q.x for q in p), max(q.y for q in p) - min(q.y for q in p)) * a.margines
    if abs(czyn - 1) < 0.003:
        break
    dyst *= czyn
if a.przyslona > 0:
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = a.przyslona
    cd.dof.focus_distance = (cel - kam.location).length
print(f"studio-produkt: kamera {dyst:.2f} m od środka, {a.ogniskowa:.0f} mm, f/{a.przyslona}")

# --- render -------------------------------------------------------------------------------------
sc.render.engine = "CYCLES"
c = sc.cycles
c.device = "CPU"
c.samples = a.probki
c.use_adaptive_sampling = True
c.adaptive_threshold = 0.01
c.use_denoising = True
c.max_bounces = 12
c.glossy_bounces = 8
c.transmission_bounces = 12
c.caustics_reflective = c.caustics_refractive = False
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA" if a.przezroczyste else "RGB"
sc.render.filepath = os.path.abspath(a.wyjscie)
if a.obrot:
    sc.frame_start, sc.frame_end = 1, a.obrot
    produkt.rotation_euler.z = 0
    produkt.keyframe_insert("rotation_euler", index=2, frame=1)
    produkt.rotation_euler.z = 2 * math.pi
    produkt.keyframe_insert("rotation_euler", index=2, frame=a.obrot + 1)   # klatka N+1 = 360° → pętla bez dubla
    act = produkt.animation_data.action
    krzywe = list(getattr(act, "fcurves", []) or [])
    if not krzywe:
        for war in getattr(act, "layers", []):
            for pas in war.strips:
                for kb in pas.channelbags:
                    krzywe += list(kb.fcurves)
    for fc in krzywe:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    c.seed = 0
    c.use_animated_seed = False
if a.blend:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend))
if a.obrot:
    bpy.ops.render.render(animation=True)
else:
    bpy.ops.render.render(write_still=True)
print("studio-produkt: zapisano", sc.render.filepath)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `blender` · danaco-id-0006 · plik `scripts/studio-produkt.py`
