# skill: python-nlp-pl
# danaco-id: danaco-id-0440
# program: python-nlp-pl
# plik: scripts/podobienstwo-mmlw.py
import os
import time

import numpy as np
from sentence_transformers import SentenceTransformer

PREFIKSY = ("", "zapytanie: ")
ZAPYTANIA = ["jak obniżyć rachunki za prąd", "objawy przeziębienia u dziecka", "gdzie zjeść pizzę w Krakowie"]
DOKUMENTY = [
    "Panele fotowoltaiczne i wymiana żarówek na LED zmniejszają zużycie energii elektrycznej w domu.",
    "Katar, kaszel i lekka gorączka u przedszkolaka zwykle mijają po kilku dniach.",
    "Pizzeria na Kazimierzu serwuje neapolitańską pizzę z pieca opalanego drewnem.",
    "Ceny mieszkań w dużych miastach wzrosły w ostatnim kwartale.",
    "Elektryk wymienił w kuchni gniazdka i przewody.",
]

start = time.time()
model = SentenceTransformer(os.environ["MMLW_MODEL"], device="cpu")
print(f"ładowanie {time.time() - start:.1f} s")
dokumenty = model.encode(DOKUMENTY, normalize_embeddings=True)
for prefiks in PREFIKSY:
    zapytania = model.encode([prefiks + zapytanie for zapytanie in ZAPYTANIA], normalize_embeddings=True)
    podobienstwa = zapytania @ dokumenty.T
    trafienia = sum(int(podobienstwa[i].argmax() == i) for i in range(len(ZAPYTANIA)))
    przewagi = [round(float(np.sort(podobienstwa[i])[-1] - np.sort(podobienstwa[i])[-2]), 3) for i in range(len(ZAPYTANIA))]
    wlasciwe = [round(float(podobienstwa[i, i]), 3) for i in range(len(ZAPYTANIA))]
    niezwiazane = round(float(podobienstwa[:, 3].mean()), 3)
    print(f"prefiks '{prefiks}': trafień top-1 {trafienia}/3, do właściwego {wlasciwe}, przewaga {przewagi}, do niezwiązanego {niezwiazane}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-nlp-pl` · danaco-id-0440 · plik `scripts/podobienstwo-mmlw.py`
