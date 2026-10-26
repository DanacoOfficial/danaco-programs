#!/usr/bin/env bash
# skill: acestep-ace-synth
# danaco-id: danaco-id-0477
# program: acestep-ace-synth
# plik: scripts/ocena-wariantow.sh
# Użycie: ocena-wariantow.sh KATALOG|plik.wav …   (wynik: miary.tsv w bieżącym katalogu i tabela na ekranie)
# Łączy w jednej tabeli: ocenę Audiobox (CE, PQ), głośność LUFS, true peak, próbki obcięte, widmo i ciszę na końcu.
set -euo pipefail
skill=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
pliki=()
for a in "$@"; do
  if [[ -d $a ]]; then pliki+=("$a"/*.wav); else pliki+=("$a"); fi
done
[[ ${#pliki[@]} -gt 0 ]] || { echo "Podaj katalog lub pliki WAV" >&2; exit 2; }
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-4}
tmp=$(mktemp -d "${TMPDIR:-/tmp}/ocena-XXXXXX")
trap 'rm -rf "$tmp"' EXIT
audiobox-aesthetics --watki 4 --tablica "${pliki[@]}" > "$tmp/audiobox.json"
python-dzwiek "$skill/scripts/widmo.py" "${pliki[@]}" > "$tmp/widmo.tsv"
python-dzwiek - "$tmp" <<'PY'
import json, sys
k = sys.argv[1]
ab = {w["plik"]: w for w in json.load(open(f"{k}/audiobox.json"))}
widmo = [l.split("\t") for l in open(f"{k}/widmo.tsv").read().splitlines()[1:]]
naglowek = "plik\tCE\tPQ\tPC\tCU\tlufs\ttrue_peak\tobciete\tgory_proc\tkrawedz_hz\tcisza_konca_s\tkorelacja_lr"
wiersze = [naglowek]
for w in widmo:
    a = ab.get(w[0]) or {}
    wiersze.append("\t".join(str(v) for v in [
        w[0], a.get("CE"), a.get("PQ"), a.get("PC"), a.get("CU"), w[1], w[2], w[3], w[6], w[7], w[8], w[9]]))
open("miary.tsv", "w").write("\n".join(wiersze) + "\n")
print("\n".join(wiersze))
PY

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `acestep-ace-synth` · danaco-id-0477 · plik `scripts/ocena-wariantow.sh`
