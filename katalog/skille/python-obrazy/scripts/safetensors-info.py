# skill: python-obrazy
# danaco-id: danaco-id-0045
# program: python-obrazy
# plik: scripts/safetensors-info.py
import collections
import math
import sys

from safetensors import safe_open

if len(sys.argv) != 2:
    sys.exit("użycie: safetensors-info.py plik.safetensors")
with safe_open(sys.argv[1], "pt") as plik:
    klucze = list(plik.keys())
    typy = collections.Counter(str(plik.get_slice(k).get_dtype()) for k in klucze)
    parametry = sum(math.prod(plik.get_slice(k).get_shape()) for k in klucze)
    prefiksy = collections.Counter(".".join(k.split(".")[:2]) for k in klucze)
print(f"tensorow {len(klucze)}, parametrow {parametry / 1e9:.2f} mld, typy {dict(typy)}")
print(f"pamiec float32 {parametry * 4 / 1e9:.1f} GB, float16 {parametry * 2 / 1e9:.1f} GB")
for prefiks, liczba in prefiksy.most_common(6):
    print(f"  {prefiks}: {liczba}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-obrazy` · danaco-id-0045 · plik `scripts/safetensors-info.py`
