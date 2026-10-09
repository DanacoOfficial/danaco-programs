#!/usr/bin/env python3
"""Ocena koloryzacji wzgledem kolorowego wzorca: barwnosc Haslera-Süsstrunka, dE2000, roznica L.
Uzycie: /danaco-nexus/danaco-programs/3d/python-3d/srodowisko/bin/python ocena-koloryzacji.py oryginal.png wynik.png
(srodowisko z numpy, Pillow, scikit-image). Sprawdzone 02.10.2026."""
import sys, numpy as np
from PIL import Image
from skimage.color import rgb2lab, deltaE_ciede2000
def wczytaj(p): return np.asarray(Image.open(p).convert('RGB'), dtype=float)/255
def barwnosc(a):  # Hasler-Süsstrunk
    r,g,b=a[...,0]*255,a[...,1]*255,a[...,2]*255; rg=r-g; yb=.5*(r+g)-b
    return np.hypot(rg.std(),yb.std())+.3*np.hypot(rg.mean(),yb.mean())
o=wczytaj(sys.argv[1]); w=wczytaj(sys.argv[2])
if o.shape!=w.shape: w=np.asarray(Image.fromarray((w*255).astype('uint8')).resize(o.shape[1::-1]),dtype=float)/255
lo,lw=rgb2lab(o),rgb2lab(w)
de=deltaE_ciede2000(lo,lw)
print(f"barwnosc oryg={barwnosc(o):.1f} wynik={barwnosc(w):.1f}  dE2000 srednia={de.mean():.1f} mediana={np.median(de):.1f}  L_roznica={abs(lo[...,0]-lw[...,0]).mean():.2f}")
