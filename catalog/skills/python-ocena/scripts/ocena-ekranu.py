#!/usr/bin/env python3
# skill: python-ocena
# danaco-id: danaco-id-0985
# program: python-ocena
# plik: scripts/ocena-ekranu.py
"""Pomiary zrzutu ekranu: uwaga widza na nagłówku i przycisku (UNISAL), skala pisma, przyciski, kolory, kontrast tekstu, oddech.

Opcja --rodzaj landing|aplikacja (domyślnie landing) wybiera zestaw reguł w kolumnie uwagi: kontrast, kolory, przyciski, hierarchia, pustka,
przepelnienie. Progi i ich pomiar: references/progi.md. Kod wyjścia: 0 brak uwag, 1 są uwagi, 2 błąd użycia.

Wejście: PNG ze scripts/zrzut-ramki.mjs (obok niego plik .json z ramkami). Wynik: TSV na stdout.
Bez pliku .json liczone są tylko miary pikselowe (kolory, oddech, krawędzie, kontrast bez ramek tekstu).
"""
import colorsys
import json
import os
import shutil
import subprocess
import sys
import tempfile
from statistics import median

import numpy as np
from PIL import Image
from scipy import ndimage

UNISAL = "/danaco-nexus/danaco-programs/images/unisal/program/run.py"
PROGI = {
    "kontrast_odpada": 3.0, "kontrast_sprawdz": 4.5, "kolory_akcentu": 3, "przyciski_landing": 4,
    "skala_pisma_landing_1280": 3.0, "skala_pisma_minimum": 1.6, "oddech_pusta": 0.85, "przepelnienie_px": 0,
}
KOLUMNY = [
    "plik", "uwaga_naglowek", "uwaga_cta", "skupienie_uwagi", "skala_pisma", "przyciski", "kolory_akcentu",
    "kontrast_p10", "tekst_ponizej_4_5", "oddech", "krawedzie", "przepelnienie_px", "uwagi",
]


def mapy_uwagi(sciezki):
    """Jedno uruchomienie UNISAL dla wszystkich zrzutów; zwraca {plik: tablica 0..1}."""
    katalog = tempfile.mkdtemp(prefix="uwaga-", dir=os.environ.get("TMPDIR"))
    try:
        os.makedirs(f"{katalog}/images")
        nazwy = {}
        for i, s in enumerate(sciezki):
            nazwa = f"{i:04d}.png"
            Image.open(s).convert("RGB").save(f"{katalog}/images/{nazwa}")
            nazwy[s] = nazwa
        przebieg = subprocess.run(
            [sys.executable, UNISAL, "predictions_from_folder", "--folder_path", katalog, "--is_video", "False"],
            capture_output=True, text=True, env={**os.environ, "OMP_NUM_THREADS": "4"})
        if przebieg.returncode != 0:
            sys.exit(f"UNISAL: {przebieg.stderr[-400:]}")
        wynik = {}
        for s, nazwa in nazwy.items():
            m = np.asarray(Image.open(f"{katalog}/saliency/{nazwa}").convert("L"), dtype=float)
            wynik[s] = m / (m.max() or 1)
        return wynik
    finally:
        shutil.rmtree(katalog, ignore_errors=True)


def luminancja(rgb):
    a = rgb / 255.0
    a = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def kontrast_ramki(rgb, ramka):
    x, y, w, h = ramka
    kadr = rgb[max(y, 0):y + h, max(x, 0):x + w]
    if kadr.size == 0:
        return None
    lum = luminancja(kadr).ravel()
    tlo = np.median(lum)
    lo, hi = np.percentile(lum, 2), np.percentile(lum, 98)
    tekst = lo if abs(lo - tlo) > abs(hi - tlo) else hi
    jasny, ciemny = max(tekst, tlo), min(tekst, tlo)
    return (jasny + 0.05) / (ciemny + 0.05)


def srednia_w(mapa, ramka):
    x, y, w, h = ramka
    kadr = mapa[max(y, 0):y + h, max(x, 0):x + w]
    return float(kadr.mean()) if kadr.size else None


def kolory_akcentu(rgb):
    """Liczba odcieni (co 30 stopni) o nasyceniu powyżej 0,3, zajmujących co najmniej 1,5% powierzchni."""
    male = rgb[::4, ::4].reshape(-1, 3) / 255.0
    hsv = np.array([colorsys.rgb_to_hsv(*p) for p in male[::3]])
    nasycone = hsv[(hsv[:, 1] > 0.3) & (hsv[:, 2] > 0.25)]
    if len(nasycone) == 0:
        return 0
    zlicz = np.bincount((nasycone[:, 0] * 12).astype(int) % 12, minlength=12) / len(hsv)
    return int((zlicz >= 0.015).sum())


def oddech(rgb):
    """Udział komórek 24 x 24 px bez treści (odchylenie jasności poniżej 2 na 255)."""
    szare = rgb.mean(axis=2)
    h, w = (szare.shape[0] // 24) * 24, (szare.shape[1] // 24) * 24
    komorki = szare[:h, :w].reshape(h // 24, 24, w // 24, 24).std(axis=(1, 3))
    return float((komorki < 2).mean())


def krawedzie(rgb):
    szare = rgb.mean(axis=2)
    g = np.hypot(ndimage.sobel(szare, 0), ndimage.sobel(szare, 1))
    return float((g > 80).mean())


def mierz(sciezka, mapa):
    rgb = np.asarray(Image.open(sciezka).convert("RGB"))
    opis = sciezka[:-4] + ".json"
    ramki = json.load(open(opis)) if os.path.exists(opis) else {}
    srednia = float(mapa.mean()) or 1e-9
    w = {k: "" for k in KOLUMNY + ["szerokosc"]}
    w["plik"] = os.path.basename(sciezka)
    w["szerokosc"] = str(ramki.get("szer", ""))
    for klucz, kol in (("naglowek", "uwaga_naglowek"), ("cta", "uwaga_cta")):
        if ramki.get(klucz):
            w[kol] = f"{srednia_w(mapa, ramki[klucz]) / srednia:.2f}"
    cele = [ramki[k] for k in ("naglowek", "cta") if ramki.get(k)]
    if cele:
        maska = np.zeros(mapa.shape, bool)
        for x, y, ww, hh in cele:
            maska[max(y, 0):y + hh, max(x, 0):x + ww] = True
        prog = np.percentile(mapa, 90)
        gorace = mapa >= prog
        w["skupienie_uwagi"] = f"{(gorace & maska).sum() / max(gorace.sum(), 1):.2f}"
    if ramki.get("pismo"):
        rozmiary = [(p, z) for p, z in ramki["pismo"] if z > 0]
        tekst_glowny = median([p for p, z in rozmiary for _ in range(min(z, 60))])
        w["skala_pisma"] = f"{max(p for p, _ in rozmiary) / tekst_glowny:.2f}"
    if "przyciski" in ramki:
        w["przyciski"] = str(len(ramki["przyciski"]))
    w["kolory_akcentu"] = str(kolory_akcentu(rgb))
    kontrasty = [c for c in (kontrast_ramki(rgb, r) for r in ramki.get("teksty", [])) if c]
    if kontrasty:
        w["kontrast_p10"] = f"{np.percentile(kontrasty, 10):.2f}"
        w["tekst_ponizej_4_5"] = f"{np.mean([c < 4.5 for c in kontrasty]):.2f}"
    if "przepelnienie" in ramki:
        w["przepelnienie_px"] = str(int(ramki["przepelnienie"]))
    w["oddech"] = f"{oddech(rgb):.2f}"
    w["krawedzie"] = f"{krawedzie(rgb):.3f}"
    return w


def uwagi(w, rodzaj):
    liczba = lambda k: float(w[k]) if w[k] != "" else None
    wynik = []
    kontrast = liczba("kontrast_p10")
    if kontrast is not None and kontrast < PROGI["kontrast_odpada"]:
        wynik.append("kontrast")
    elif kontrast is not None and kontrast < PROGI["kontrast_sprawdz"]:
        wynik.append("kontrast-sprawdz-w-DOM")
    if liczba("kolory_akcentu") is not None and liczba("kolory_akcentu") >= PROGI["kolory_akcentu"]:
        wynik.append("kolory")
    if rodzaj == "landing" and liczba("przyciski") is not None and liczba("przyciski") >= PROGI["przyciski_landing"]:
        wynik.append("przyciski")
    skala = liczba("skala_pisma")
    if skala is not None and (skala < PROGI["skala_pisma_minimum"] or (
            rodzaj == "landing" and w["szerokosc"] == "1280" and skala < PROGI["skala_pisma_landing_1280"])):
        wynik.append("hierarchia")
    if liczba("oddech") is not None and liczba("oddech") > PROGI["oddech_pusta"]:
        wynik.append("pustka")
    if liczba("przepelnienie_px") is not None and liczba("przepelnienie_px") > PROGI["przepelnienie_px"]:
        wynik.append("przepelnienie")
    return ",".join(wynik) if wynik else "-"


def main():
    argumenty = [a for a in sys.argv[1:] if not a.startswith("--")]
    rodzaj = "landing"
    if "--rodzaj" in sys.argv:
        rodzaj = sys.argv[sys.argv.index("--rodzaj") + 1]
        argumenty.remove(rodzaj)
    if not argumenty or rodzaj not in ("landing", "aplikacja"):
        sys.exit("Użycie: python-ocena ocena-ekranu.py ZRZUT.png [ZRZUT.png …] [--rodzaj landing|aplikacja]")
    mapy = mapy_uwagi(argumenty)
    print("\t".join(KOLUMNY))
    z_uwagami = False
    for s in argumenty:
        w = mierz(s, mapy[s])
        w["uwagi"] = uwagi(w, rodzaj)
        z_uwagami = z_uwagami or w["uwagi"] != "-"
        print("\t".join(w[k] for k in KOLUMNY))
    sys.exit(1 if z_uwagami else 0)


if __name__ == "__main__":
    main()

# ---
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-ocena` · danaco-id: danaco-id-0985 · plik `scripts/ocena-ekranu.py`
