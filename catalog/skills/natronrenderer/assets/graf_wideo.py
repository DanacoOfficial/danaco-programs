# skill: natronrenderer
# danaco-id: danaco-id-1123
# program: NatronRenderer
# plik: assets/graf_wideo.py
# Wzorzec grafu Natrona zapisującego wideo MP4 (H.264) przez WriteFFmpeg.
# Zmienne środowiska: WY (ścieżka BEZWZGLĘDNA do pliku .mp4; ścieżka względna kończy się błędem „another active render”),
#   FORMAT (domyślnie square_512), KOLOR="r,g,b" (0–1).
# Domyślny kodec WriteFFmpeg (ProRes) nie działa w MP4, więc kontener i kodek ustawiamy jawnie.
# Uruchomienie: bash $SKILL_DIR/scripts/render-skryptu.sh graf_wideo.py Write1 1-25
import os


def createInstance(app, group):
    app.outputFormat.set(os.environ.get("FORMAT", "square_512"))
    tlo = app.createNode("net.sf.openfx.ConstantPlugin")
    r, g, b = (float(x) for x in os.environ.get("KOLOR", "0.1,0.6,0.9").split(","))
    tlo.getParam("color").set(r, g, b, 1.0)
    tlo.getParam("extent").set("project")
    zapis = app.createNode("fr.inria.openfx.WriteFFmpeg")
    zapis.connectInput(0, tlo)
    zapis.getParam("filename").set(os.environ["WY"])
    zapis.getParam("format").set("mp4")
    zapis.getParam("codec").set("libx264")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `natronrenderer` · danaco-id-1123 · plik `assets/graf_wideo.py`
