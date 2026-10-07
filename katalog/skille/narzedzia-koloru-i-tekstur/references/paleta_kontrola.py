"""Kontrola palety: pary zbyt podobne (ΔE2000), kontrast WCAG z bielą i czernią, OKLCH.
Użycie: python-kolor paleta_kontrola.py 2399C6 3BA1CC 4C7C8A ...   (HEX z # albo bez)
Progi: ΔE2000 < 3 — praktycznie ten sam kolor; < 10 — za blisko na odrębne kategorie (wykres, oznaczenia).
WCAG: ≥ 4,5 tekst zwykły, ≥ 3 tekst duży (≥ 24 px lub ≥ 19 px pogrubiony) i elementy graficzne.
Sprawdzone 02.10.2026 (colour 0.4.7)."""
import sys, itertools, numpy as np, colour

def rgb(h):
    h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
def lab(h): return colour.XYZ_to_Lab(colour.sRGB_to_XYZ(rgb(h)))
def lum(h):
    c = rgb(h); c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return float(0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2])
def wcag(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True); return (la + 0.05) / (lb + 0.05)

kol = [k.lstrip("#").upper() for k in sys.argv[1:]]
print("kolor   OKLCH(L C h)            biel   czerń  tekst")
for k in kol:
    ok = colour.models.Oklab_to_Oklch(colour.XYZ_to_Oklab(colour.sRGB_to_XYZ(rgb(k))))
    w, c = wcag(k, "FFFFFF"), wcag(k, "000000")
    print(f"#{k}  {ok[0]:.3f} {ok[1]:.3f} {ok[2]:6.1f}   {w:5.2f}  {c:5.2f}  {'biały' if w >= c else 'czarny'}")
print("\nPary o ΔE2000 < 10:")
zle = 0
for a, b in itertools.combinations(kol, 2):
    d = float(colour.delta_E(lab(a), lab(b), method="CIE 2000"))
    if d < 10:
        zle += 1; print(f"  #{a} – #{b}: ΔE2000 = {d:.1f}{'  (praktycznie ten sam kolor)' if d < 3 else ''}")
print("  brak" if not zle else f"  razem {zle}")
