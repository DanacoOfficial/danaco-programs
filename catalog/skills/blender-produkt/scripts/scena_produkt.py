# skill: blender-produkt
# danaco-id: danaco-id-0008
# program: blender-produkt
# plik: scripts/scena_produkt.py
"""Packshot produktu: butelka-wzorzec (albo model GLB/OBJ), tło z łukiem lub łapacz cieni, 3 światła powierzchniowe.
Użycie: blender-produkt -b --factory-startup --python scena_produkt.py -- WYJSCIE.png [--model plik.glb]
        [--probki 64] [--odszum 1] [--widok Standard|AgX|"Khronos PBR Neutral"] [--ekspozycja 0]
        [--tlo luk|przezroczyste] [--rozdz 1024] [--ogniskowa 85] [--odleglosc 6.0] [--watki 8]
Sprawdzone 02.10.2026 (Blender 5.2.1)."""
import bpy, sys, time, argparse, os
a = argparse.ArgumentParser()
a.add_argument("wyjscie"); a.add_argument("--model"); a.add_argument("--probki", type=int, default=64)
a.add_argument("--odszum", type=int, default=1); a.add_argument("--widok", default="Standard")
a.add_argument("--ekspozycja", type=float, default=0.0); a.add_argument("--tlo", default="luk")
a.add_argument("--rozdz", type=int, default=1024); a.add_argument("--ogniskowa", type=float, default=85)
a.add_argument("--watki", type=int, default=8); a.add_argument("--odleglosc", type=float, default=6.0)
o = a.parse_args(sys.argv[sys.argv.index("--") + 1:])
sc = bpy.context.scene
for ob in list(bpy.data.objects): bpy.data.objects.remove(ob)

if o.model:                                   # model klienta: import, posadzenie na podłodze, skala do ~1,4 m wysokości
    ext = os.path.splitext(o.model)[1].lower()
    {".glb": bpy.ops.import_scene.gltf, ".gltf": bpy.ops.import_scene.gltf,
     ".obj": bpy.ops.wm.obj_import, ".stl": bpy.ops.wm.stl_import}[ext](filepath=o.model)
    obs = [x for x in bpy.context.selected_objects if x.type == 'MESH']
    bpy.ops.object.empty_add(location=(0, 0, 0)); cel = bpy.context.object; cel.name = "produkt"
    for x in obs: x.parent = cel
    bpy.context.view_layer.update()
    pts = [x.matrix_world @ v.co for x in obs for v in x.data.vertices]
    zmin = min(p.z for p in pts); h = max(p.z for p in pts) - zmin
    s = 1.4 / h; cel.scale = (s, s, s); cel.location.z = -zmin * s
    bpy.context.view_layer.update()
    cel_sw = bpy.data.objects.new("cel", None); cel_sw.location = (0, 0, 0.7); sc.collection.objects.link(cel_sw)
else:                                         # wzorzec: butelka w kolorze marki + metalowa nakrętka
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.35, depth=1.2, location=(0, 0, 0.6))
    b = bpy.context.object; bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new("marka"); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (0.768, 0.0, 0.0065, 1)   # #E30613 w przestrzeni liniowej
    p.inputs["Roughness"].default_value = 0.25; b.data.materials.append(m)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.15, depth=0.25, location=(0, 0, 1.32))
    n = bpy.context.object; mn = bpy.data.materials.new("metal"); mn.use_nodes = True
    q = mn.node_tree.nodes["Principled BSDF"]; q.inputs["Metallic"].default_value = 1
    q.inputs["Roughness"].default_value = 0.3; n.data.materials.append(mn)
    pr = bpy.data.objects.new("produkt", None); sc.collection.objects.link(pr)
    b.parent = pr; n.parent = pr              # obracaj "produkt" (turntable), nie kamerę
    cel_sw = bpy.data.objects.new("cel", None); cel_sw.location = (0, 0, 0.7); sc.collection.objects.link(cel_sw)

if o.tlo == "luk":                            # tło bez horyzontu: podłoga + ściana połączone łukiem (bevel)
    me = bpy.data.meshes.new("tlo")
    me.from_pydata([(-6, -6, 0), (6, -6, 0), (6, 3, 0), (-6, 3, 0), (6, 3, 6), (-6, 3, 6)], [], [(0, 1, 2, 3), (3, 2, 4, 5)])
    tlo = bpy.data.objects.new("tlo", me); sc.collection.objects.link(tlo)
    bv = tlo.modifiers.new("luk", 'BEVEL'); bv.width = 2.0; bv.segments = 24; bv.limit_method = 'ANGLE'
    for f in me.polygons: f.use_smooth = True
    mt = bpy.data.materials.new("tlo"); mt.use_nodes = True
    mt.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.8, 0.8, 0.8, 1)
    me.materials.append(mt)
else:                                         # przezroczyste tło + łapacz cieni (cień zostaje w alfie)
    bpy.ops.mesh.primitive_plane_add(size=12); bpy.context.object.is_shadow_catcher = True
    sc.render.film_transparent = True

def swiatlo(nazwa, poz, moc, rozmiar):
    l = bpy.data.lights.new(nazwa, 'AREA'); l.energy = moc; l.size = rozmiar
    ob = bpy.data.objects.new(nazwa, l); ob.location = poz; sc.collection.objects.link(ob)
    ob.constraints.new('TRACK_TO').target = cel_sw
swiatlo("klucz", (-2.5, -2.5, 3), 400, 1.5)        # 45° z lewej, z góry; duże = miękki cień
swiatlo("wypelnienie", (3, -2, 1.5), 100, 2.5)     # 1/4 mocy klucza: proporcja 4:1 (ok. 2 EV)
swiatlo("kontra", (1.5, 3, 3), 300, 1.0)           # zza produktu: odcina krawędź od tła

cam = bpy.data.cameras.new("kamera"); cam.lens = o.ogniskowa
co = bpy.data.objects.new("kamera", cam); co.location = (0, -o.odleglosc, 1.3)
sc.collection.objects.link(co); co.constraints.new('TRACK_TO').target = cel_sw; sc.camera = co

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = o.probki
sc.cycles.use_denoising = bool(o.odszum); sc.cycles.use_adaptive_sampling = False
sc.render.threads_mode = 'FIXED'; sc.render.threads = o.watki
sc.render.resolution_x = sc.render.resolution_y = o.rozdz
sc.view_settings.view_transform = o.widok; sc.view_settings.exposure = o.ekspozycja
sc.render.filepath = os.path.abspath(o.wyjscie)    # ścieżka względna bez pliku .blend kończy się błędem zapisu
t0 = time.time(); bpy.ops.render.render(write_still=True)
print("RENDER_S", round(time.time() - t0, 1), sc.render.filepath)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `blender-produkt` · danaco-id-0008 · plik `scripts/scena_produkt.py`
