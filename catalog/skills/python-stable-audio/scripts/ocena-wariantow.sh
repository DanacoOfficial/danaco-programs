#!/usr/bin/env bash
# skill: python-stable-audio
# danaco-id: danaco-id-0528
# program: python-stable-audio
# plik: scripts/ocena-wariantow.sh
# Użycie: [OPIS_CLAP="cel|cecha niechciana"] ocena-wariantow.sh KATALOG|plik.wav ...
# Łączy w jednej tabeli (miary.tsv w bieżącym katalogu i na ekranie): Audiobox (CE, CU, PC, PQ), zgodność z opisem CLAP
# (gdy podano OPIS_CLAP; pierwszy opis to cel, kolejne to cechy niechciane) i miary techniczne z miary.py.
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
audiobox-aesthetics --watki "$OMP_NUM_THREADS" --tablica "${pliki[@]}" > "$tmp/audiobox.json"
python-dzwiek "$skill/scripts/miary.py" "${pliki[@]}" > "$tmp/miary.tsv"
if [[ -n ${OPIS_CLAP:-} ]]; then
  python-stable-audio "$skill/scripts/clap.py" "$OPIS_CLAP" "${pliki[@]}" 2>/dev/null > "$tmp/clap.txt"
else
  : > "$tmp/clap.txt"
fi
python-dzwiek - "$tmp" <<'PY'
import json
import sys

k = sys.argv[1]
ab = {w["plik"]: w for w in json.load(open(f"{k}/audiobox.json"))}
clap = {}
for wiersz in open(f"{k}/clap.txt"):
    pola = wiersz.split()
    if pola:
        clap[pola[0]] = pola[1]
miary = [w.split("\t") for w in open(f"{k}/miary.tsv").read().splitlines()[1:]]
naglowek = ("plik\tCE\tCU\tPC\tPQ\tclap\tdlugosc_s\tlufs\ttrue_peak\tobciete\tcisza_poczatku_s\tcisza_konca_s\t"
            "gory_proc\tmowa_proc\ttempo_bpm\tszew_skok\tszew_poziom_db")
wiersze = [naglowek]
for m in miary:
    a = ab.get(m[0]) or {}
    wiersze.append("\t".join(str(v) for v in [
        m[0], a.get("CE"), a.get("CU"), a.get("PC"), a.get("PQ"), clap.get(m[0], "-"),
        m[1], m[2], m[3], m[4], m[5], m[6], m[8], m[9], m[10], m[11], m[12]]))
open("miary.tsv", "w").write("\n".join(wiersze) + "\n")
print("\n".join(wiersze))
PY

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-stable-audio` · danaco-id-0528 · plik `scripts/ocena-wariantow.sh`
