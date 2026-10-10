# skill: natronrenderer
# danaco-id: danaco-id-1123
# program: NatronRenderer
# plik: assets/graf_odczyt.py
# Wzorzec grafu Natrona przepisującego obraz bez zmian: ReadMisc, WriteOIIO. Służy do sprawdzenia wierności odczytu.
# Zmienne środowiska: WE (obraz wejściowy, ścieżka bezwzględna), WY (obraz wyjściowy, ścieżka bezwzględna),
#   FORMAT (nazwa formatu projektu o rozmiarze obrazu wejściowego, domyślnie HD).
# Uruchomienie: bash $SKILL_DIR/scripts/render-skryptu.sh graf_odczyt.py Write1 1
import os


def createInstance(app, group):
    app.outputFormat.set(os.environ.get("FORMAT", "HD"))
    # ReadMisc czyta wiernie; ReadFFmpeg daje czarny obraz, a ReadPNG zmienia jasność.
    odczyt = app.createNode("fr.inria.openfx.ReadMisc")
    odczyt.getParam("filename").set(os.environ["WE"])
    zapis = app.createNode("fr.inria.openfx.WriteOIIO")
    zapis.connectInput(0, odczyt)
    zapis.getParam("filename").set(os.environ["WY"])

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `natronrenderer` · danaco-id-1123 · plik `assets/graf_odczyt.py`
