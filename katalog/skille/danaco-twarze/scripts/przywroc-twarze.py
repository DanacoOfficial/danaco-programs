# skill: danaco-twarze · danaco-id: danaco-id-0098 · program: danaco-twarze · plik: scripts/przywroc-twarze.py
"""Przywraca twarze na zdjęciach GFPGAN 1.4 (CPU, wagi z dysku), model ładowany raz dla wszystkich plików.

Użycie: danaco-twarze przywroc-twarze.py ZDJĘCIE... [--wyjscie KATALOG] [--upscale 2] [--tlo]
        [--mieszanie 0.7] [--twarze] [--srodkowa]
Wynik: KATALOG/<nazwa>.png; z --twarze także KATALOG/<nazwa>_twarzN.png (512×512).
Kod 0 — każde zdjęcie miało twarz; 2 — w którymś nie wykryto żadnej twarzy (dostał tylko powiększenie).
"""
import argparse
import os
import sys
import time

import cv2

MODELE = "/danaco-nexus/danaco-programs/modele"


def tlo_esrgan(skala):
    from basicsr.archs.rrdbnet_arch import RRDBNet
    from realesrgan import RealESRGANer
    siec = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=23, num_grow_ch=32, scale=2)
    return RealESRGANer(scale=2, model_path=f"{MODELE}/esrgan/RealESRGAN_x2plus.pth", model=siec,
                        tile=400, half=False) if skala >= 2 else None


def main():
    p = argparse.ArgumentParser()
    p.add_argument("zdjecia", nargs="+")
    p.add_argument("--wyjscie", default="wyniki")
    p.add_argument("--upscale", type=int, default=2)
    p.add_argument("--tlo", action="store_true", help="powiększ tło Real-ESRGAN x2 (ok. 2 razy wolniej)")
    p.add_argument("--mieszanie", type=float, default=1.0, help="udział GFPGAN względem powiększonego oryginału")
    p.add_argument("--twarze", action="store_true", help="zapisz też wycięte, przywrócone twarze")
    p.add_argument("--srodkowa", action="store_true", help="tylko twarz najbliżej środka kadru")
    a = p.parse_args()
    from gfpgan import GFPGANer
    t = time.time()
    model = GFPGANer(model_path=f"{MODELE}/twarze/GFPGANv1.4.pth", upscale=a.upscale, arch="clean",
                     channel_multiplier=2, bg_upsampler=tlo_esrgan(a.upscale) if a.tlo else None)
    print(f"model {time.time() - t:.2f} s")
    os.makedirs(a.wyjscie, exist_ok=True)
    bez_twarzy = 0
    for sciezka in a.zdjecia:
        obraz = cv2.imread(sciezka, cv2.IMREAD_COLOR)
        if obraz is None:
            print(f"{sciezka}: nie da się odczytać obrazu", file=sys.stderr)
            return 1
        t = time.time()
        _, twarze, wynik = model.enhance(obraz, has_aligned=False, only_center_face=a.srodkowa, paste_back=True)
        if a.mieszanie < 1.0:
            # GFPGAN v1.4 ignoruje parametr weight, więc siłę rekonstrukcji ustala mieszanie z oryginałem.
            oryginal = cv2.resize(obraz, (wynik.shape[1], wynik.shape[0]), interpolation=cv2.INTER_CUBIC)
            wynik = cv2.addWeighted(wynik, a.mieszanie, oryginal, 1.0 - a.mieszanie, 0)
        nazwa = os.path.splitext(os.path.basename(sciezka))[0]
        cv2.imwrite(os.path.join(a.wyjscie, f"{nazwa}.png"), wynik)
        if a.twarze:
            for i, twarz in enumerate(twarze):
                cv2.imwrite(os.path.join(a.wyjscie, f"{nazwa}_twarz{i}.png"), twarz)
        bez_twarzy += not twarze
        print(f"{nazwa}: twarzy {len(twarze)}, {time.time() - t:.2f} s, {wynik.shape[1]}x{wynik.shape[0]}")
    return 2 if bez_twarzy else 0


if __name__ == "__main__":
    sys.exit(main())
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-twarze` · danaco-id-0098 · plik `scripts/przywroc-twarze.py`
