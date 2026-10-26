# skill: natronrenderer
# danaco-id: danaco-id-1123
# program: NatronRenderer
# plik: assets/graf_obraz.py
# Wzorzec grafu Natrona zapisującego sekwencję PNG: tło koloru, rozmycie, WriteOIIO.
# Zmienne środowiska: WY (ścieżka bezwzględna ze znakami ####, np. /praca/klatka_####.png), FORMAT (domyślnie square_256),
#   KOLOR="r,g,b" (0–1), ROZMYCIE (promień, domyślnie 4).
# Nazwa pliku jest nazwą modułu Pythona, więc zawiera podkreślenia.
# Uruchomienie: bash $SKILL_DIR/scripts/render-skryptu.sh graf_obraz.py Write1 1-8:2
import os


def createInstance(app, group):
    app.outputFormat.set(os.environ.get("FORMAT", "square_256"))
    tlo = app.createNode("net.sf.openfx.ConstantPlugin")
    r, g, b = (float(x) for x in os.environ.get("KOLOR", "0.9,0.2,0.1").split(","))
    tlo.getParam("color").set(r, g, b, 1.0)
    tlo.getParam("extent").set("project")
    rozmycie = app.createNode("net.sf.cimg.CImgBlur")
    rozmycie.connectInput(0, tlo)
    promien = float(os.environ.get("ROZMYCIE", "4"))
    rozmycie.getParam("size").set(promien, promien)
    # Węzeł fr.inria.built-in.Write nie zapisuje pliku na tym serwerze; używaj konkretnej wtyczki.
    zapis = app.createNode("fr.inria.openfx.WriteOIIO")
    zapis.connectInput(0, rozmycie)
    zapis.getParam("filename").set(os.environ["WY"])

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `natronrenderer` · danaco-id-1123 · plik `assets/graf_obraz.py`
