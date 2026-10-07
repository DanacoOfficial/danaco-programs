#!/bin/bash
# potok.sh KATALOG_ZDJEC KATALOG_PRACY [resolution-level]  — COLMAP (CPU) + OpenMVS, pomiar czasów
# Sprawdzone 02.10.2026 (COLMAP CPU + OpenMVS 2.4, 48 zdjęć 1200x900: ok. 7,5 min). Wynik: KATALOG_PRACY/scena_final.obj (+mtl, jpg).
set -e
Z=$(realpath "$1"); P=$(realpath -m "$2"); RL=${3:-1}; mkdir -p "$P"
t(){ local a=("$@") i=0; while [[ "${a[$i]}" =~ ^(nice|ionice|-n|19|-c3)$ ]]; do i=$((i+1)); done
  local n=${a[$i]}; [ "$n" = colmap ] && n="colmap_${a[$((i+1))]}"
  local s=$(date +%s.%N); "$@" > $P/log_$n.txt 2>&1; echo "$n: $(LC_ALL=C printf '%.1f' $(echo "$(date +%s.%N)-$s"|bc)) s"; }
N="nice -n 19 ionice -c3"
t $N colmap feature_extractor --database_path $P/baza.db --image_path $Z --SiftExtraction.use_gpu 0 --SiftExtraction.num_threads 8
t $N colmap exhaustive_matcher --database_path $P/baza.db --SiftMatching.use_gpu 0 --SiftMatching.num_threads 8
mkdir -p $P/sparse; t $N colmap mapper --database_path $P/baza.db --image_path $Z --output_path $P/sparse --Mapper.num_threads 8
best=$(for m in $P/sparse/*; do echo "$(colmap model_analyzer --path $m 2>&1 | /usr/bin/grep -oP 'Registered images: \K[0-9]+') $m"; done | sort -rn | head -1)
echo "najlepszy model: $best"; M=${best#* }
colmap image_undistorter --image_path $Z --input_path $M --output_path $P/undist > /dev/null 2>&1
cd $P
t InterfaceCOLMAP -i undist -o scena.mvs
t $N DensifyPointCloud scena.mvs --resolution-level $RL --max-threads 8
/usr/bin/grep -oE "completed: [0-9]+ points" log_DensifyPointCloud.txt | tail -1
t $N ReconstructMesh scena_dense.mvs --max-threads 8
t $N RefineMesh scena_dense.mvs --mesh-file scena_dense_mesh.ply -o scena_refined.mvs --max-threads 8
# poziomowanie szwów wyłączone: w OpenMVS 2.4 na serwerze domyślne dawało czarną teksturę (sprawdzone 02.10.2026)
t $N TextureMesh scena_dense.mvs --mesh-file scena_refined.ply --export-type obj --max-texture-size 4096 --global-seam-leveling 0 --local-seam-leveling 0 -o scena_final.mvs --max-threads 8
ls -la scena_final* | awk '{print $5, $9}'
