#!/usr/bin/env python3
"""Rozmiar pliku przy rownej jakosci: dla kazdego kodera szuka binarnie najnizszego parametru
jakosci, przy ktorym ssimulacra2 >= PROG, na wszystkich plikach z_*.png w biezacym katalogu.
Uzycie: python3 rozmiar-przy-rownej-jakosci.py 85   (OMP_NUM_THREADS=8 nice -n 19 zalecane)
Sprawdzone 02.10.2026 na 4 zdjeciach 1920 px: ok. 10 min na prog."""
import subprocess as sp, os, sys, glob
CEL=float(sys.argv[1]) if len(sys.argv)>1 else 85
def run(c): sp.run(c, shell=True, check=True, stdout=sp.DEVNULL, stderr=sp.DEVNULL)
def ssim(a,b): return float(sp.run(['ssimulacra2',a,b],capture_output=True,text=True).stdout.replace(',','.'))
K={ # nazwa: (komenda kodowania {q}, komenda dekodowania do png lub None, zakres q, rosnie_jakosc)
 'magick-jpeg': ('magick {i} -quality {q} -sampling-factor 4:2:0 {o}.jpg', None, (30,98), True, 'jpg'),
 'mozjpeg':     ('mozjpeg-cjpeg -quality {q} -outfile {o}.jpg {i}', None, (30,98), True, 'jpg'),
 'cjpegli':     ('cjpegli {i} {o}.jpg -q {q}', None, (30,98), True, 'jpg'),
 'cwebp':       ('cwebp -quiet -q {q} -m 6 -sharp_yuv {i} -o {o}.webp', 'dwebp -quiet {o}.webp -o {o}.d.png', (30,98), True, 'webp'),
 'avifenc':     ('avifenc -q {q} -s 6 -j 8 {i} {o}.avif', 'avifdec {o}.avif {o}.d.png', (20,95), True, 'avif'),
 'cjxl':        ('cjxl {i} {o}.jxl -q {q} -e 7', 'djxl {o}.jxl {o}.d.png', (30,98), True, 'jxl'),
}
wyn={}
for img in sorted(glob.glob('z_*.png')):
    for n,(enc,dec,(lo,hi),_,ext) in K.items():
        o=f'w_{n}'; best=None
        while lo<=hi:
            q=(lo+hi)//2
            run(enc.format(i=img,o=o,q=q))
            d=f'{o}.d.png' if dec else f'{o}.{ext}'
            if dec: run(dec.format(o=o))
            s=ssim(img,d)
            if s>=CEL: best=(q,os.path.getsize(f'{o}.{ext}'),s); hi=q-1
            else: lo=q+1
        wyn.setdefault(n,[]).append(best)
        print(img,n,best,flush=True)
print('\nSUMA dla ssimulacra2 >=',CEL)
for n,l in wyn.items():
    if None in l: print(n,'nie osiagnal progu na',l.count(None)); continue
    print(f"{n:12} lacznie {sum(x[1] for x in l)/1024:8.0f} KB  q: {[x[0] for x in l]}")
