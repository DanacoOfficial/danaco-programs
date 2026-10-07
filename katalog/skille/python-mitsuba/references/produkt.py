"""Kula/obiekt testowy materiału na podłodze, oświetlenie HDRI — szybka próba materiału marki.
Użycie: python-mitsuba produkt.py MATERIAŁ WYJŚCIE.png [--spp 256] [--hdri plik.hdr] [--szer 800] [--wys 600] [--obj model.obj]
MATERIAŁ: szklo | szklo:1.33 | metal:Au|Ag|Cu|Al|Cr[:alpha] | plastik:#RRGGBB[:alpha] | mat:#RRGGBB
Kolory #RRGGBB są przeliczane z sRGB na liniowe (wariant llvm_ad_rgb liczy w liniowym RGB).
Sprawdzone 02.10.2026 (Mitsuba 3.9.1)."""
import argparse, time, numpy as np, mitsuba as mi, drjit as dr
mi.set_variant("llvm_ad_rgb")
a = argparse.ArgumentParser(); a.add_argument("material"); a.add_argument("wyjscie")
a.add_argument("--spp", type=int, default=256); a.add_argument("--szer", type=int, default=800); a.add_argument("--wys", type=int, default=600)
a.add_argument("--hdri", default="/danaco/programy/zasoby/media/blender/polyhaven-hdri-pelne/brown_photostudio_02_2k.hdr")
a.add_argument("--obj"); a.add_argument("--watki", type=int, default=8)
o = a.parse_args(); dr.set_thread_count(o.watki)
def lin(h):
    c = np.array([int(h.lstrip("#")[i:i+2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).tolist()
m = o.material.split(":")
if m[0] == "szklo":   bsdf = {"type": "dielectric", "int_ior": float(m[1]) if len(m) > 1 else 1.5, "ext_ior": 1.0}
elif m[0] == "metal": bsdf = {"type": "roughconductor", "material": m[1], "alpha": float(m[2]) if len(m) > 2 else 0.1}
elif m[0] == "plastik": bsdf = {"type": "roughplastic", "diffuse_reflectance": {"type": "rgb", "value": lin(m[1])},
                              "alpha": float(m[2]) if len(m) > 2 else 0.1}
else: bsdf = {"type": "diffuse", "reflectance": {"type": "rgb", "value": lin(m[1])}}
obiekt = ({"type": "obj", "filename": o.obj, "bsdf": bsdf} if o.obj else
          {"type": "sphere", "center": [0, 0.6, 0], "radius": 0.6, "bsdf": bsdf})
sc = mi.load_dict({"type": "scene", "integrator": {"type": "path", "max_depth": 12},
    "sensor": {"type": "perspective", "fov": 28,
               "to_world": mi.ScalarTransform4f().look_at(origin=[0, 1.2, 5], target=[0, 0.6, 0], up=[0, 1, 0]),
               "film": {"type": "hdrfilm", "width": o.szer, "height": o.wys},
               "sampler": {"type": "independent", "sample_count": o.spp}},
    "env": {"type": "envmap", "filename": o.hdri},
    "obiekt": obiekt,
    "podloga": {"type": "rectangle", "to_world": mi.ScalarTransform4f().rotate([1, 0, 0], -90).scale(4),
                "bsdf": {"type": "diffuse", "reflectance": {"type": "rgb", "value": 0.5}}}})
t = time.time(); img = mi.render(sc); arr = np.array(img)          # np.array wymusza obliczenie
mi.util.write_bitmap(o.wyjscie, img)
print(f"{o.wyjscie}: {o.szer}x{o.wys}, {o.spp} spp, {time.time() - t:.1f} s")
