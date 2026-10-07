#!/usr/bin/env python3
"""Tabela „gdzie idzie czas” z profilu w formacie złożonych stosów (folded/collapsed:
`ramka1;ramka2;…;ramkaN liczba_próbek` – py-spy -f raw, perf script | stackcollapse, inferno).

Użycie: top-folded.py PROFIL.txt [--n 15] [--filtr TEKST]
Wypisuje dwie listy: SELF (czas w samej funkcji – tu optymalizuje się kod) i TOTAL (funkcja wraz
z tym, co wywołuje – tu szuka się, KTÓRA ścieżka jest droga). Procent od wszystkich próbek.
"""
import argparse
import collections

ap = argparse.ArgumentParser()
ap.add_argument("plik")
ap.add_argument("--n", type=int, default=15)
ap.add_argument("--filtr", default="", help="pokaż tylko ramki zawierające ten tekst (np. nazwę modułu)")
a = ap.parse_args()
self_c, tot_c = collections.Counter(), collections.Counter()
razem = 0
for w in open(a.plik, encoding="utf-8", errors="replace"):
    w = w.rstrip("\n")
    if not w or " " not in w:
        continue
    stos, _, n = w.rpartition(" ")
    try:
        n = int(n)
    except ValueError:
        continue
    ramki = stos.split(";")
    razem += n
    self_c[ramki[-1]] += n
    for r in set(ramki):          # set: rekurencja liczona raz na próbkę
        tot_c[r] += n
if not razem:
    raise SystemExit("pusty profil – program działał za krótko albo próbkowanie nie zadziałało")
print(f"próbek: {razem}")
for nazwa, c in (("SELF (czas własny)", self_c), ("TOTAL (z wywołaniami)", tot_c)):
    print(f"\n{nazwa}:")
    for r, n in [x for x in c.most_common() if a.filtr in x[0]][:a.n]:
        print(f"  {100 * n / razem:5.1f}%  {n:7d}  {r[:110]}")
