"""clipscore.py "opis1|opis2|..." obraz... - zgodność obrazu z opisami (SigLIP so400m-patch14-384).

Dla każdego obrazu: kosinus obraz-opis oraz prawdopodobieństwo sigmoid (logit_scale, logit_bias modelu).
Opisy rozdzielone '|' - porównuj z alternatywami ("two mugs", "a dog"), nie czytaj liczby w izolacji.
"""
import sys, torch
from PIL import Image
from transformers import AutoModel, AutoProcessor
M = '/danaco-nexus/danaco-programs/modele/ocena/siglip-so400m-patch14-384'
torch.set_num_threads(8)
m = AutoModel.from_pretrained(M, local_files_only=True).eval(); pr = AutoProcessor.from_pretrained(M, local_files_only=True)
opisy = sys.argv[1].split('|')
with torch.no_grad():
    for f in sys.argv[2:]:
        we = pr(text=opisy, images=Image.open(f).convert('RGB'), padding='max_length', return_tensors='pt')
        o = m(**we)
        kos = torch.nn.functional.normalize(o.image_embeds, dim=-1) @ torch.nn.functional.normalize(o.text_embeds, dim=-1).T
        pr_ = torch.sigmoid(o.logits_per_image)
        print(f, ' | '.join(f'{d}: kos {k:.3f} p {p:.3f}' for d, k, p in zip(opisy, kos[0].tolist(), pr_[0].tolist())))
