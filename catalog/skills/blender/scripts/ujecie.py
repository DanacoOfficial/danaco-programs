# skill: blender
# danaco-id: danaco-id-0006
# program: blender
# plik: scripts/ujecie.py
#
# Ujęcie produktu z karty parametrów: bryła (puszka, pudełko, butelka z etykietą, model glb, logo z SVG),
# podłoże (cyklorama w barwie marki albo powierzchnia PBR z zasoby/3d/ambientcg), światło
# (trzypunktowe, twarde kierunkowe, okno), kamera z kadrem liczonym z obwiedni, głębia ostrości,
# Cycles na CPU z odszumianiem OIDN, opcjonalnie obrót 360° i zapis sceny .blend.
# Uruchamianie przez b8.sh:
#   bash b8.sh -P ujecie.py -- --bryla puszka --etykieta etykieta.png --swiatlo twarde --tlo "#e8542a" -o a.png
import argparse
import colorsys
import math
import os
import sys

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HDRI = "/danaco-nexus/danaco-programs/assets/media/blender/polyhaven-hdri-pelne"
PBR = "/danaco-nexus/danaco-programs/assets/3d/ambientcg"

ap = argparse.ArgumentParser(prog="ujecie")
ap.add_argument("--bryla", default="puszka", choices=["puszka", "pudelko", "butelka", "model", "logo"])
ap.add_argument("--model", help="plik glb, gltf, obj, stl dla --bryla model")
ap.add_argument("--logo", help="plik SVG dla --bryla logo")
ap.add_argument("--etykieta", help="PNG nadruku: puszka i butelka (obwód x wysokość), pudełko (front, 0,62:1)")
ap.add_argument("--wysokosc", type=float, help="rzeczywista wysokość w m (domyślnie z typu bryły)")
ap.add_argument("--material", default="aluminium", choices=["aluminium", "karton", "szklo", "zloto", "chrom", "satyna"],
                help="materiał korpusu bez nadruku lub logo")
ap.add_argument("--tlo", default="#d9d6d0", help="barwa cykloramy lub ściany (sRGB)")
ap.add_argument("--powierzchnia", help="katalog z ambientcg (np. WoodFloor040) jako blat zamiast cykloramy")
ap.add_argument("--kafel", type=float, default=0.8, help="rzeczywisty rozmiar kafla tekstury w m")
ap.add_argument("--swiatlo", default="trzypunktowe", choices=["trzypunktowe", "twarde", "okno"])
ap.add_argument("--klucz", type=float, default=1.0, help="mnożnik energii światła kluczowego")
ap.add_argument("--hdri", default="studio_small_08")
ap.add_argument("--hdri-energia", type=float, default=0.35)
ap.add_argument("--kat", type=float, default=25.0, help="azymut kamery w stopniach")
ap.add_argument("--elewacja", type=float, default=12.0)
ap.add_argument("--ogniskowa", type=float, default=85.0)
ap.add_argument("--przyslona", type=float, default=8.0, help="f-stop; 0 wyłącza głębię ostrości")
ap.add_argument("--margines", type=float, default=1.5, help="zapas kadru (1 = styk)")
ap.add_argument("--przesuniecie", type=float, default=0.0, help="przesunięcie produktu w kadrze: -0,3 w lewo, 0,3 w prawo")
ap.add_argument("--rozdzielczosc", default="640x800")
ap.add_argument("--probki", type=int, default=48)
ap.add_argument("--bez-odszumiania", action="store_true")
ap.add_argument("--obrot", type=int, default=0, help="liczba klatek obrotu 360°; 0 = jedno ujęcie")
ap.add_argument("--blend")
ap.add_argument("--tylko-scena", action="store_true", help="zapisz --blend i zakończ bez renderu")
ap.add_argument("-o", "--wyjscie", default="/dev/null")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])


def lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def material(nazwa, kolor, metal=0.0, rough=0.5, coat=0.0, ior=1.45):
    m = bpy.data.materials.new(nazwa)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*kolor, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["IOR"].default_value = ior
    return m


def materialy_korpusu():
    k = a.material
    if k == "aluminium":
        return material("aluminium", (0.91, 0.92, 0.93), 1.0, 0.28)
    if k == "karton":
        return material("karton", (0.50, 0.34, 0.19), 0.0, 0.85)
    if k == "zloto":
        return material("zloto", (0.95, 0.68, 0.30), 1.0, 0.22)
    if k == "chrom":
        return material("chrom", (0.95, 0.95, 0.96), 1.0, 0.06)
    if k == "satyna":
        return material("satyna", lin(a.tlo), 0.0, 0.4, coat=0.6)
    m = material("szklo", (0.9, 0.95, 0.9), 0.0, 0.0)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = 1.5
    return m


def materialu_z_obrazem(sciezka, rough=0.38, coat=0.5, walec=False):
    m = bpy.data.materials.new("nadruk")
    m.use_nodes = True
    n = m.node_tree.nodes
    b = n["Principled BSDF"]
    t = n.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.abspath(sciezka))
    t.extension = "EXTEND"
    t.interpolation = "Cubic"
    m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
    if walec:
        # Ścianka walca z prymitywu zajmuje w UV tylko górną połowę (v od 0,5 do 1): bez przeskalowania
        # nadruk jest ucięty i rozciągnięty dwukrotnie w pionie.
        uv = n.new("ShaderNodeTexCoord")
        mp = n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.0, 2.0, 1.0)
        mp.inputs["Location"].default_value = (0.0, -1.0, 0.0)
        m.node_tree.links.new(uv.outputs["UV"], mp.inputs["Vector"])
        m.node_tree.links.new(mp.outputs["Vector"], t.inputs["Vector"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.12
    return m


def gladko(o):
    for p in o.data.polygons:
        p.use_smooth = True


def fazuj(o, szer):
    md = o.modifiers.new("fazowanie", "BEVEL")
    md.width = szer
    md.segments = 3
    md.limit_method = "ANGLE"


def obwiednia(obiekty):
    bpy.context.view_layer.update()
    p = [o.matrix_world @ Vector(c) for o in obiekty for c in o.bound_box]
    return (Vector((min(v.x for v in p), min(v.y for v in p), min(v.z for v in p))),
            Vector((max(v.x for v in p), max(v.y for v in p), max(v.z for v in p))))


bryla = None
H = a.wysokosc
if a.bryla == "puszka":
    H = H or 0.122
    bpy.ops.mesh.primitive_cylinder_add(radius=0.033, depth=H, vertices=96, location=(0, 0, H / 2))
    bryla = bpy.context.object
    gladko(bryla)
    fazuj(bryla, 0.0016)
    bryla.data.materials.append(materialu_z_obrazem(a.etykieta, walec=True) if a.etykieta else materialy_korpusu())
    bryla.data.materials.append(material("pokrywa", (0.88, 0.89, 0.9), 1.0, 0.25))
    for p in bryla.data.polygons:
        p.material_index = 1 if abs(p.normal.z) > 0.9 else 0
    # Środek nadruku (u = 0,5) leży na osi -Y; obracam bryłę o azymut kamery, żeby środek patrzył w obiektyw.
    bryla.rotation_euler.z = math.radians(a.kat)
elif a.bryla == "butelka":
    H = H or 0.30
    r = 0.04 * H / 0.30
    z_dol, z_gora = r * 0.12, H * 0.58
    prof = [(0, 0), (r * 0.92, 0), (r, z_dol)]
    wys_etykiety = 0
    if a.etykieta:
        # Etykieta ma proporcję obrazu przy pełnym obwodzie i leży pośrodku walcowej części butelki.
        obraz = bpy.data.images.load(os.path.abspath(a.etykieta))
        wys_etykiety = min(2 * math.pi * r * obraz.size[1] / obraz.size[0], (z_gora - z_dol) * 0.95)
        srodek = (z_dol + z_gora) / 2
        z_et0, z_et1 = srodek - wys_etykiety / 2, srodek + wys_etykiety / 2
        prof += [(r, z_et0), (r, z_et1)]
    prof += [(r, z_gora), (r * 0.8, H * 0.7), (r * 0.36, H * 0.82), (r * 0.32, H * 0.97), (r * 0.36, H), (0, H)]
    me = bpy.data.meshes.new("butelka")
    bm = bmesh.new()
    uv_warstwa = bm.loops.layers.uv.new("UVMap")
    pierscienie = []
    for i in range(96):
        # Pierścień 48 leży na osi -Y (w stronę kamery), kąt rośnie w prawo patrząc od frontu: u = i / 96.
        kat = -math.pi / 2 + 2 * math.pi * (i - 48) / 96
        pierscienie.append([bm.verts.new((rr * math.cos(kat), rr * math.sin(kat), z)) for rr, z in prof[1:-1]])
    for i in range(96):
        s, d = pierscienie[i], pierscienie[(i + 1) % 96]
        for j in range(len(s) - 1):
            f = bm.faces.new((s[j], d[j], d[j + 1], s[j + 1]))
            if a.etykieta and abs(prof[j + 1][0] - r) < 1e-9 and z_et0 - 1e-9 <= prof[j + 1][1] < z_et1 - 1e-9:
                f.material_index = 1
                v0, v1 = (prof[j + 1][1] - z_et0) / wys_etykiety, (prof[j + 2][1] - z_et0) / wys_etykiety
                for petla, (u, v) in zip(f.loops, ((i / 96, v0), ((i + 1) / 96, v0), ((i + 1) / 96, v1), (i / 96, v1))):
                    petla[uv_warstwa].uv = (u, v)
        bm.faces.new((s[-1], d[-1], bm.verts.new((0, 0, H))))
        bm.faces.new((d[0], s[0], bm.verts.new((0, 0, 0))))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    bryla = bpy.data.objects.new("butelka", me)
    sc.collection.objects.link(bryla)
    bpy.context.view_layer.objects.active = bryla
    gladko(bryla)
    bryla.data.materials.append(materialy_korpusu())
    if a.etykieta:
        bryla.data.materials.append(materialu_z_obrazem(a.etykieta))
        bryla.rotation_euler.z = math.radians(a.kat)
elif a.bryla == "pudelko":
    H = H or 0.16
    szer, gl = H * 0.62, H * 0.28
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, H / 2))
    bryla = bpy.context.object
    bryla.scale = (szer, gl, H)
    bpy.ops.object.transform_apply(scale=True)
    # Sześcian z prymitywu ma rozkład UV w kształcie krzyża (front dostaje wycinek 0,25 x 0,25 obrazu), a reset UV
    # obraca ścianki dowolnie. UV liczę więc z położenia wierzchołków: u po szerokości, v po wysokości.
    uv = bryla.data.uv_layers.active.data
    for p in bryla.data.polygons:
        for i in p.loop_indices:
            co = bryla.data.vertices[bryla.data.loops[i].vertex_index].co
            uv[i].uv = (co.x / szer + 0.5, co.z / H)
    fazuj(bryla, 0.0012)
    bryla.data.materials.append(materialu_z_obrazem(a.etykieta, 0.62, 0.0) if a.etykieta else materialy_korpusu())
    if a.etykieta:
        # Nadruk tylko na froncie (ścianka -Y, w stronę kamery); pozostałe ścianki w materiale korpusu.
        bryla.data.materials.append(materialy_korpusu())
        for p in bryla.data.polygons:
            p.material_index = 0 if p.normal.y < -0.9 else 1
elif a.bryla == "model":
    przed = set(bpy.data.objects)
    ext = os.path.splitext(a.model)[1].lower()
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=os.path.abspath(a.model))
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=os.path.abspath(a.model))
    elif ext == ".stl":
        bpy.ops.wm.stl_import(filepath=os.path.abspath(a.model))
    else:
        sys.exit(f"ujecie: nieobsługiwany format {ext}")
    nowe = [o for o in bpy.data.objects if o not in przed]
    for o in nowe:
        if o.type in ("CAMERA", "LIGHT"):
            bpy.data.objects.remove(o, do_unlink=True)
    bryla = bpy.data.objects.new("model", None)
    sc.collection.objects.link(bryla)
    for o in [o for o in bpy.data.objects if o not in przed and o is not bryla]:
        if o.parent is None:
            o.parent = bryla
else:
    if not a.logo:
        sys.exit("ujecie: --bryla logo wymaga --logo plik.svg")
    przed = set(bpy.data.objects)
    bpy.ops.import_curve.svg(filepath=os.path.abspath(a.logo))
    krzywe = [o for o in bpy.data.objects if o not in przed and o.type == "CURVE"]
    for o in krzywe:
        o.data.dimensions = "2D"
        o.data.fill_mode = "BOTH"
    # Głębokość wyciągnięcia wynika z rozmiaru znaku: skala importu SVG zależy od pliku, więc stała liczba
    # daje albo płytki płat, albo długi pręt.
    mn_k, mx_k = obwiednia(krzywe)
    bok = max(mx_k.x - mn_k.x, mx_k.y - mn_k.y)
    for o in krzywe:
        o.data.extrude = 0.09 * bok
        o.data.bevel_depth = 0.012 * bok
        o.data.bevel_resolution = 3
    bpy.ops.object.select_all(action="DESELECT")
    for o in krzywe:
        o.select_set(True)
    bpy.context.view_layer.objects.active = krzywe[0]
    bpy.ops.object.join()
    bryla = bpy.context.object
    bpy.ops.object.convert(target="MESH")
    bryla = bpy.context.object
    bryla.rotation_euler = (math.pi / 2, 0, 0)
    bpy.ops.object.transform_apply(rotation=True)
    bryla.data.materials.clear()
    bryla.data.materials.append(materialy_korpusu())
    gladko(bryla)


def siatki_bryly():
    wsz = [bryla] + list(bryla.children_recursive)
    return [o for o in wsz if o.type in ("MESH", "CURVE")]


if a.bryla in ("model", "logo"):
    mn, mx = obwiednia(siatki_bryly())
    cel_h = a.wysokosc or (0.12 if a.bryla == "model" else 0.08)
    s = cel_h / max(mx.z - mn.z, 1e-9)
    if a.bryla == "logo":
        bryla.scale = (s, s, s)
        bpy.context.view_layer.update()
        bpy.ops.object.transform_apply(scale=True)
    else:
        bryla.scale = (s, s, s)
    mn, mx = obwiednia(siatki_bryly())
    bryla.location = (-(mn.x + mx.x) / 2 + bryla.location.x, -(mn.y + mx.y) / 2 + bryla.location.y,
                      -mn.z + bryla.location.z)

# Korzeń obrotu: zespół produktu obraca się wokół osi pionowej, światła i kamera stoją.
os_obrotu = bpy.data.objects.new("os-obrotu", None)
sc.collection.objects.link(os_obrotu)
bryla.parent = os_obrotu
bpy.context.view_layer.update()
mn, mx = obwiednia(siatki_bryly())
os_obrotu.location = (-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z)
mn, mx = obwiednia(siatki_bryly())
Hh = mx.z - mn.z
R = max(mx.x - mn.x, mx.y - mn.y, Hh)
cel = Vector((0, 0, Hh * 0.5))
print(f"ujecie: wymiary {mx.x - mn.x:.3f} x {mx.y - mn.y:.3f} x {Hh:.3f} m")

# Świat: HDRI daje odbicia, nie prowadzi światła.
w = bpy.data.worlds.new("swiat")
sc.world = w
w.use_nodes = True
nt = w.node_tree
bg = nt.nodes["Background"]
plik = os.path.join(HDRI, a.hdri if a.hdri.endswith(".hdr") else a.hdri + "_2k.hdr")
if os.path.exists(plik):
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(plik)
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
else:
    bg.inputs["Color"].default_value = (0.5, 0.5, 0.5, 1)
bg.inputs["Strength"].default_value = a.hdri_energia

# Podłoże: cyklorama w barwie marki albo blat z tekstury PBR plus neutralna ściana.
if a.powierzchnia:
    kat = os.path.join(PBR, a.powierzchnia)
    pref = os.path.join(kat, a.powierzchnia + "_1K-JPG_")
    for sufiks in ("Color", "Roughness", "NormalGL"):
        if not os.path.exists(pref + sufiks + ".jpg"):
            sys.exit(f"ujecie: brak {pref}{sufiks}.jpg")
    bpy.ops.mesh.primitive_plane_add(size=R * 30)
    podloga = bpy.context.object
    m = bpy.data.materials.new("blat")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    wsp = n.new("ShaderNodeTexCoord")
    map_ = n.new("ShaderNodeMapping")
    map_.inputs["Scale"].default_value = (1 / a.kafel,) * 3
    l.new(wsp.outputs["Object"], map_.inputs["Vector"])

    def tekstura(sufiks, kolorowa):
        t = n.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(pref + sufiks + ".jpg")
        t.image.colorspace_settings.name = "sRGB" if kolorowa else "Non-Color"
        l.new(map_.outputs["Vector"], t.inputs["Vector"])
        return t

    l.new(tekstura("Color", True).outputs["Color"], b.inputs["Base Color"])
    l.new(tekstura("Roughness", False).outputs["Color"], b.inputs["Roughness"])
    nm = n.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = 0.7
    l.new(tekstura("NormalGL", False).outputs["Color"], nm.inputs["Color"])
    l.new(nm.outputs["Normal"], b.inputs["Normal"])
    podloga.data.materials.append(m)
    bpy.ops.mesh.primitive_plane_add(size=R * 30, location=(0, R * 6, 0), rotation=(math.pi / 2, 0, 0))
    sciana = bpy.context.object
    sciana.location.z = R * 15
    sciana.data.materials.append(material("sciana", lin(a.tlo), 0.0, 0.9))
else:
    y0, r = R * 1.2, R * 1.5
    prof = [(-R * 10, 0.0), (y0, 0.0)] + [(y0 + r * math.sin(math.radians(90 * i / 24)),
                                             r - r * math.cos(math.radians(90 * i / 24))) for i in range(1, 25)]
    prof.append((y0 + r, R * 8))
    me = bpy.data.meshes.new("cyklorama")
    bm = bmesh.new()
    Lw = [bm.verts.new((-R * 10, y, z)) for y, z in prof]
    Pw = [bm.verts.new((R * 10, y, z)) for y, z in prof]
    for i in range(len(prof) - 1):
        bm.faces.new((Lw[i], Pw[i], Pw[i + 1], Lw[i + 1]))
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    cyk = bpy.data.objects.new("cyklorama", me)
    sc.collection.objects.link(cyk)
    me.materials.append(material("cyklorama", lin(a.tlo), 0.0, 0.6))


def area(nazwa, energia, poz, rozm, kolor=(1, 0.98, 0.95)):
    d = bpy.data.lights.new(nazwa, "AREA")
    d.shape = "RECTANGLE"
    d.size, d.size_y = rozm
    d.energy = energia
    d.color = kolor
    o = bpy.data.objects.new(nazwa, d)
    sc.collection.objects.link(o)
    o.location = poz
    o.rotation_euler = (cel - Vector(poz)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    return o


def slonce(nazwa, energia, poz, kat_tarczy):
    d = bpy.data.lights.new(nazwa, "SUN")
    d.energy = energia
    d.angle = math.radians(kat_tarczy)
    d.color = (1.0, 0.95, 0.88)
    o = bpy.data.objects.new(nazwa, d)
    sc.collection.objects.link(o)
    o.location = poz
    o.rotation_euler = (cel - Vector(poz)).to_track_quat("-Z", "Y").to_euler()
    return o


E = 200 * R * R
if a.swiatlo == "trzypunktowe":
    # Klucz miękki (duże źródło), wypełnienie 25% klucza, kontra rysująca krawędź.
    area("klucz", E * a.klucz, (-1.6 * R, -1.6 * R, 1.9 * R), (1.2 * R, 1.6 * R))
    area("wypelnienie", E * 0.25, (2.0 * R, -1.2 * R, 0.7 * R), (1.6 * R, 1.6 * R), (0.95, 0.97, 1.0))
    area("kontra", E * 0.9, (0.8 * R, 1.8 * R, 1.6 * R), (0.3 * R, 2.0 * R))
elif a.swiatlo == "twarde":
    # Małe źródło daje ostry cień kierunkowy; wypełnienie prawie zgaszone, żeby cień został czarny.
    slonce("klucz", 4.0 * a.klucz, (-2.5 * R, -1.5 * R, 2.2 * R), 1.2)
    area("wypelnienie", E * 0.06, (2.0 * R, -1.2 * R, 0.7 * R), (1.6 * R, 1.6 * R), (0.95, 0.97, 1.0))
    area("kontra", E * 0.5, (0.8 * R, 1.8 * R, 1.6 * R), (0.3 * R, 2.0 * R))
else:
    # Okno: słońce przez szprosy daje pasy światła i cienia na blacie.
    slonce("klucz", 3.2 * a.klucz, (-2.4 * R, -0.6 * R, 1.8 * R), 2.5)
    kierunek = (cel - Vector((-2.4 * R, -0.6 * R, 1.8 * R))).normalized()
    pos = Vector((-2.4 * R, -0.6 * R, 1.8 * R)) + kierunek * 1.2 * R
    for i in range(-3, 4):
        bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
        sz = bpy.context.object
        sz.scale = (0.05 * R, 0.05 * R, 4 * R)
        sz.rotation_euler = (cel - pos).to_track_quat("-Z", "Y").to_euler()
        sz.location = pos + Vector((0, 0, 0)) + sz.matrix_world.to_3x3() @ Vector((i * 0.45 * R, 0, 0))
        sz.visible_camera = False
        sz.visible_glossy = False
    area("wypelnienie", E * 0.22, (2.0 * R, -1.2 * R, 0.9 * R), (2.0 * R, 2.0 * R), (0.9, 0.95, 1.0))

W, Hp = (int(x) for x in a.rozdzielczosc.lower().split("x"))
sc.render.resolution_x, sc.render.resolution_y = W, Hp
cd = bpy.data.cameras.new("kamera")
cd.lens = a.ogniskowa
cd.sensor_width = 36
cd.clip_start = R * 0.01
kam = bpy.data.objects.new("kamera", cd)
sc.collection.objects.link(kam)
sc.camera = kam
az, el = math.radians(a.kat), math.radians(a.elewacja)
kier = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
rogi = [o.matrix_world @ Vector(c) for o in siatki_bryly() for c in o.bound_box]
dyst = R * 4
for _ in range(14):
    kam.location = cel + kier * dyst
    kam.rotation_euler = (cel - kam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    pts = [world_to_camera_view(sc, kam, v) for v in rogi]
    czyn = max(max(q.x for q in pts) - min(q.x for q in pts), max(q.y for q in pts) - min(q.y for q in pts)) * a.margines
    if abs(czyn - 1) < 0.003:
        break
    dyst *= czyn
cd.shift_x = -a.przesuniecie
if a.przyslona > 0:
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = a.przyslona
    cd.dof.focus_distance = (cel - kam.location).length
print(f"ujecie: kamera {dyst:.2f} m, {a.ogniskowa:.0f} mm, f/{a.przyslona}, światło {a.swiatlo}")

sc.render.engine = "CYCLES"
c = sc.cycles
c.device = "CPU"
c.samples = a.probki
c.use_adaptive_sampling = True
c.adaptive_threshold = 0.01
c.use_denoising = not a.bez_odszumiania
c.denoiser = "OPENIMAGEDENOISE"
c.max_bounces = 10
c.glossy_bounces = 6
c.transmission_bounces = 10
c.caustics_reflective = c.caustics_refractive = False
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = os.path.abspath(a.wyjscie)
if a.obrot:
    sc.frame_start, sc.frame_end = 1, a.obrot
    os_obrotu.rotation_euler.z = 0
    os_obrotu.keyframe_insert("rotation_euler", index=2, frame=1)
    os_obrotu.rotation_euler.z = 2 * math.pi
    os_obrotu.keyframe_insert("rotation_euler", index=2, frame=a.obrot + 1)
    akcja = os_obrotu.animation_data.action
    krzywe = list(getattr(akcja, "fcurves", []) or [])
    if not krzywe:
        for war in akcja.layers:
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
if a.tylko_scena:
    sys.exit(0)
bpy.ops.render.render(animation=bool(a.obrot), write_still=not a.obrot)
print("ujecie: zapisano", sc.render.filepath)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `blender` · danaco-id-0006 · plik `scripts/ujecie.py`
