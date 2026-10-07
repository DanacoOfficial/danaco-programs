# skill: blender-produkt
# danaco-id: danaco-id-0008
# program: blender-produkt
# plik: scripts/obrot_produktu.py
import bpy, os, runpy, sys

klatki = int(os.environ.get("OBROT_KLATKI", "120"))
if klatki < 1:
    sys.exit("OBROT_KLATKI musi być liczbą dodatnią")
if "SKILL_DIR" not in os.environ:
    sys.exit("Zmienna SKILL_DIR musi wskazywać katalog paczki skilla")
runpy.run_path(os.path.join(os.environ["SKILL_DIR"], "scripts", "scena_produkt.py"), run_name="__main__")

sc = bpy.context.scene
if "produkt" not in bpy.data.objects:
    sys.exit("Scena nie zawiera obiektu o nazwie produkt, którego obrót ma być animowany")
produkt = bpy.data.objects["produkt"]
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
sc.frame_start, sc.frame_end = 1, klatki
produkt.rotation_euler.z = 0
produkt.keyframe_insert("rotation_euler", index=2, frame=1)
produkt.rotation_euler.z = 6.283185
produkt.keyframe_insert("rotation_euler", index=2, frame=klatki + 1)
katalog_klatek = os.path.abspath("klatki")
os.makedirs(katalog_klatek, exist_ok=True)
sc.render.filepath = os.path.join(katalog_klatek, "k_")
bpy.ops.render.render(animation=True)
print("KLATKI", klatki, katalog_klatek)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `blender-produkt` · danaco-id-0008 · plik `scripts/obrot_produktu.py`
