# skill: python-obrazy
# danaco-id: danaco-id-0045
# program: python-obrazy
# plik: scripts/clipscore.py
import sys

import torch
from PIL import Image
from transformers import AutoModel, AutoProcessor

MODEL = "/danaco-nexus/danaco-programs/modele/ocena/siglip-so400m-patch14-384"
if len(sys.argv) < 3:
    sys.exit('użycie: clipscore.py "opis1|opis2|..." obraz.png [obraz2.png ...]')
torch.set_num_threads(8)
model = AutoModel.from_pretrained(MODEL, local_files_only=True).eval()
procesor = AutoProcessor.from_pretrained(MODEL, local_files_only=True)
opisy = sys.argv[1].split("|")
with torch.no_grad():
    for plik in sys.argv[2:]:
        wejscie = procesor(text=opisy, images=Image.open(plik).convert("RGB"), padding="max_length", return_tensors="pt")
        wynik = model(**wejscie)
        obraz = torch.nn.functional.normalize(wynik.image_embeds, dim=-1)
        tekst = torch.nn.functional.normalize(wynik.text_embeds, dim=-1)
        kosinusy = (obraz @ tekst.T)[0].tolist()
        szanse = torch.sigmoid(wynik.logits_per_image)[0].tolist()
        print(plik, " | ".join(f"{o}: kos {k:.3f} p {s:.3f}" for o, k, s in zip(opisy, kosinusy, szanse)))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-obrazy` · danaco-id-0045 · plik `scripts/clipscore.py`
