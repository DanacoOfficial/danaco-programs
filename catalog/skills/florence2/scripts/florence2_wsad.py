#!/usr/bin/env python3
# skill: florence2
# danaco-id: danaco-id-0034
# program: florence2
# plik: scripts/florence2_wsad.py
"""Florence-2 large dla wielu obrazow jednym zaladowaniem modelu (CPU) - wynik JSONL.

Uruchamiaj Pythonem srodowiska obrazow, bez sieci:
  HF_HUB_OFFLINE=1 /danaco-nexus/danaco-programs/images/python-obrazy/srodowisko/bin/python florence2_wsad.py \
      PLIK_LUB_KATALOG [...] [--zadania krotki-opis opis od] [--tekst FRAZA] [--watki 8] [--beams 3]

Kazdy wiersz wyniku: {"plik", "zadanie", "wynik", "s"}. Zadania jak w poleceniu florence2:
krotki-opis, opis, dlugi-opis, od, ocr, ocr-ramki, fraza (wymaga --tekst), regiony.
Model laduje sie raz (ok. 1-2 s z cieplej pamieci dyskowej), kazde zadanie to osobna generacja.
"""
import argparse, json, os, sys, time
from pathlib import Path

MODEL = os.environ.get("FLORENCE2_MODEL", "/danaco-nexus/danaco-programs/models/obraz/florence-2-large-hf")
ZADANIA = {"krotki-opis": "<CAPTION>", "opis": "<DETAILED_CAPTION>", "dlugi-opis": "<MORE_DETAILED_CAPTION>",
           "od": "<OD>", "ocr": "<OCR>", "ocr-ramki": "<OCR_WITH_REGION>",
           "fraza": "<CAPTION_TO_PHRASE_GROUNDING>", "regiony": "<DENSE_REGION_CAPTION>"}
ROZSZ = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}


def pliki(wejscia):
    for w in wejscia:
        p = Path(w)
        if p.is_dir():
            yield from sorted(x for x in p.iterdir() if x.suffix.lower() in ROZSZ)
        else:
            yield p


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("wejscie", nargs="+")
    a.add_argument("--zadania", nargs="+", default=["krotki-opis"], choices=ZADANIA)
    a.add_argument("--tekst", default="", help="fraza dla zadania 'fraza' (po angielsku)")
    a.add_argument("--watki", type=int, default=int(os.environ.get("FLORENCE2_WATKI", "8")))
    a.add_argument("--beams", type=int, default=3, help="1 = szybciej, 3 = jak florence2")
    a.add_argument("--max-tokenow", type=int, default=1024)
    o = a.parse_args()

    import torch
    from PIL import Image
    from transformers import AutoProcessor, Florence2ForConditionalGeneration
    torch.set_num_threads(o.watki)
    t0 = time.time()
    proc = AutoProcessor.from_pretrained(MODEL)
    model = Florence2ForConditionalGeneration.from_pretrained(MODEL, dtype=torch.float32).eval()
    print(f"[model: {time.time() - t0:.1f} s]", file=sys.stderr)

    for plik in pliki(o.wejscie):
        img = Image.open(plik).convert("RGB")
        for z in o.zadania:
            t = time.time()
            tok = ZADANIA[z]
            wej = proc(text=tok + (o.tekst if z == "fraza" else ""), images=img, return_tensors="pt")
            with torch.inference_mode():
                ids = model.generate(**wej, max_new_tokens=o.max_tokenow, num_beams=o.beams, do_sample=False)
            txt = proc.batch_decode(ids, skip_special_tokens=False)[0]
            wyn = proc.post_process_generation(txt, task=tok, image_size=img.size)[tok]
            if isinstance(wyn, str):
                wyn = wyn.strip()
            print(json.dumps({"plik": plik.name, "zadanie": z, "wynik": wyn, "s": round(time.time() - t, 1)},
                             ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `florence2` · danaco-id-0034 · plik `scripts/florence2_wsad.py`
