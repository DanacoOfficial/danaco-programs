# skill: natronrenderer
# danaco-id: danaco-id-1123
# program: NatronRenderer
# plik: scripts/klucz_pik.py
# Keying zielonego lub niebieskiego tła węzłem PIK; sterowanie zmiennymi WE, WY, CP, KOLOR, CLIP, EKRAN, FORMAT.
# WE (PNG, TIFF, JPG albo sekwencja k_####.png), WY (RGBA: .png lub .exr), CP (opcjonalnie czysta plansza), KOLOR="r,g,b" (0–1, gdy brak CP),
# CLIP="min,max" (przycięcie maski), EKRAN=green|blue (domyślnie green), FORMAT (np. HD).
# Uruchomienie: HOME=$PWD/home NatronRenderer -w Write1 klucz_pik.py 1
# Nazwa z podkreśleniem, bo Natron wczytuje skrypt jako moduł Pythona.
import os


def createInstance(app, group):
    if os.environ.get("FORMAT"):
        app.outputFormat.set(os.environ["FORMAT"])
    # ReadMisc czyta wiernie; ReadFFmpeg daje czarny obraz, a ReadPNG zmienia jasność.
    wejscie = app.createNode("fr.inria.openfx.ReadMisc")
    wejscie.getParam("filename").set(os.environ["WE"])
    klucz = app.createNode("net.sf.openfx.PIK")
    klucz.connectInput(0, wejscie)
    if os.environ.get("CP"):
        plansza = app.createNode("fr.inria.openfx.ReadMisc")
        plansza.getParam("filename").set(os.environ["CP"])
        klucz.connectInput(2, plansza)
        klucz.getParam("screenType").set(os.environ.get("EKRAN", "green"))
    else:
        klucz.getParam("screenType").set("pick")
        kolor = [float(x) for x in os.environ.get("KOLOR", "0.21,0.68,0.23").split(",")]
        parametr = klucz.getParam("color")
        for indeks, wartosc in enumerate(kolor):
            # set(r,g,b) z trzema argumentami rzuca wyjątek, więc składowe ustawiamy osobno.
            parametr.setValue(wartosc, indeks)
    if os.environ.get("CLIP"):
        dol, gora = map(float, os.environ["CLIP"].split(","))
        klucz.getParam("screenClipMin").setValue(dol)
        klucz.getParam("screenClipMax").setValue(gora)
    zapis = app.createNode("fr.inria.openfx.WriteOIIO")
    zapis.connectInput(0, klucz)
    zapis.getParam("filename").set(os.environ["WY"])

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `natronrenderer` · danaco-id-1123 · plik `scripts/klucz_pik.py`
