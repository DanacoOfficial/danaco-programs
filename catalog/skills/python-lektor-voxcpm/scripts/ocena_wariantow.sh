#!/usr/bin/env bash
# skill: python-lektor-voxcpm
# danaco-id: danaco-id-0526
# program: python-lektor-voxcpm
# plik: scripts/ocena_wariantow.sh
# Użycie: ocena_wariantow.sh warianty.tsv KATALOG_WAV   (wynik: miary.tsv w bieżącym katalogu i tabela na ekranie)
# W jednym przebiegu: transkrypcja whisperx (turbo, polski) wszystkich plików, ocena Audiobox i miary techniczne;
# ocena_mowy.py łączy je z tekstem z warianty.tsv w WER, CER, kontrolę polskich znaków, tempo, pauzy i głośność.
set -euo pipefail
skill=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
tsv=${1:?Użycie: ocena_wariantow.sh warianty.tsv KATALOG_WAV}
wav=${2:?Użycie: ocena_wariantow.sh warianty.tsv KATALOG_WAV}
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-4}
tmp=$(mktemp -d "${TMPDIR:-/tmp}/ocena-mowy-XXXXXX")
trap 'rm -rf "$tmp"' EXIT
pliki=("$wav"/*.wav)
nice -n 10 whisperx "${pliki[@]}" --model turbo --language pl --compute_type int8 --device cpu --threads 4 \
  --model_cache_only True --no_align --output_dir "$tmp/txt" --output_format txt > "$tmp/whisperx.log" 2>&1 \
  || { tail -5 "$tmp/whisperx.log" >&2; exit 1; }
audiobox-aesthetics --watki 4 --tablica "${pliki[@]}" > "$tmp/audiobox.json"
python-dzwiek "$skill/scripts/ocena_mowy.py" "$tsv" "$wav" "$tmp/txt" "$tmp/audiobox.json" | tee miary.tsv

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-lektor-voxcpm` · danaco-id-0526 · plik `scripts/ocena_wariantow.sh`
