#!/usr/bin/env python3
# skill: pdfcpu
# danaco-id: danaco-id-0429
# program: pdfcpu
# plik: scripts/buduj-formularz.py
#
# Buduje formularz AcroForm (A4, polskie znaki) z krótkiego opisu JSON przez `pdfcpu create`.
# Użycie: buduj-formularz.py opis.json wynik.pdf
# Opis: {"tytul": "...", "podtytul": "...", "pola": [{"typ": "tekst|wielowiersz|lista|wybor|zgoda",
#        "nazwa": "...", "etykieta": "...", "opcje": [...]}]}
import json
import subprocess
import sys
import tempfile
from pathlib import Path

STRONA_W, STRONA_H, MARGINES = 595, 842, 50
SZEROKOSC_POLA = STRONA_W - 2 * MARGINES
KROJ = "Roboto-Regular"
WYSOKOSC_WIERSZA = {"tekst": 22, "lista": 26, "wielowiersz": 70, "wybor": 16, "zgoda": 16}
ODSTEP = 34


def czcionka(rozmiar):
    return {"name": KROJ, "size": rozmiar}


def zbuduj(opis):
    tresc = {"text": [], "textfield": [], "checkbox": [], "radiobuttongroup": [], "combobox": []}
    y = STRONA_H - MARGINES
    tresc["text"].append({"value": opis["tytul"], "anchor": "bl", "dx": MARGINES, "dy": y - 18,
                          "font": czcionka(18), "fillcolor": "#1F2A37"})
    y -= 30
    if opis.get("podtytul"):
        tresc["text"].append({"value": opis["podtytul"], "anchor": "bl", "dx": MARGINES, "dy": y - 10,
                              "font": czcionka(10), "fillcolor": "#5B6573"})
        y -= 26
    y -= 14
    for pole in opis["pola"]:
        typ = pole["typ"]
        wys = WYSOKOSC_WIERSZA[typ]
        tresc["text"].append({"value": pole["etykieta"], "anchor": "bl", "dx": MARGINES, "dy": y - 9,
                              "font": czcionka(9), "fillcolor": "#5B6573"})
        y -= 14
        dolny = y - wys
        wspolne = {"id": pole["nazwa"], "tip": pole["etykieta"], "anchor": "bl", "dx": MARGINES, "dy": dolny}
        if typ in ("tekst", "wielowiersz"):
            for linia in range(max(1, wys // 22)):
                tresc["text"].append({"value": "_" * 88, "anchor": "bl", "dx": MARGINES, "dy": dolny + 22 * linia - 3,
                                      "font": czcionka(11), "fillcolor": "#9AA3AF"})
            tresc["textfield"].append({**wspolne, "width": SZEROKOSC_POLA, "height": wys,
                                       "multiline": typ == "wielowiersz", "font": czcionka(11),
                                       "border": {"width": 1, "color": "#9AA3AF"}, "bgcolor": "#F7F8FA"})
        elif typ == "lista":
            tresc["combobox"].append({**wspolne, "width": 240, "height": wys, "options": pole["opcje"],
                                      "font": czcionka(11), "border": {"width": 1, "color": "#9AA3AF"},
                                      "bgcolor": "#F7F8FA"})
        elif typ == "zgoda":
            tresc["checkbox"].append({**wspolne, "width": wys, "height": wys})
            tresc["text"].append({"value": pole.get("opis", ""), "anchor": "bl", "dx": MARGINES + 24,
                                  "dy": dolny + 3, "font": czcionka(10), "fillcolor": "#1F2A37"})
        elif typ == "wybor":
            tresc["radiobuttongroup"].append({**wspolne, "width": wys, "height": wys,
                                              "buttons": {"values": pole["opcje"],
                                                          "label": {"position": "right", "value": pole["etykieta"],
                                                                    "width": 90, "font": czcionka(10)}}})
        y = dolny - ODSTEP + 14
    tresc = {k: v for k, v in tresc.items() if v}
    return {"paper": "A4P", "pages": {"1": {"content": tresc}}}


def main():
    if len(sys.argv) != 3:
        sys.exit("użycie: buduj-formularz.py opis.json wynik.pdf")
    opis = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(dir=Path(sys.argv[2]).resolve().parent) as katalog:
        plik = Path(katalog) / "uklad.json"
        plik.write_text(json.dumps(zbuduj(opis), ensure_ascii=False), encoding="utf-8")
        wynik = subprocess.run(["pdfcpu", "create", "--force", str(plik), sys.argv[2]],
                               capture_output=True, text=True)
    if wynik.returncode != 0:
        sys.exit(wynik.stderr.strip() or wynik.stdout.strip())
    print(f"ok: {sys.argv[2]}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pdfcpu` · danaco-id-0429 · plik `scripts/buduj-formularz.py`
