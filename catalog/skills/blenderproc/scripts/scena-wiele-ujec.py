# skill: blenderproc
# danaco-id: danaco-id-0011
# program: blenderproc
# plik: scripts/scena-wiele-ujec.py
import blenderproc as bproc
import bpy
import numpy as np
import math
import imageio

LICZBA_UJEC = 8
ODLEGLOSC_KAMERY = 4
WYSOKOSC_KAMERY = 2.5

bproc.init()
scena = bpy.context.scene
# Standard zachowuje odcienie marki, których Filmic nie oddaje.
scena.view_settings.view_transform = "Standard"
scena.render.threads_mode = "FIXED"
scena.render.threads = 8

obiekt = bproc.object.create_primitive("CUBE", location=[0, 0, 1])
obiekt.set_cp("category_id", 1)
podloga = bproc.object.create_primitive("PLANE", scale=[5, 5, 1])
podloga.set_cp("category_id", 0)

swiatlo = bproc.types.Light()
swiatlo.set_type("AREA")
swiatlo.set_location([-2, -2, 3])
swiatlo.set_energy(300)

bproc.camera.set_resolution(800, 800)
for k in range(LICZBA_UJEC):
    kat = 2 * math.pi * k / LICZBA_UJEC
    pozycja = np.array([
        ODLEGLOSC_KAMERY * math.cos(kat),
        ODLEGLOSC_KAMERY * math.sin(kat),
        WYSOKOSC_KAMERY,
    ])
    obrot = bproc.camera.rotation_from_forward_vec(np.array([0, 0, 1]) - pozycja)
    bproc.camera.add_camera_pose(bproc.math.build_transformation_mat(pozycja, obrot))

bproc.renderer.set_max_amount_of_samples(128)
bproc.renderer.set_noise_threshold(0.01)

dane = bproc.renderer.render()
for i, kolory in enumerate(dane["colors"]):
    imageio.imwrite(f"ujecie_{i:02d}.png", np.clip(kolory, 0, 255).astype(np.uint8))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `blenderproc` · danaco-id-0011 · plik `scripts/scena-wiele-ujec.py`
