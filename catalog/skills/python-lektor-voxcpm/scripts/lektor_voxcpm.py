#!/usr/bin/env python3
# skill: python-lektor-voxcpm
# danaco-id: danaco-id-0526
# program: python-lektor-voxcpm
# plik: scripts/lektor_voxcpm.py
"""Długi tekst -> jeden plik WAV 48 kHz z VoxCPM2 (CPU), zdanie po zdaniu, ze stałym ziarnem i mapą segmentów.

Użycie (środowisko python-lektor-voxcpm):
  python-lektor-voxcpm lektor_voxcpm.py tekst.txt wynik.wav [--opis "(Spokojny męski głos)"]
      [--probka probka.wav [--transkrypt "..."]] [--seed 7] [--kroki 10] [--pauza 0.35] [--napraw 3,5:11]

- tekst dzielony na zdania (. ! ? …); pusta linia to nowy akapit i dłuższa pauza; zdanie dłuższe niż --max-znakow
  jest dzielone na przecinku, średniku lub myślniku,
- to samo ziarno przed każdym zdaniem: powtarzalny wynik i spójna barwa przy opisie głosu,
- opis głosu jest doklejany na początku każdego zdania, inaczej barwa dryfuje,
- z brzegów segmentu usuwana jest cisza poniżej -50 dBFS (z zapasem 30 ms), więc pauzy między zdaniami wyznacza
  wyłącznie --pauza; --bez-przycinania wyłącza ten krok,
- każdy segment zapisany jest w WYNIK.segmenty/seg-NNN.wav; obok wyniku powstaje WYNIK.segmenty.tsv:
  nr, początek_s, koniec_s, ziarno, rms_dbfs, tekst,
- --napraw 3,5:11 generuje ponownie tylko segmenty 3 (ziarno --seed) i 5 (ziarno 11), reszta pochodzi z zapisu;
  tekst segmentu można zmienić w pliku wejściowym, liczba segmentów musi pozostać ta sama,
- --wyrownaj podnosi lub zmniejsza segmenty do mediany poziomu mowy (najwyżej o 4 dB).
Liczby, skróty i nazwy obce przygotuj wcześniej skryptem przygotuj_tekst.py.
"""
import argparse
import re
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf
import torch

PROG_CISZY_DBFS = -50.0
OKNO_S = 0.02
ZAPAS_S = 0.03
MAKS_KOREKTA_DB = 4.0


def dziel_zdanie(zdanie, limit):
    if len(zdanie) <= limit:
        return [zdanie]
    kawalki, reszta = [], zdanie
    while len(reszta) > limit:
        miejsca = [m.end() for m in re.finditer(r"[;:,—–]\s+", reszta[:limit])]
        ciecie = miejsca[-1] if miejsca else reszta.rfind(" ", 0, limit) + 1 or limit
        kawalki.append(reszta[:ciecie].strip())
        reszta = reszta[ciecie:].strip()
    return kawalki + [reszta] if reszta else kawalki


def podziel(tekst, limit):
    """Lista (tekst segmentu, czy_koniec_akapitu)."""
    wynik = []
    akapity = [p.strip() for p in re.split(r"\n\s*\n", tekst.strip()) if p.strip()]
    for akapit in akapity:
        zdania = []
        for z in re.split(r"(?<=[.!?…])\s+", " ".join(akapit.split())):
            if z.strip():
                zdania += dziel_zdanie(z.strip(), limit)
        wynik += [(z, i == len(zdania) - 1) for i, z in enumerate(zdania)]
    return wynik


def przytnij(w, sr):
    okno = int(OKNO_S * sr)
    n = len(w) // okno * okno
    if not n:
        return w
    rms = 20 * np.log10(np.sqrt((w[:n].reshape(-1, okno) ** 2).mean(axis=1)) + 1e-9)
    glosne = np.where(rms > PROG_CISZY_DBFS)[0]
    if not len(glosne):
        return w
    zapas = int(ZAPAS_S * sr)
    return w[max(0, glosne[0] * okno - zapas): min(len(w), (glosne[-1] + 1) * okno + zapas)]


def poziom_mowy_dbfs(w, sr):
    okno = int(OKNO_S * sr)
    n = len(w) // okno * okno
    ramki = w[:n].reshape(-1, okno)
    rms = np.sqrt((ramki ** 2).mean(axis=1))
    czynne = rms[20 * np.log10(rms + 1e-9) > PROG_CISZY_DBFS]
    return float(20 * np.log10(np.sqrt((czynne ** 2).mean()) + 1e-9)) if len(czynne) else -90.0


def main():
    p = argparse.ArgumentParser(description="Lektor VoxCPM2: długi tekst zdanie po zdaniu")
    p.add_argument("tekst")
    p.add_argument("wynik")
    p.add_argument("--opis", default="")
    p.add_argument("--probka")
    p.add_argument("--transkrypt")
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--kroki", type=int, default=10)
    p.add_argument("--cfg", type=float, default=2.0)
    p.add_argument("--pauza", type=float, default=0.35)
    p.add_argument("--max-znakow", type=int, default=240)
    p.add_argument("--napraw", default="")
    p.add_argument("--bez-przycinania", action="store_true")
    p.add_argument("--wyrownaj", action="store_true")
    a = p.parse_args()

    tekst = Path(a.tekst).read_text(encoding="utf-8").strip()
    if re.search(r"\d|[%€$°]|\b(zł|ul|nr)\b\.?", tekst):
        print("UWAGA: tekst zawiera cyfry, symbole albo skróty - przygotuj go skryptem przygotuj_tekst.py",
              file=sys.stderr)
    segmenty = podziel(tekst, a.max_znakow)
    katalog = Path(re.sub(r"\.wav$", "", a.wynik) + ".segmenty")
    katalog.mkdir(exist_ok=True)
    naprawa = {}
    for czesc in filter(None, a.napraw.split(",")):
        nr, _, ziarno = czesc.partition(":")
        naprawa[int(nr)] = int(ziarno) if ziarno else a.seed
    zapis_ziaren = {}
    plik_ziaren = katalog / "ziarna.tsv"
    if naprawa:
        if not plik_ziaren.exists():
            sys.exit("Brak zapisu segmentów: najpierw wykonaj pełną syntezę bez --napraw")
        for linia in plik_ziaren.read_text(encoding="utf-8").splitlines():
            nr, ziarno, _ = linia.split("\t", 2)
            zapis_ziaren[int(nr)] = int(ziarno)
        if len(zapis_ziaren) != len(segmenty):
            sys.exit(f"Liczba segmentów zmieniła się ({len(zapis_ziaren)} -> {len(segmenty)}): wykonaj pełną syntezę")
        brak = [n for n in naprawa if not 1 <= n <= len(segmenty)]
        if brak:
            sys.exit(f"Segmenty spoza zakresu 1-{len(segmenty)}: {brak}")

    do_wykonania = [n for n in range(1, len(segmenty) + 1) if not naprawa or n in naprawa]
    m = sr = None
    if do_wykonania:
        from voxcpm import VoxCPM
        m = VoxCPM.from_pretrained("/danaco-nexus/danaco-programs/models/lektor/voxcpm2", load_denoiser=False,
                                   local_files_only=True, device="cpu", optimize=False)
        sr = m.tts_model.sample_rate
    kw = dict(cfg_value=a.cfg, inference_timesteps=a.kroki)
    if a.probka:
        kw["reference_wav_path"] = a.probka
        if a.transkrypt:
            kw.update(prompt_wav_path=a.probka, prompt_text=a.transkrypt)

    nagrania, ziarna = {}, {}
    for nr in range(1, len(segmenty) + 1):
        plik = katalog / f"seg-{nr:03d}.wav"
        if nr in do_wykonania:
            ziarno = naprawa.get(nr, a.seed)
            torch.manual_seed(ziarno)
            t = time.time()
            w = m.generate(text=f"{a.opis}{segmenty[nr - 1][0]}", **kw).astype(np.float32)
            print(f"[{nr}/{len(segmenty)}] {len(w) / sr:.2f} s audio w {time.time() - t:.1f} s: "
                  f"{segmenty[nr - 1][0][:60]}", file=sys.stderr)
            sf.write(plik, w, sr, subtype="PCM_16")
            ziarna[nr] = ziarno
        else:
            w, sr = sf.read(plik, dtype="float32")
            ziarna[nr] = zapis_ziaren[nr]
        nagrania[nr] = w if a.bez_przycinania else przytnij(w, sr)

    poziomy = {nr: poziom_mowy_dbfs(w, sr) for nr, w in nagrania.items()}
    mediana = float(np.median(list(poziomy.values())))
    for nr, poziom in poziomy.items():
        if abs(poziom - mediana) > 3:
            print(f"UWAGA: segment {nr} różni się o {poziom - mediana:+.1f} dB od mediany poziomu mowy", file=sys.stderr)
        if a.wyrownaj:
            korekta = float(np.clip(mediana - poziom, -MAKS_KOREKTA_DB, MAKS_KOREKTA_DB))
            nagrania[nr] = nagrania[nr] * 10 ** (korekta / 20)
            poziomy[nr] = poziom + korekta

    czesci, wiersze, t0 = [], [], 0.0
    for nr, (zdanie, koniec_akapitu) in enumerate(segmenty, 1):
        w = nagrania[nr]
        wiersze.append((nr, t0, t0 + len(w) / sr, ziarna[nr], poziomy[nr], zdanie))
        pauza = a.pauza * (2.5 if koniec_akapitu and nr < len(segmenty) else 1)
        czesci += [w, np.zeros(int(sr * pauza), np.float32)]
        t0 += len(w) / sr + pauza
    sf.write(a.wynik, np.concatenate(czesci), sr, subtype="PCM_16")
    plik_ziaren.write_text("".join(f"{r[0]}\t{r[3]}\t{r[5]}\n" for r in wiersze), encoding="utf-8")
    with open(re.sub(r"\.wav$", "", a.wynik) + ".segmenty.tsv", "w", encoding="utf-8") as f:
        for r in wiersze:
            f.write(f"{r[0]}\t{r[1]:.2f}\t{r[2]:.2f}\t{r[3]}\t{r[4]:.1f}\t{r[5]}\n")
    print(f"zapisano {a.wynik}: {t0:.1f} s, {len(segmenty)} segmentów", file=sys.stderr)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-lektor-voxcpm` · danaco-id-0526 · plik `scripts/lektor_voxcpm.py`
