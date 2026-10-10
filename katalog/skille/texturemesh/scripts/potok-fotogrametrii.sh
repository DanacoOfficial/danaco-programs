#!/usr/bin/env bash
# skill: texturemesh
# danaco-id: danaco-id-0005
# program: TextureMesh
# plik: scripts/potok-fotogrametrii.sh
# Cały potok od zdjęć do modelu z teksturą: COLMAP na CPU, wybór modelu z największą liczbą zdjęć,
# image_undistorter, InterfaceCOLMAP, DensifyPointCloud, ReconstructMesh, RefineMesh, TextureMesh.
# Użycie: potok-fotogrametrii.sh KATALOG_ZDJEC KATALOG_PRACY [resolution-level]
# Zmienne: WATKI (domyślnie 4), BEZ_REFINE=1 (pomija RefineMesh), ROZMIAR_TEKSTURY (domyślnie 4096).
set -euo pipefail
[ $# -ge 2 ] || { echo "użycie: $0 KATALOG_ZDJEC KATALOG_PRACY [resolution-level]" >&2; exit 2; }
zdjecia=$(realpath "$1"); praca=$(realpath -m "$2"); poziom=${3:-1}
watki=${WATKI:-4}; tekstura=${ROZMIAR_TEKSTURY:-4096}
mkdir -p "$praca/sparse"
krok() {
  local nazwa=$1; shift
  local start; start=$(date +%s)
  if ! nice -n 19 "$@" > "$praca/log_$nazwa.txt" 2>&1; then
    echo "BŁĄD w kroku $nazwa — dziennik $praca/log_$nazwa.txt" >&2
    exit 1
  fi
  echo "$nazwa: $(( $(date +%s) - start )) s"
}
krok cechy colmap feature_extractor --database_path "$praca/baza.db" --image_path "$zdjecia" \
  --ImageReader.single_camera 1 --SiftExtraction.use_gpu 0 --SiftExtraction.num_threads "$watki"
krok dopasowanie colmap exhaustive_matcher --database_path "$praca/baza.db" \
  --SiftMatching.use_gpu 0 --SiftMatching.num_threads "$watki"
krok mapper colmap mapper --database_path "$praca/baza.db" --image_path "$zdjecia" \
  --output_path "$praca/sparse" --Mapper.num_threads "$watki"
najlepszy=""; najwiecej=0
for model in "$praca"/sparse/*/; do
  liczba=$(colmap model_analyzer --path "$model" 2>&1 | sed -n 's/.*Registered images: \([0-9]*\).*/\1/p' | head -n 1)
  if [ "${liczba:-0}" -gt "$najwiecej" ]; then najwiecej=$liczba; najlepszy=$model; fi
done
[ -n "$najlepszy" ] || { echo "COLMAP nie zbudował modelu" >&2; exit 1; }
echo "model: $najlepszy ($najwiecej z $(find "$zdjecia" -maxdepth 1 -type f | wc -l) zdjęć)"
krok undistorter colmap image_undistorter --image_path "$zdjecia" --input_path "$najlepszy" --output_path "$praca/undist"
cd "$praca/undist"
krok interface InterfaceCOLMAP -i . -o scena.mvs --max-threads "$watki"
krok densify DensifyPointCloud scena.mvs --resolution-level "$poziom" --remove-dmaps 1 --max-threads "$watki"
krok reconstruct ReconstructMesh scena_dense.mvs --max-threads "$watki"
siatka=scena_dense_mesh.ply
if [ "${BEZ_REFINE:-0}" != 1 ]; then
  krok refine RefineMesh scena_dense.mvs --mesh-file scena_dense_mesh.ply -o scena_refined.mvs --max-threads "$watki"
  siatka=scena_refined.ply
fi
krok texture TextureMesh scena_dense.mvs --mesh-file "$siatka" --export-type obj --max-texture-size "$tekstura" \
  --global-seam-leveling 0 --local-seam-leveling 0 -o scena_final.mvs --max-threads "$watki"
echo "model: $praca/undist/scena_final.obj"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `texturemesh` · danaco-id-0005 · plik `scripts/potok-fotogrametrii.sh`
