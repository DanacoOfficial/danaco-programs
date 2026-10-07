# Keying zielonego/niebieskiego tła w NatronRenderer (PIK = port IBK z Nuke).
# Zmienne środowiska: WE (wejście, PNG/TIFF/JPG lub sekwencja k_####.png), WY (wyjście RGBA, np. .png/.exr),
#   CP (opcjonalnie: czysta plansza – kadr tła bez postaci), KOLOR="r,g,b" (0–1, kolor tła, gdy brak CP),
#   CLIP="min,max" (opcjonalnie: przycięcie matowej maski ekranu), EKRAN=green|blue (domyślnie green).
# Uruchomienie: HOME=$PWD/home NatronRenderer -w Write1 klucz_pik.py 1
import os

def createInstance(app, group):
    r = app.createNode("fr.inria.openfx.ReadMisc")          # ReadFFmpeg daje czarny obraz, ReadPNG zmienia jasność
    r.getParam("filename").set(os.environ['WE'])
    k = app.createNode("net.sf.openfx.PIK")
    k.connectInput(0, r)                                    # wejścia: 0 Fg, 1 PFg, 2 C (czysta plansza), 3 Bg
    if os.environ.get('CP'):
        c = app.createNode("fr.inria.openfx.ReadMisc")
        c.getParam("filename").set(os.environ['CP'])
        k.connectInput(2, c)
        k.getParam("screenType").set(os.environ.get('EKRAN', 'green'))
    else:
        k.getParam("screenType").set("pick")
        kol = [float(x) for x in os.environ.get('KOLOR', '0.21,0.68,0.23').split(',')]
        p = k.getParam("color")
        for i, v in enumerate(kol):
            p.setValue(v, i)                                # set(r,g,b) z 3 argumentami rzuca wyjątek
    if os.environ.get('CLIP'):
        lo, hi = map(float, os.environ['CLIP'].split(','))
        k.getParam("screenClipMin").setValue(lo)
        k.getParam("screenClipMax").setValue(hi)
    w = app.createNode("fr.inria.openfx.WriteOIIO")
    w.connectInput(0, k)
    w.getParam("filename").set(os.environ['WY'])
