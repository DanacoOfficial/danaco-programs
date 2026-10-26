#!/usr/bin/env bash
# skill: pycaps
# danaco-id: danaco-id-1153
# program: pycaps
# plik: scripts/klip-testowy.sh
# Tworzy klip próbny 720x1280 (tło z gradientem, lektor Piper po polsku) i plik słów slowa.json w formacie whisper_json
# z jednakowo rozłożonymi czasami słów. Do prób stylu, gdy nie ma prawdziwego materiału; czasy słów są przybliżone.
# Użycie: klip-testowy.sh KATALOG ["tekst lektora"]
set -euo pipefail
[ $# -ge 1 ] || { echo "użycie: klip-testowy.sh KATALOG [tekst]" >&2; exit 2; }
katalog=$1
tekst=${2:-"Dzień dobry. Przestrzeń pracy Danako pamięta kontekst i działa razem z Tobą. Zapraszamy na prezentację."}
mkdir -p "$katalog"
echo "$tekst" | piper -q -m /danaco-nexus/danaco-programs/models/piper/pl_PL-gosia-medium.onnx -f "$katalog/glos.wav" >/dev/null
dlugosc=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$katalog/glos.wav")
ffmpeg -nostdin -v error -y -f lavfi -i "gradients=s=720x1280:d=$dlugosc:c0=0x1b2a49:c1=0x8a6d3b:speed=0.02:rate=25" \
  -i "$katalog/glos.wav" -shortest -c:v libx264 -pix_fmt yuv420p -c:a aac "$katalog/klip.mp4"
TEKST="$tekst" DLUGOSC="$dlugosc" python3 - "$katalog/slowa.json" <<'PY'
import json, os, sys
slowa = os.environ["TEKST"].split()
dlugosc = float(os.environ["DLUGOSC"])
krok = dlugosc / len(slowa)
wpisy = [{"word": s, "start": round(i * krok, 3), "end": round((i + 1) * krok, 3)} for i, s in enumerate(slowa)]
json.dump({"segments": [{"start": 0, "end": dlugosc, "text": os.environ["TEKST"], "words": wpisy}]},
          open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False)
PY
echo "klip: $katalog/klip.mp4 ($dlugosc s), słowa: $katalog/slowa.json"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pycaps` · danaco-id-1153 · plik `scripts/klip-testowy.sh`
