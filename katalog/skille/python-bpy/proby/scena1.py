import bpy

# wyczyść domyślną scenę (kostka, światło, kamera z nowego pliku)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# podłoga
bpy.ops.mesh.primitive_plane_add(size=10, location=(0, 0, 0))
podloga = bpy.context.object
mat_podloga = bpy.data.materials.new("Podloga")
mat_podloga.diffuse_color = (0.12, 0.12, 0.12, 1.0)
podloga.data.materials.append(mat_podloga)

# sfera (produkt)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0, 0, 1))
kula = bpy.context.object
bpy.ops.object.shade_smooth()
mat_kula = bpy.data.materials.new("Kula")
mat_kula.use_nodes = True
bsdf = mat_kula.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.8, 0.15, 0.1, 1.0)
bsdf.inputs["Roughness"].default_value = 0.25
kula.data.materials.append(mat_kula)

# światło
bpy.ops.object.light_add(type='AREA', location=(3, -3, 4))
swiatlo = bpy.context.object
swiatlo.data.energy = 500
swiatlo.data.size = 3

# kamera
bpy.ops.object.camera_add(location=(4, -5, 2.5), rotation=(1.15, 0, 0.7))
kamera = bpy.context.object
scene.camera = kamera

# render Cycles na CPU, niska rozdzielczość próbna
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 32
scene.render.resolution_x = 320
scene.render.resolution_y = 240
scene.render.filepath = "out/render1.png"   # względnie wobec katalogu roboczego
scene.render.image_settings.file_format = 'PNG'

bpy.ops.render.render(write_still=True)
print("RENDER OK ->", scene.render.filepath)
