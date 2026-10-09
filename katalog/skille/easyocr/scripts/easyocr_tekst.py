#!/usr/bin/env python3
"""OCR wielu obrazow EasyOCR jednym zaladowaniem modeli (CPU, modele z dysku serwera).

Uruchamiaj Pythonem srodowiska dokumentow:
  /danaco-nexus/danaco-programs/dokumenty/python-dokumenty/srodowisko/bin/python easyocr_tekst.py \
      PLIK_LUB_KATALOG [...] [--jezyki pl en] [--prog 0.3] [--akapity] [--jsonl] [--wyjscie KATALOG]

Wypisuje tekst kazdego obrazu w kolejnosci czytania; --jsonl daje jeden rekord JSON na
fragment (tekst, pewnosc, ramka x1,y1,x2,y2). Katalog sieci uzytkownika EasyOCR trafia do
biezacego katalogu roboczego (.easyocr-siec), nie do $HOME.
"""
import argparse, json, os, sys, time, warnings
warnings.filterwarnings("ignore")
from pathlib import Path

MODELE = os.environ.get("EASYOCR_MODELE", "/danaco-nexus/danaco-programs/modele/docling/EasyOcr")
ROZSZ = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp"}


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
    a.add_argument("--jezyki", nargs="+", default=["pl", "en"])
    a.add_argument("--prog", type=float, default=0.3, help="minimalna pewnosc fragmentu")
    a.add_argument("--akapity", action="store_true", help="sklej fragmenty w akapity (bez pewnosci)")
    a.add_argument("--jsonl", action="store_true")
    a.add_argument("--wyjscie")
    a.add_argument("--rotacja", nargs="+", type=int, choices=[90, 180, 270],
                   help="sprawdz tez obroty ramek o 90/180/270 st. (tekst pionowy)")
    a.add_argument("--powieksz", type=float, default=1.0,
                   help="mag_ratio detektora; dla drobnego tekstu lepiej powiekszyc obraz magickiem")
    a.add_argument("--watki", type=int, default=int(os.environ.get("EASYOCR_WATKI", "8")))
    o = a.parse_args()

    import torch, easyocr
    torch.set_num_threads(o.watki)
    t0 = time.time()
    r = easyocr.Reader(o.jezyki, gpu=False, model_storage_directory=MODELE, download_enabled=False,
                       user_network_directory=os.path.abspath(".easyocr-siec"), verbose=False)
    print(f"[modele: {time.time() - t0:.1f} s]", file=sys.stderr)
    if o.wyjscie:
        os.makedirs(o.wyjscie, exist_ok=True)

    for plik in pliki(o.wejscie):
        t = time.time()
        wyn = r.readtext(str(plik), paragraph=o.akapity, rotation_info=o.rotacja, mag_ratio=o.powieksz)
        linie = []
        for w in wyn:
            ramka, tekst = w[0], w[1]
            pew = float(w[2]) if len(w) > 2 else 1.0
            if pew < o.prog:
                continue
            xs, ys = [int(p[0]) for p in ramka], [int(p[1]) for p in ramka]
            linie.append({"plik": plik.name, "tekst": tekst, "pewnosc": round(pew, 3),
                          "ramka": [min(xs), min(ys), max(xs), max(ys)]})
        if o.jsonl:
            for l in linie:
                print(json.dumps(l, ensure_ascii=False))
        else:
            print(f"== {plik.name} ==")
            print("\n".join(l["tekst"] for l in linie))
        if o.wyjscie:
            Path(o.wyjscie, plik.stem + ".txt").write_text(
                "\n".join(l["tekst"] for l in linie) + "\n", encoding="utf-8")
            Path(o.wyjscie, plik.stem + ".json").write_text(
                json.dumps(linie, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[{plik.name}: {time.time() - t:.2f} s]", file=sys.stderr)


if __name__ == "__main__":
    main()
