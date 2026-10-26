# skill: python-stable-audio
# danaco-id: danaco-id-0528
# program: python-stable-audio
# plik: scripts/generuj.py
"""generuj.py MODEL zadania.tsv - jedno wczytanie modelu, wiele generacji, zapis WAV float 44,1 kHz do bieżącego katalogu.

Wiersz zadań (TAB): nazwa, opis, opis_negatywny (pusty), sekundy, kroki, cfg, ziarno
i opcjonalnie: tryb, źródło, a, b. Tryb: tekst (domyślny), init (źródło, a = poziom szumu 0-1),
inpaint (źródło, a = początek okna w s, b = koniec okna w s; koniec większy niż długość źródła przedłuża nagranie).
Linie zaczynające się od # i puste są pomijane. Czasy generacji idą na stdout, żeby planować budżet serii."""
import sys
import time

import soundfile as sf
import torch
from stable_audio_3 import StableAudioModel


def wczytaj(sciezka):
    dane, sr = sf.read(sciezka, dtype="float32", always_2d=True)
    return sr, torch.from_numpy(dane.T.copy())


def main():
    if len(sys.argv) != 3:
        sys.exit("Użycie: generuj.py MODEL zadania.tsv")
    t0 = time.time()
    model = StableAudioModel.from_pretrained(sys.argv[1], device="cpu")
    print(f"model {time.time() - t0:.1f} s", flush=True)
    for wiersz in open(sys.argv[2], encoding="utf-8"):
        if not wiersz.strip() or wiersz.startswith("#"):
            continue
        pola = wiersz.rstrip("\n").split("\t")
        pola += [""] * (11 - len(pola))
        nazwa, opis, negatywny, sek, kroki, cfg, ziarno, tryb, zrodlo, a, b = pola[:11]
        argumenty = dict(prompt=opis, negative_prompt=negatywny or None, duration=float(sek), steps=int(kroki),
                         cfg_scale=float(cfg), seed=int(ziarno))
        if tryb == "init":
            argumenty.update(init_audio=wczytaj(zrodlo), init_noise_level=float(a))
        elif tryb == "inpaint":
            argumenty.update(inpaint_audio=wczytaj(zrodlo), inpaint_mask_start_seconds=float(a),
                             inpaint_mask_end_seconds=float(b))
        elif tryb not in ("", "tekst"):
            sys.exit(f"Nieznany tryb: {tryb}")
        t = time.time()
        wynik = model.generate(**argumenty)
        wynik = wynik[0] if wynik.dim() == 3 else wynik
        sf.write(f"{nazwa}.wav", wynik.float().cpu().numpy().T, 44100, subtype="FLOAT")
        print(f"{nazwa}: {time.time() - t:.1f} s, {wynik.shape[-1] / 44100:.2f} s audio", flush=True)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-stable-audio` · danaco-id-0528 · plik `scripts/generuj.py`
