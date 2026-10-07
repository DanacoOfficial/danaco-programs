import os, time
from sentence_transformers import SentenceTransformer
t0=time.time()
model = SentenceTransformer(os.environ["MMLW_MODEL"], device="cpu")
print("load", time.time()-t0)
zdania = [
    "zapytanie: automatyzacja marketingu internetowego",
    "Agent Nexusa automatyzuje tworzenie treści na strony internetowe.",
    "Kot siedzi na płocie i patrzy na ptaki.",
]
emb = model.encode(zdania)
import numpy as np
def cos(a,b):
    return float(np.dot(a,b)/(np.linalg.norm(a)*np.linalg.norm(b)))
print("podobienstwo 0-1:", round(cos(emb[0], emb[1]), 3))
print("podobienstwo 0-2:", round(cos(emb[0], emb[2]), 3))
