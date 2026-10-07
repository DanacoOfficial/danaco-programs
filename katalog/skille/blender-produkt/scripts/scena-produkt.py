# skill: blender-produkt
# danaco-id: danaco-id-0008
# program: blender-produkt
# plik: scripts/scena-produkt.py
"""Packshot produktu: butelka-wzorzec albo model GLB, OBJ lub STL, tło z łukiem albo przezroczyste, trzy światła.

Użycie:
  blender-produkt -b --factory-startup --python scena-produkt.py -- WYJSCIE.png [opcje]

Opcje: --model plik  --probki 64  --odszum 1  --widok Standard  --ekspozycja -1  --tlo luk|przezroczyste
       --rozdz 1024  --ogniskowa 85  --odleglosc 6.0  --watki 8  --klatki 0
Przy --klatki N skrypt renderuje N klatek obrotu produktu o 360 stopni do plików WYJSCIE-0001.png itd.
"""
import argparse
import os
import sys
import time

import bpy

WYSOKOSC_PRODUKTU_M = 1.4
ROZSZERZENIA_MODELI = {
    ".glb": bpy.ops.import_scene.gltf,
    ".gltf": bpy.ops.import_scene.gltf,
    ".obj": bpy.ops.wm.obj_import,
    ".stl": bpy.ops.wm.stl_import,
}


def wczytaj_argumenty():
    parser = argparse.ArgumentParser()
    parser.add_argument("wyjscie")
    parser.add_argument("--model")
    parser.add_argument("--probki", type=int, default=64)
    parser.add_argument("--odszum", type=int, default=1)
    parser.add_argument("--widok", default="Standard")
    parser.add_argument("--ekspozycja", type=float, default=-1.0)
    parser.add_argument("--tlo", choices=("luk", "przezroczyste"), default="luk")
    parser.add_argument("--rozdz", type=int, default=1024)
    parser.add_argument("--ogniskowa", type=float, default=85)
    parser.add_argument("--watki", type=int, default=8)
    parser.add_argument("--odleglosc", type=float, default=6.0)
    parser.add_argument("--klatki", type=int, default=0)
    return parser.parse_args(sys.argv[sys.argv.index("--") + 1:])


def utworz_material(nazwa, kolor_liniowy=None, metaliczny=0.0, chropowatosc=0.5):
    material = bpy.data.materials.new(nazwa)
    material.use_nodes = True
    bsdf = material.node_tree.nodes["Principled BSDF"]
    if kolor_liniowy:
        bsdf.inputs["Base Color"].default_value = kolor_liniowy
    bsdf.inputs["Metallic"].default_value = metaliczny
    bsdf.inputs["Roughness"].default_value = chropowatosc
    return material


def dodaj_model(sciezka, scena):
    rozszerzenie = os.path.splitext(sciezka)[1].lower()
    importer = ROZSZERZENIA_MODELI.get(rozszerzenie)
    if importer is None:
        sys.exit(f"Nieobsługiwany format modelu: {rozszerzenie}. Dozwolone: {', '.join(ROZSZERZENIA_MODELI)}")
    importer(filepath=os.path.abspath(sciezka))
    siatki = [o for o in bpy.context.selected_objects if o.type == "MESH"]
    if not siatki:
        sys.exit("Plik modelu nie zawiera żadnej siatki.")
    produkt = bpy.data.objects.new("produkt", None)
    scena.collection.objects.link(produkt)
    for siatka in siatki:
        siatka.parent = produkt
    bpy.context.view_layer.update()
    punkty = [s.matrix_world @ w.co for s in siatki for w in s.data.vertices]
    z_min = min(p.z for p in punkty)
    skala = WYSOKOSC_PRODUKTU_M / (max(p.z for p in punkty) - z_min)
    produkt.scale = (skala, skala, skala)
    produkt.location.z = -z_min * skala
    return produkt


def dodaj_butelke_wzorzec(scena):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.35, depth=1.2, location=(0, 0, 0.6))
    korpus = bpy.context.object
    bpy.ops.object.shade_smooth()
    korpus.data.materials.append(utworz_material("marka", (0.768, 0.0, 0.0065, 1), chropowatosc=0.25))
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.15, depth=0.25, location=(0, 0, 1.32))
    nakretka = bpy.context.object
    nakretka.data.materials.append(utworz_material("metal", metaliczny=1.0, chropowatosc=0.3))
    produkt = bpy.data.objects.new("produkt", None)
    scena.collection.objects.link(produkt)
    korpus.parent = produkt
    nakretka.parent = produkt
    return produkt


def dodaj_tlo(scena, rodzaj):
    if rodzaj == "luk":
        siatka = bpy.data.meshes.new("tlo")
        siatka.from_pydata(
            [(-6, -6, 0), (6, -6, 0), (6, 3, 0), (-6, 3, 0), (6, 3, 6), (-6, 3, 6)],
            [],
            [(0, 1, 2, 3), (3, 2, 4, 5)],
        )
        tlo = bpy.data.objects.new("tlo", siatka)
        scena.collection.objects.link(tlo)
        luk = tlo.modifiers.new("luk", "BEVEL")
        luk.width = 2.0
        luk.segments = 24
        luk.limit_method = "ANGLE"
        for ploszczyzna in siatka.polygons:
            ploszczyzna.use_smooth = True
        siatka.materials.append(utworz_material("tlo", (0.8, 0.8, 0.8, 1)))
    else:
        bpy.ops.mesh.primitive_plane_add(size=12)
        bpy.context.object.is_shadow_catcher = True
        scena.render.film_transparent = True


def dodaj_swiatlo(scena, cel, nazwa, polozenie, energia_w, rozmiar):
    swiatlo = bpy.data.lights.new(nazwa, "AREA")
    swiatlo.energy = energia_w
    swiatlo.size = rozmiar
    obiekt = bpy.data.objects.new(nazwa, swiatlo)
    obiekt.location = polozenie
    scena.collection.objects.link(obiekt)
    obiekt.constraints.new("TRACK_TO").target = cel


def ustaw_render(scena, opcje):
    scena.render.engine = "CYCLES"
    scena.cycles.device = "CPU"
    scena.cycles.samples = opcje.probki
    scena.cycles.use_denoising = bool(opcje.odszum)
    scena.cycles.use_adaptive_sampling = False
    scena.render.threads_mode = "FIXED"
    scena.render.threads = opcje.watki
    scena.render.resolution_x = scena.render.resolution_y = opcje.rozdz
    scena.view_settings.view_transform = opcje.widok
    scena.view_settings.exposure = opcje.ekspozycja


def main():
    opcje = wczytaj_argumenty()
    scena = bpy.context.scene
    for obiekt in list(bpy.data.objects):
        bpy.data.objects.remove(obiekt)

    produkt = dodaj_model(opcje.model, scena) if opcje.model else dodaj_butelke_wzorzec(scena)
    bpy.context.view_layer.update()
    cel = bpy.data.objects.new("cel", None)
    cel.location = (0, 0, WYSOKOSC_PRODUKTU_M / 2)
    scena.collection.objects.link(cel)

    dodaj_tlo(scena, opcje.tlo)
    dodaj_swiatlo(scena, cel, "klucz", (-2.5, -2.5, 3), 400, 1.5)
    dodaj_swiatlo(scena, cel, "wypelnienie", (3, -2, 1.5), 100, 2.5)
    dodaj_swiatlo(scena, cel, "kontra", (1.5, 3, 3), 300, 1.0)

    kamera = bpy.data.cameras.new("kamera")
    kamera.lens = opcje.ogniskowa
    obiekt_kamery = bpy.data.objects.new("kamera", kamera)
    obiekt_kamery.location = (0, -opcje.odleglosc, 1.3)
    scena.collection.objects.link(obiekt_kamery)
    obiekt_kamery.constraints.new("TRACK_TO").target = cel
    scena.camera = obiekt_kamery
    ustaw_render(scena, opcje)

    # Ścieżka względna bez otwartego pliku .blend kończy się błędem zapisu renderu.
    wyjscie = os.path.abspath(opcje.wyjscie)
    start = time.time()
    if opcje.klatki > 0:
        prefiks, rozszerzenie = os.path.splitext(wyjscie)
        for numer in range(opcje.klatki):
            produkt.rotation_euler.z = 6.283185307 * numer / opcje.klatki
            scena.render.filepath = f"{prefiks}-{numer + 1:04d}{rozszerzenie}"
            bpy.ops.render.render(write_still=True)
    else:
        scena.render.filepath = wyjscie
        bpy.ops.render.render(write_still=True)
    print("RENDER_S", round(time.time() - start, 1), wyjscie)


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `blender-produkt` · danaco-id-0008 · plik `scripts/scena-produkt.py`
