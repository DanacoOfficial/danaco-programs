import os, numpy as np, time
from sentence_transformers import SentenceTransformer
t=time.time(); m = SentenceTransformer(os.environ["MMLW_MODEL"], device="cpu"); print(f"ładowanie {time.time()-t:.1f} s")
zap = ["jak obniżyć rachunki za prąd", "objawy przeziębienia u dziecka", "gdzie zjeść pizzę w Krakowie"]
dok = ["Panele fotowoltaiczne i wymiana żarówek na LED zmniejszają zużycie energii elektrycznej w domu.",
       "Katar, kaszel i lekka gorączka u przedszkolaka zwykle mijają po kilku dniach.",
       "Pizzeria na Kazimierzu serwuje neapolitańską pizzę z pieca opalanego drewnem.",
       "Ceny mieszkań w dużych miastach wzrosły w ostatnim kwartale.",
       "Elektryk wymienił w kuchni gniazdka i przewody."]
D = m.encode(dok, normalize_embeddings=True)
t=time.time(); D2 = m.encode(dok*20, normalize_embeddings=True); print(f"kodowanie 100 zdań: {time.time()-t:.1f} s")
for pref in ("", "zapytanie: "):
    Q = m.encode([pref + q for q in zap], normalize_embeddings=True); S = Q @ D.T
    traf = sum(int(S[i].argmax() == i) for i in range(3))
    marg = [round(float(np.sort(S[i])[-1] - np.sort(S[i])[-2]), 3) for i in range(3)]
    print(f"prefiks '{pref}': trafień top-1 {traf}/3, podobieństwo do właściwego {[round(float(S[i,i]),3) for i in range(3)]}, przewaga nad drugim {marg}, średnie do niezwiązanych {round(float(S[:, 3].mean()),3)}")
