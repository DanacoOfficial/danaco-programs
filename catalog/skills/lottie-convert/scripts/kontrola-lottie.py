#!/usr/bin/env python3
# skill: lottie-convert
# danaco-id: danaco-id-1141
# program: lottie-convert
# plik: scripts/kontrola-lottie.py
"""Audyt pliku Lottie (JSON) pod kątem zgodności z odtwarzaczami i wagi + opcjonalne odchudzenie.

Użycie:
  python3 kontrola-lottie.py ANIM.json                    # raport
  python3 kontrola-lottie.py ANIM.json --zaokraglij 2 -o ANIM.min.json
        # zaokrągla liczby do N miejsc po przecinku, usuwa nazwy (nm) i puste pola, sprawdza render
        # przed/po na 3 klatkach (lottie-convert) – RMSE musi zostać < 0,5%

Ostrzega o funkcjach, które działają tylko w części odtwarzaczy (wg list obsługi lottie-web,
lottie-android, lottie-ios, rlottie/Telegram): wyrażenia (expressions), efekty warstw, merge paths,
warstwy tekstowe (zależne od fontów), osadzone rastry, maski i matowanie (koszt wydajności), 3D.
"""
import argparse
import gzip
import json
import os
import re
import subprocess
import sys
import tempfile

TYPY_WARSTW = {0: "precomp", 1: "solid", 2: "obraz", 3: "null", 4: "kształty", 5: "tekst", 6: "audio", 13: "kamera"}


def chodz(o, f):
    if isinstance(o, dict):
        f(o)
        for v in o.values():
            chodz(v, f)
    elif isinstance(o, list):
        for v in o:
            chodz(v, f)


def zaokraglij(o, n):
    if isinstance(o, float):
        r = round(o, n)
        return int(r) if r == int(r) else r
    if isinstance(o, list):
        return [zaokraglij(v, n) for v in o]
    if isinstance(o, dict):
        # nm/mn – nazwy z edytora (nieużywane przez odtwarzacze); fonty wiąże fName, nie nm
        return {k: zaokraglij(v, n) for k, v in o.items() if k not in ("nm", "mn")}
    return o


def raport(d, sciezka):
    licz = {"wyrazenia": 0, "efekty": 0, "maski": 0, "matowanie": 0, "merge": 0, "klucze": 0,
            "gradienty": 0, "trim": 0, "kształty": 0}
    warstwy = {}

    def f(o):
        if "x" in o and isinstance(o.get("x"), str) and ("a" in o or "k" in o):
            licz["wyrazenia"] += 1
        if o.get("ef"):
            licz["efekty"] += len(o["ef"])
        if o.get("masksProperties"):
            licz["maski"] += len(o["masksProperties"])
        if o.get("tt"):
            licz["matowanie"] += 1
        t = o.get("ty")
        if t == "mm":
            licz["merge"] += 1
        if t in ("gf", "gs"):
            licz["gradienty"] += 1
        if t == "tm":
            licz["trim"] += 1
        if t in ("sh", "rc", "el", "sr"):
            licz["kształty"] += 1
        k = o.get("k")
        if isinstance(k, list) and k and isinstance(k[0], dict) and "t" in k[0]:
            licz["klucze"] += len(k)   # właściwość animowana (starsze pliki nie mają pola "a")

    chodz(d, f)
    for w in d.get("layers", []):
        warstwy[TYPY_WARSTW.get(w.get("ty"), w.get("ty"))] = warstwy.get(TYPY_WARSTW.get(w.get("ty"), w.get("ty")), 0) + 1
    obrazy = [a for a in d.get("assets", []) if "p" in a and "w" in a]
    osadzone = [a for a in obrazy if str(a.get("p", "")).startswith("data:")]
    surowy = os.path.getsize(sciezka)
    gz = len(gzip.compress(open(sciezka, "rb").read(), 9))
    tekst = open(sciezka, encoding="utf-8").read()
    dlugie = len(re.findall(r"\d+\.\d{4,}", tekst))
    fr, ip, op = d.get("fr"), d.get("ip"), d.get("op")
    print(f"wersja {d.get('v')} | {d.get('w')}×{d.get('h')} | {fr} fps | klatki {ip}–{op} ({(op - ip) / fr:.2f} s)")
    print(f"warstwy: {warstwy} | kształty {licz['kształty']}, klucze {licz['klucze']}, gradienty {licz['gradienty']}, trim {licz['trim']}")
    print(f"rozmiar: {surowy} B, gzip -9: {gz} B; liczb z ≥ 4 miejscami po przecinku: {dlugie}")
    ost = []
    if licz["wyrazenia"]:
        ost.append(f"{licz['wyrazenia']} wyrażeń (expressions) – działają tylko w lottie-web; Android/iOS/rlottie je pomijają")
    if licz["efekty"]:
        ost.append(f"{licz['efekty']} efektów warstw – większość odtwarzaczy ich nie renderuje")
    if licz["merge"]:
        ost.append(f"{licz['merge']} merge paths – brak w lottie-web (canvas/svg), na iOS wyłączone domyślnie")
    if warstwy.get("tekst"):
        ost.append(f"{warstwy['tekst']} warstw tekstowych – wymagają fontu u odbiorcy; logo: zamień na krzywe przed importem")
    if osadzone:
        ost.append(f"{len(osadzone)} osadzonych rastrów – plik ciężki i nieskalowalny")
    if licz["maski"] > 3 or licz["matowanie"] > 3:
        ost.append(f"maski {licz['maski']}, matowanie {licz['matowanie']} – kosztowne w renderze (mobilne, długie listy)")
    if any(w.get("ddd") for w in d.get("layers", [])):
        ost.append("warstwy 3D – ograniczona obsługa")
    if fr and fr > 60:
        ost.append(f"{fr} fps – powyżej 60 fps nie ma sensu (więcej kluczy, ta sama płynność)")
    if dlugie > 50:
        ost.append(f"nadmiar precyzji ({dlugie} liczb) – --zaokraglij 2 zmniejszy plik")
    if d.get("w", 0) * d.get("h", 0) > 1920 * 1080:
        ost.append("płótno większe niż Full HD – skaluj w CSS, nie w pliku")
    for o in ost:
        print("UWAGA  " + o)
    if not ost:
        print("OK     brak funkcji o ograniczonej obsłudze")
    return surowy


def render(p, klatka, wyj):
    subprocess.run(["lottie-convert", p, wyj, "--frame", str(klatka)], capture_output=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plik")
    ap.add_argument("--zaokraglij", type=int)
    ap.add_argument("-o", "--wyjscie")
    a = ap.parse_args()
    d = json.load(open(a.plik, encoding="utf-8"))
    przed = raport(d, a.plik)
    if a.zaokraglij is None:
        return
    wyj = a.wyjscie or a.plik.replace(".json", ".min.json")
    m = zaokraglij(d, a.zaokraglij)
    json.dump(m, open(wyj, "w", encoding="utf-8"), separators=(",", ":"), ensure_ascii=False)
    po = os.path.getsize(wyj)
    print(f"\nzaokrąglenie do {a.zaokraglij} miejsc: {przed} → {po} B ({(przed - po) * 100 / przed:.0f}% mniej), "
          f"gzip {len(gzip.compress(open(wyj, 'rb').read(), 9))} B")
    ip, op = d["ip"], d["op"]
    t = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
    najg = 0.0
    for k in (ip, (ip + op) // 2, op - 1):
        render(a.plik, k, f"{t}/a.png")
        render(wyj, k, f"{t}/b.png")
        r = subprocess.run(["magick", "compare", "-metric", "RMSE", f"{t}/a.png", f"{t}/b.png", "null:"],
                           capture_output=True, text=True).stderr
        if "(" not in r:
            print(f"render klatki {k} niemożliwy w lottie-convert ({r.strip()[:80] or 'brak pliku'}) – sprawdź w przeglądarce (anim-klatki)")
            najg = -1.0
            break
        najg = max(najg, float(r.split("(")[1].split(")")[0]))
    subprocess.run(["rm", "-r", t], capture_output=True)
    if najg < 0:
        print("render przed/po: NIE SPRAWDZONO (python-lottie nie renderuje tego pliku, np. warstwy tekstowe)")
        sys.exit(2)
    print(f"render przed/po (3 klatki): max RMSE {najg * 100:.3f}% {'OK' if najg < 0.005 else 'ZA DUŻO – zwiększ liczbę miejsc'}")
    sys.exit(0 if najg < 0.005 else 1)


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `lottie-convert` · danaco-id-1141 · plik `scripts/kontrola-lottie.py`
