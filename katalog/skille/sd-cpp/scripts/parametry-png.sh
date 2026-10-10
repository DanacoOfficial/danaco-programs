#!/usr/bin/env bash
# skill: sd-cpp
# danaco-id: danaco-id-0047
# program: sd-cpp
# plik: scripts/parametry-png.sh
set -uo pipefail
# Użycie: parametry-png.sh obraz.png — wypisuje ziarno, rozmiar, kroki, CFG, model i opis z metadanych PNG.
OBRAZ=${1:?obraz.png}
sd-cpp -M metadata --image "$OBRAZ" --metadata-format json > _metadane.json 2> /dev/null
python3 - <<'PY'
import json
dane = json.load(open("_metadane.json"))
for wpis in dane.get("entries", []):
    tekst = wpis.get("data", {}).get("text", "")
    if wpis.get("data", {}).get("keyword") == "parameters" and "SDCPP: " in tekst:
        p = json.loads(tekst.split("SDCPP: ", 1)[1])
        s = p.get("sampling", {})
        print(f"ziarno {p.get('seed')} rozmiar {p.get('width')}x{p.get('height')} kroki {s.get('steps')} "
              f"cfg {s.get('guidance', {}).get('txt_cfg')} model {p.get('models', {}).get('diffusion_model')}")
        print("opis:", p.get("prompt", {}).get("positive"))
PY
rm -f _metadane.json

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `sd-cpp` · danaco-id-0047 · plik `scripts/parametry-png.sh`
