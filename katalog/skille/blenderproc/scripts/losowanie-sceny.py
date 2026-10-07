# skill: blenderproc
# danaco-id: danaco-id-0011
# program: blenderproc
# plik: scripts/losowanie-sceny.py
import blenderproc as bproc
import sys

import bpy
import numpy as np

liczba_iteracji = int(sys.argv[1]) if len(sys.argv) > 1 else 2
katalog_wyjsciowy = sys.argv[2] if len(sys.argv) > 2 else "wyjscie"

bproc.init()
bpy.context.scene.view_settings.view_transform = "Standard"

obiekt = bproc.object.create_primitive("CUBE", location=[0, 0, 1])
obiekt.set_cp("category_id", 1)
podloga = bproc.object.create_primitive("PLANE", scale=[5, 5, 1])
podloga.set_cp("category_id", 0)

swiatlo = bproc.types.Light()
swiatlo.set_type("AREA")
swiatlo.set_location([-2, -2, 3])

bproc.camera.set_resolution(320, 320)
bproc.renderer.set_max_amount_of_samples(32)
bproc.renderer.enable_segmentation_output(map_by=["category_id"])

pozycja_kamery = np.array([4.0, 0.0, 2.5])
obrot_kamery = bproc.camera.rotation_from_forward_vec(np.array([0, 0, 1]) - pozycja_kamery)

for _ in range(liczba_iteracji):
    bproc.utility.reset_keyframes()
    obiekt.set_location(np.random.uniform([-0.5, -0.5, 0.5], [0.5, 0.5, 1.5]))
    obiekt.set_rotation_euler(np.random.uniform([0, 0, 0], [0, 0, 2 * np.pi]))
    swiatlo.set_energy(np.random.uniform(150, 600))
    bproc.camera.add_camera_pose(bproc.math.build_transformation_mat(pozycja_kamery, obrot_kamery))
    bproc.writer.write_hdf5(katalog_wyjsciowy, bproc.renderer.render(), append_to_existing_output=True)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `blenderproc` · danaco-id-0011 · plik `scripts/losowanie-sceny.py`
