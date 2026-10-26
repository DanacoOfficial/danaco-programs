#!/usr/bin/env bash
# skill: python-stable-audio
# danaco-id: danaco-id-0528
# program: python-stable-audio
# plik: scripts/seria-wariantow.sh
# Użycie: [OPIS_CLAP="cel|cecha niechciana"] seria-wariantow.sh MODEL zadania.tsv KATALOG
# Jedno wczytanie modelu i wszystkie generacje z zadania.tsv do KATALOG/NAZWA.wav, potem tabela miar KATALOG/miary.tsv
# (Audiobox, CLAP, głośność, cisza na brzegach, tempo, szew pętli). MODEL: small-music albo small-sfx.
# Ciężką próbę uruchom przez kolejkę serwera; bez niej nice -n 10 i najwyżej 8 wątków.
set -euo pipefail
skill=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
model=${1:?Użycie: seria-wariantow.sh MODEL zadania.tsv KATALOG}
zadania=$(readlink -f "${2:?Podaj zadania.tsv}")
katalog=${3:?Podaj katalog wyniku}
mkdir -p "$katalog"
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-4}
cd "$katalog"
python-stable-audio "$skill/scripts/generuj.py" "$model" "$zadania" 2> generuj.err | tee czasy.txt
plik_wav=(./*.wav)
[[ -e ${plik_wav[0]} ]] || { echo "Brak wyników generowania, sprawdź generuj.err" >&2; exit 1; }
bash "$skill/scripts/ocena-wariantow.sh" ./*.wav

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-stable-audio` · danaco-id-0528 · plik `scripts/seria-wariantow.sh`
