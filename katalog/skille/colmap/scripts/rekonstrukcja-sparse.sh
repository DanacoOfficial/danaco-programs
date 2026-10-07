#!/usr/bin/env bash
# skill: colmap
# danaco-id: danaco-id-0012
# program: colmap
# plik: scripts/rekonstrukcja-sparse.sh
#
# Rekonstrukcja rzadka krok po kroku na CPU z ograniczeniem zasobów serwera.
# Użycie: rekonstrukcja-sparse.sh KATALOG_ZDJEC KATALOG_ROBOCZY [exhaustive|sequential]
# Wynik: KATALOG_ROBOCZY/db.db oraz modele w KATALOG_ROBOCZY/sparse/0, 1, ...
set -euo pipefail

if [ "$#" -lt 2 ]; then
  echo "użycie: $0 KATALOG_ZDJEC KATALOG_ROBOCZY [exhaustive|sequential]" >&2
  exit 2
fi

zdjecia=$1
praca=$2
dopasowanie=${3:-exhaustive}
limit_czasu=${LIMIT_CZASU:-900}
watki=${LICZBA_WATKOW:-8}

if [ ! -d "$zdjecia" ]; then
  echo "brak katalogu zdjęć: $zdjecia" >&2
  exit 2
fi
case "$dopasowanie" in
  exhaustive|sequential) ;;
  *) echo "nieznany tryb dopasowania: $dopasowanie" >&2; exit 2 ;;
esac

mkdir -p "$praca/sparse"
ograniczenia=(nice -n 19 ionice -c3 timeout "$limit_czasu")

"${ograniczenia[@]}" colmap feature_extractor \
  --database_path "$praca/db.db" --image_path "$zdjecia" \
  --ImageReader.single_camera 1 \
  --SiftExtraction.use_gpu 0 --SiftExtraction.num_threads "$watki"

"${ograniczenia[@]}" colmap "${dopasowanie}_matcher" \
  --database_path "$praca/db.db" \
  --SiftMatching.use_gpu 0 --SiftMatching.num_threads "$watki"

"${ograniczenia[@]}" colmap mapper \
  --database_path "$praca/db.db" --image_path "$zdjecia" \
  --output_path "$praca/sparse" --Mapper.num_threads "$watki"

if [ -z "$(ls -A "$praca/sparse")" ]; then
  echo "mapper nie zapisał żadnego modelu w $praca/sparse" >&2
  exit 1
fi
echo "modele zapisano w $praca/sparse"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `colmap` · danaco-id-0012 · plik `scripts/rekonstrukcja-sparse.sh`
