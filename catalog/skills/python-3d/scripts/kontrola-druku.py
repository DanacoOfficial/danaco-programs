# skill: python-3d
# danaco-id: danaco-id-0027
# program: python-3d
# plik: scripts/kontrola-druku.py
"""Kontrola siatki pod druk FDM: szczelność, minimalna grubość ścianek (promień od powierzchni w głąb bryły),
nawisy wymagające podpór dla każdej z sześciu orientacji na stole, zgodność z polem roboczym drukarki.
Kod wyjścia 0 = brak usterek blokujących, 1 = usterka (nieszczelność, ścianka cieńsza od progu, wymiar poza polem)."""
import argparse
import sys

import numpy as np
import open3d as o3d
import trimesh

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("wejscie", help="siatka STL, OBJ, PLY albo GLB (jednostka: mm)")
p.add_argument("--min-scianka", type=float, default=1.2, help="próg grubości ścianki w mm (domyślnie 1,2 = 3 przejścia dyszy 0,4)")
p.add_argument("--kat-nawisu", type=float, default=45.0, help="kąt od pionu, powyżej którego ścianka wymaga podpory")
p.add_argument("--pole", default="220x220x250", help="pole robocze drukarki DxSxW w mm")
p.add_argument("--probki", type=int, default=20000, help="liczba punktów do pomiaru grubości")
a = p.parse_args()

m = trimesh.load(a.wejscie, force="mesh")
usterki = []
print(f"plik {a.wejscie}")
print(f"wymiary {m.extents[0]:.1f} x {m.extents[1]:.1f} x {m.extents[2]:.1f} mm, objetosc {m.volume:.0f} mm3, powierzchnia {m.area:.0f} mm2")

if not m.is_watertight:
    usterki.append("siatka nieszczelna")
pole = sorted(float(x) for x in a.pole.split("x"))
if any(e > d for e, d in zip(sorted(m.extents), pole)):
    usterki.append(f"wymiary {sorted(np.round(m.extents, 1))} nie mieszcza sie w polu {pole}")

# grubość: promień z punktu na powierzchni do wnętrza trafia w przeciwległą ściankę
scena = o3d.t.geometry.RaycastingScene()
scena.add_triangles(o3d.t.geometry.TriangleMesh.from_legacy(
    o3d.geometry.TriangleMesh(o3d.utility.Vector3dVector(m.vertices), o3d.utility.Vector3iVector(m.faces))))
punkty, indeksy = trimesh.sample.sample_surface_even(m, a.probki, seed=1)
normalne = m.face_normals[indeksy]
pocz = punkty - normalne * 1e-3
promienie = o3d.core.Tensor(np.hstack([pocz, -normalne]).astype(np.float32))
odleglosc = scena.cast_rays(promienie)["t_hit"].numpy()
odleglosc = odleglosc[np.isfinite(odleglosc)]
if len(odleglosc):
    p2, p50 = np.percentile(odleglosc, [2, 50])
    cienkie = float((odleglosc < a.min_scianka).mean() * 100)
    print(f"grubosc scianek: mediana {p50:.2f} mm, 2. percentyl {p2:.2f} mm, ponizej {a.min_scianka} mm: {cienkie:.1f}% powierzchni")
    if p2 < a.min_scianka and cienkie > 2.0:
        usterki.append(f"{cienkie:.1f}% powierzchni ma ścianki cieńsze niż {a.min_scianka} mm")
else:
    print("grubosc scianek: nie zmierzono (brak trafien)")

# nawisy: ścianka skierowana w dół o kącie od pionu większym niż próg, poza stykiem ze stołem
prog = -np.sin(np.radians(a.kat_nawisu))
print(f"nawisy powyzej {a.kat_nawisu:.0f} stopni od pionu, kazda orientacja na stole:")
wyniki = []
for nazwa, os_w_dol in [("-Z (jak w pliku)", (0, 0, -1)), ("+Z (do gory nogami)", (0, 0, 1)), ("-Y", (0, -1, 0)), ("+Y", (0, 1, 0)), ("-X", (-1, 0, 0)), ("+X", (1, 0, 0))]:
    w = np.array(os_w_dol, dtype=float)
    # obrót, w którym wybrany kierunek wskazuje w dół
    obrot = trimesh.geometry.align_vectors(w, [0, 0, -1])
    wierz = trimesh.transform_points(m.vertices, obrot)
    nz = (m.face_normals @ obrot[:3, :3].T)[:, 2]
    zmin = wierz[:, 2].min()
    srodki = wierz[m.faces].mean(axis=1)[:, 2]
    na_stole = (np.abs(wierz[m.faces][:, :, 2].max(axis=1) - zmin) < 0.05)
    nawis = (nz < prog) & ~na_stole
    pole_nawisu = float(m.area_faces[nawis].sum())
    kontakt = float(m.area_faces[na_stole & (nz < -0.99)].sum())
    print(f"  {nazwa:22s} nawisy {pole_nawisu:9.0f} mm2 ({pole_nawisu / m.area * 100:4.1f}% powierzchni), kontakt ze stolem {kontakt:8.0f} mm2")
    wyniki.append((nazwa, pole_nawisu, kontakt))
# orientacja z małym stykiem ze stołem odpada: część nie przyczepi się do podkładki
dopuszczone = [w for w in wyniki if w[2] >= 0.3 * max(x[2] for x in wyniki)]
najlepsza = min(dopuszczone, key=lambda w: w[1])
print(f"najmniej podpor przy dobrym styku ze stolem: {najlepsza[0]}")

if usterki:
    print("wynik: nie nadaje sie do druku: " + "; ".join(usterki))
    sys.exit(1)
print("wynik: nadaje sie do druku")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-3d` · danaco-id-0027 · plik `scripts/kontrola-druku.py`
