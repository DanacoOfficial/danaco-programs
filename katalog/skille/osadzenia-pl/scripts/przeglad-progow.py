# skill: osadzenia-pl
# danaco-id: danaco-id-0043
# program: osadzenia-pl
# plik: scripts/przeglad-progow.py
import subprocess
import sys

if len(sys.argv) < 2:
    sys.exit("użycie: przeglad-progow.py frazy.txt [0.85,0.88,0.9,0.92]")
plik = sys.argv[1]
progi = [float(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "0.85,0.88,0.9,0.92").split(",")]
wektory = "_wektory.npy"
subprocess.run(["osadzenia-pl", "koduj", plik, "-o", wektory], check=True, capture_output=True)
import numpy as np

w = np.load(wektory).astype("float32")
frazy = [x.strip() for x in open(plik, encoding="utf-8") if x.strip()]
for prog in progi:
    grupy, srodki = [], []
    for i, v in enumerate(w):
        if srodki:
            pod = np.array(srodki) @ v
            j = int(np.argmax(pod))
            if pod[j] >= prog:
                grupy[j].append(i)
                s = w[grupy[j]].mean(axis=0)
                srodki[j] = s / np.linalg.norm(s)
                continue
        grupy.append([i])
        srodki.append(v)
    najwieksza = max(len(g) for g in grupy)
    print(f"prog {prog:.2f}: grup {len(grupy)}, najwieksza {najwieksza}, pojedyncze {sum(len(g) == 1 for g in grupy)}")
print(f"fraz: {len(frazy)}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `osadzenia-pl` · danaco-id-0043 · plik `scripts/przeglad-progow.py`
