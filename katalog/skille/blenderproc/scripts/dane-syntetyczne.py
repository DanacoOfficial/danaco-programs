# skill: blenderproc
# danaco-id: danaco-id-0011
# program: blenderproc
# plik: scripts/dane-syntetyczne.py
import blenderproc as bproc
import math
import sys

import bpy
import h5py
import numpy as np

katalog_wyjsciowy = sys.argv[1] if len(sys.argv) > 1 else "wyjscie"

bproc.init()
bpy.context.scene.view_settings.view_transform = "Standard"

obiekt = bproc.object.create_primitive("CUBE", location=[0, 0, 1])
obiekt.set_cp("category_id", 1)
podloga = bproc.object.create_primitive("PLANE", scale=[5, 5, 1])
podloga.set_cp("category_id", 0)

swiatlo = bproc.types.Light()
swiatlo.set_type("AREA")
swiatlo.set_location([-2, -2, 3])
swiatlo.set_energy(300)

bproc.camera.set_resolution(320, 320)
for k in range(2):
    kat = math.pi * k
    pozycja = np.array([4 * math.cos(kat), 4 * math.sin(kat), 2.5])
    obrot = bproc.camera.rotation_from_forward_vec(np.array([0, 0, 1]) - pozycja)
    bproc.camera.add_camera_pose(bproc.math.build_transformation_mat(pozycja, obrot))

bproc.renderer.set_max_amount_of_samples(32)
bproc.renderer.enable_depth_output(activate_antialiasing=False)
bproc.renderer.enable_normals_output()
bproc.renderer.enable_segmentation_output(map_by=["category_id"])
dane = bproc.renderer.render()
bproc.writer.write_hdf5(katalog_wyjsciowy, dane)

with h5py.File(f"{katalog_wyjsciowy}/0.hdf5", "r") as plik:
    print("klucze:", " ".join(sorted(plik.keys())))
    glebia = np.array(plik["depth"])
    obiekt_na_obrazie = glebia[glebia < 1e9]
    print("glebia-min-max:", float(obiekt_na_obrazie.min()), float(obiekt_na_obrazie.max()))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `blenderproc` · danaco-id-0011 · plik `scripts/dane-syntetyczne.py`
