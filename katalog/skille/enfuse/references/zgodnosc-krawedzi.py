#!/usr/bin/env python3
"""Zgodnosc krawedzi dwoch obrazow (korelacja map gradientu po normalizacji jasnosci).
Uzycie: PY zgodnosc-krawedzi.py a.png b.png  -> 0..1 (1 = krawedzie w tych samych miejscach).
PY = /danaco-nexus/danaco-programs/obraz/transparent-background/srodowisko/bin/python (numpy, Pillow).
Sprawdzone 02.10.2026: klatki przesuniete o kilka px 0,084; po align_image_stack 0,66-0,72."""
import sys, numpy as np
from PIL import Image
def g(p):
    a=np.asarray(Image.open(p).convert('L'),dtype=float); a=(a-a.mean())/(a.std()+1e-9)
    gx=np.abs(np.diff(a,axis=1))[:-1,:]; gy=np.abs(np.diff(a,axis=0))[:,:-1]; return gx+gy
a,b=g(sys.argv[1]),g(sys.argv[2]); h=min(a.shape[0],b.shape[0]); w=min(a.shape[1],b.shape[1]); a,b=a[:h,:w],b[:h,:w]
print(round(float(np.corrcoef(a.ravel(),b.ravel())[0,1]),3))
