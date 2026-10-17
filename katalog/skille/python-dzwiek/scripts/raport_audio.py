#!/usr/bin/env python3
# skill: python-dzwiek
# danaco-id: danaco-id-0520
# program: python-dzwiek
# plik: scripts/raport_audio.py
"""raport_audio.py PLIK [PLIK...] [--json] - raport techniczny nagrania przed dostawą.

Mierzy: długość, częstotliwość, kanały, głośność zintegrowaną (LUFS, ITU-R BS.1770 przez pyloudnorm),
szczyt próbkowy i szczyt prawdziwy (true peak, nadpróbkowanie 4x), liczbę próbek obciętych (|x| >= 0,999),
składową stałą (DC), poziom tła (RMS najcichszych 10% okien 50 ms), zakres głośności LRA (z pomiaru
krótkookresowego 3 s, percentyle 10-95 jak EBU Tech 3342, w uproszczeniu) i korelację kanałów stereo.
Uruchamiaj interpreterem środowiska: python-dzwiek raport_audio.py plik.wav [--json]
"""
import json
import sys

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy.signal import resample_poly


def db(x):
    return float(20 * np.log10(max(float(x), 1e-12)))


def raport(sciezka):
    try:
        dane, sr = sf.read(sciezka, always_2d=True, dtype="float64")
    except Exception:  # MP3/M4A itp.: dekodowanie przez librosa (audioread/ffmpeg)
        import librosa
        y, sr = librosa.load(sciezka, sr=None, mono=False)
        dane = np.atleast_2d(y).T
    n, kan = dane.shape
    miernik = pyln.Meter(sr)
    lufs = miernik.integrated_loudness(dane)
    # krótkookresowa głośność (okno 3 s, krok 1 s) -> LRA w uproszczeniu
    st = []
    for p in range(0, max(1, n - 3 * sr), sr):
        okno = dane[p:p + 3 * sr]
        if len(okno) >= 3 * sr:
            v = miernik.integrated_loudness(okno)
            if np.isfinite(v) and v > -70:
                st.append(v)
    st = np.array(st)
    if len(st) > 2:
        st = st[st > (lufs - 20)]  # kontrola względna -20 LU
        lra = float(np.percentile(st, 95) - np.percentile(st, 10)) if len(st) > 2 else None
    else:
        lra = None
    szczyt = float(np.max(np.abs(dane)))
    tp = float(np.max(np.abs(resample_poly(dane, 4, 1, axis=0))))
    obciete = int(np.sum(np.abs(dane) >= 0.999))
    dc = [float(np.mean(dane[:, k])) for k in range(kan)]
    w = int(0.05 * sr)
    mono = dane.mean(axis=1)
    rms_okien = np.sqrt(np.mean(mono[: len(mono) // w * w].reshape(-1, w) ** 2, axis=1))
    tlo = db(np.mean(np.sort(rms_okien)[: max(1, len(rms_okien) // 10)]))
    kor = float(np.corrcoef(dane[:, 0], dane[:, 1])[0, 1]) if kan == 2 else None
    return {
        "plik": sciezka, "sekundy": round(n / sr, 2), "sr": sr, "kanaly": kan,
        "lufs": round(lufs, 1), "lra_lu": None if lra is None else round(lra, 1),
        "szczyt_dbfs": round(db(szczyt), 2), "true_peak_dbtp": round(db(tp), 2),
        "probki_obciete": obciete, "dc": [round(x, 5) for x in dc],
        "tlo_dbfs": round(tlo, 1), "korelacja_lr": None if kor is None else round(kor, 3),
    }


def ocena(r, cel=-14.0, tp_max=-1.0):
    uwagi = []
    if abs(r["lufs"] - cel) > 1.0:
        uwagi.append(f"głośność {r['lufs']} LUFS poza celem {cel}±1")
    if r["true_peak_dbtp"] > tp_max:
        uwagi.append(f"true peak {r['true_peak_dbtp']} dBTP > {tp_max}")
    if r["probki_obciete"] > 0:
        uwagi.append(f"{r['probki_obciete']} próbek obciętych")
    if any(abs(x) > 0.005 for x in r["dc"]):
        uwagi.append("składowa stała > 0,005")
    if r["korelacja_lr"] is not None and r["korelacja_lr"] < -0.1:
        uwagi.append("ujemna korelacja L/P - problem fazy, mono się wygasi")
    return uwagi or ["OK"]


if __name__ == "__main__":
    pliki = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not pliki:
        sys.exit(__doc__)
    for p in pliki:
        r = raport(p)
        if "--json" in sys.argv:
            print(json.dumps(r, ensure_ascii=False))
        else:
            print(r["plik"])
            for k, v in r.items():
                if k != "plik":
                    print(f"  {k:16} {v}")
            print("  ocena (-14 LUFS, -1 dBTP):", "; ".join(ocena(r)))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-dzwiek` · danaco-id-0520 · plik `scripts/raport_audio.py`
