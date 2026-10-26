#!/usr/bin/env python3
# skill: python-lektor-voxcpm
# danaco-id: danaco-id-0526
# program: python-lektor-voxcpm
# plik: scripts/ocena_mowy.py
"""Miary wariantów mowy: zgodność z tekstem (WER, CER), polskie znaki, tempo, pauzy, głośność, audiobox.

Użycie: python-dzwiek ocena_mowy.py warianty.tsv KATALOG_WAV KATALOG_TRANSKRYPCJI AUDIOBOX.json
Zwykle wywołuje ją ocena_wariantow.sh. Wzorzec porównania to kolumna 3 (tekst) pliku warianty.tsv albo, gdy istnieje,
kolumna 7 (wzorzec: tekst z liczbami zapisanymi tak, jak zapisze je transkrypcja). Kolumny TSV: nazwa, opis, tekst,
ziarno, próbka, transkrypcja, wzorzec.
Normalizacja WER i CER: małe litery, bez interpunkcji; polskie znaki zostają, bo ich utrata jest wadą wymowy.
Kolumna cyfry_w_transkrypcji liczy liczby zapisane cyframi w rozpoznanym tekście: WhisperX pisze „20 lat” za „dwudziestu lat”,
co WER liczy jako błąd, więc przy wartości większej od zera podaj w kolumnie 7 wzorzec z cyframi albo odejmij te błędy.
"""
import csv
import json
import re
import sys
import unicodedata
from pathlib import Path

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy.signal import resample_poly

PROG_CISZY_DBFS = -50.0
OKNO_S = 0.02
ZNAKI_PL = set("ąćęłńóśźż")


def slowa(tekst):
    return re.findall(r"[^\W_]+", tekst.lower())


def bez_znakow(s):
    pozostale = s.replace("ł", "l")
    return "".join(c for c in unicodedata.normalize("NFD", pozostale) if unicodedata.category(c) != "Mn")


def edycja(a, b):
    """Odległość Levenshteina i lista operacji (wzorzec, wynik) po dopasowaniu słów."""
    n, m = len(a), len(b)
    d = np.zeros((n + 1, m + 1), dtype=int)
    d[:, 0] = np.arange(n + 1)
    d[0, :] = np.arange(m + 1)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (a[i - 1] != b[j - 1]))
    pary, i, j = [], n, m
    while i or j:
        if i and j and d[i, j] == d[i - 1, j - 1] + (a[i - 1] != b[j - 1]):
            pary.append((a[i - 1], b[j - 1])); i -= 1; j -= 1
        elif i and d[i, j] == d[i - 1, j] + 1:
            pary.append((a[i - 1], None)); i -= 1
        else:
            pary.append((None, b[j - 1])); j -= 1
    return int(d[n, m]), pary[::-1]


def cer(wzorzec, wynik):
    a, b = "".join(slowa(wzorzec)), "".join(slowa(wynik))
    if not a:
        return 0.0
    poprzedni = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        biezacy = [i] + [0] * len(b)
        for j in range(1, len(b) + 1):
            biezacy[j] = min(poprzedni[j] + 1, biezacy[j - 1] + 1, poprzedni[j - 1] + (a[i - 1] != b[j - 1]))
        poprzedni = biezacy
    return 100.0 * poprzedni[-1] / len(a)


def miary_dzwieku(sciezka):
    x, sr = sf.read(sciezka, always_2d=True)
    mono = x.mean(axis=1)
    okno = int(OKNO_S * sr)
    ramki = mono[: len(mono) // okno * okno].reshape(-1, okno)
    rms = 20 * np.log10(np.sqrt((ramki ** 2).mean(axis=1)) + 1e-9)
    glosne = np.where(rms > PROG_CISZY_DBFS)[0]
    if not len(glosne):
        return {"dlugosc_s": len(mono) / sr, "lufs": None, "true_peak": None, "poczatek_ciszy_s": None,
                "koniec_ciszy_s": None, "najdluzsza_pauza_s": None, "czas_mowy_s": 0.0, "obciete": 0}
    pierwsza, ostatnia = glosne[0], glosne[-1]
    wewnatrz = rms[pierwsza:ostatnia + 1] <= PROG_CISZY_DBFS
    najdluzsza = biezaca = 0
    for cicho in wewnatrz:
        biezaca = biezaca + 1 if cicho else 0
        najdluzsza = max(najdluzsza, biezaca)
    tp = 20 * np.log10(np.max(np.abs(resample_poly(x, 4, 1, axis=0))) + 1e-12)
    return {"dlugosc_s": len(mono) / sr, "lufs": pyln.Meter(sr).integrated_loudness(x), "true_peak": tp,
            "poczatek_ciszy_s": pierwsza * OKNO_S, "koniec_ciszy_s": (len(rms) - 1 - ostatnia) * OKNO_S,
            "najdluzsza_pauza_s": najdluzsza * OKNO_S, "czas_mowy_s": (ostatnia - pierwsza + 1) * OKNO_S,
            "obciete": int((np.abs(x) >= 0.999).sum())}


def main():
    if len(sys.argv) != 5:
        sys.exit("Użycie: ocena_mowy.py warianty.tsv KATALOG_WAV KATALOG_TRANSKRYPCJI AUDIOBOX.json")
    tsv, katalog_wav, katalog_txt, audiobox_json = sys.argv[1:]
    audiobox = {Path(w["plik"]).stem: w for w in json.load(open(audiobox_json))} if Path(audiobox_json).exists() else {}
    wzorce = {}
    with open(tsv, encoding="utf-8") as plik:
        for w in csv.reader((l for l in plik if l.strip() and not l.startswith("#")), delimiter="\t"):
            w = (w + [""] * 7)[:7]
            if w[0] != "nazwa":
                wzorce[w[0]] = (w[6] or w[2], w[3])
    naglowek = ["wariant", "WER", "CER", "znaki_pl", "znaki_pl_bledy", "cyfry_w_transkrypcji", "znaki_na_s", "dlugosc_s", "pauza_max_s",
                "cisza_poczatek_s", "cisza_koniec_s", "lufs", "true_peak", "obciete", "CE", "PQ", "CU", "PC"]
    print("\t".join(naglowek))
    for wav in sorted(Path(katalog_wav).glob("*.wav")):
        nazwa = wav.stem
        podstawa = nazwa
        if podstawa not in wzorce:
            kandydaci = [k for k in wzorce if podstawa.startswith(k + "-s")]
            if not kandydaci:
                print(f"{nazwa}\tbrak wiersza w warianty.tsv", file=sys.stderr)
                continue
            podstawa = kandydaci[0]
        wzorzec = wzorce[podstawa][0]
        plik_txt = Path(katalog_txt) / f"{nazwa}.txt"
        rozpoznany = plik_txt.read_text(encoding="utf-8") if plik_txt.exists() else ""
        a, b = slowa(wzorzec), slowa(rozpoznany)
        bledy, pary = edycja(a, b)
        pl = [(w, r) for w, r in pary if w and any(c in ZNAKI_PL for c in w)]
        zle = [f"{w}>{r or '-'}" for w, r in pl if w != r]
        znaki_pl = 100.0 * (len(pl) - len(zle)) / len(pl) if pl else None
        d = miary_dzwieku(wav)
        ab = audiobox.get(nazwa, {})
        tempo = len("".join(a)) / d["czas_mowy_s"] if d["czas_mowy_s"] else None

        def f(v, miejsca=1):
            return "" if v is None else f"{v:.{miejsca}f}"
        print("\t".join([nazwa, f(100.0 * bledy / len(a) if a else 0), f(cer(wzorzec, rozpoznany)), f(znaki_pl, 0),
                         ",".join(zle), str(len(re.findall(r"\d+", rozpoznany))), f(tempo), f(d["dlugosc_s"], 2), f(d["najdluzsza_pauza_s"], 2),
                         f(d["poczatek_ciszy_s"], 2), f(d["koniec_ciszy_s"], 2), f(d["lufs"]), f(d["true_peak"], 2),
                         str(d["obciete"]), f(ab.get("CE"), 2), f(ab.get("PQ"), 2), f(ab.get("CU"), 2),
                         f(ab.get("PC"), 2)]))


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-lektor-voxcpm` · danaco-id-0526 · plik `scripts/ocena_mowy.py`
