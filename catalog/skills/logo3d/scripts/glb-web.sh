#!/usr/bin/env bash
# skill: logo3d
# danaco-id: danaco-id-0021
# program: logo3d
# plik: scripts/glb-web.sh
#
# Użycie: glb-web.sh LOGO.svg WYJ.glb [UPROSZCZENIE=0.25] [-- argumenty logo3d, np. --material chrom]
# Eksportuje samą bryłę logo z materiałem, bez kamer, świateł, cykloramy i paneli sceny, upraszcza ją
# i kompresuje (gltfpack, meshopt) na stronę (three.js, model-viewer). UPROSZCZENIE to ułamek
# zachowanych trójkątów (gltfpack -si), 1 oznacza brak upraszczania. Porównuje wynik podglądem f3d.
set -uo pipefail
SVG=${1:?svg}; OUT=${2:?glb}; SI=${3:-0.25}
if [ $# -ge 3 ]; then shift 3; else shift $#; fi; [ "${1:-}" = "--" ] && shift
TU=$(dirname "$(readlink -f "$0")")
T=$(mktemp -d "${TMPDIR:-/danaco-nexus/danaco-cache/accounts/$USER/tmp}/glbweb.XXXX")
K=/danaco-nexus/danaco-cache/accounts/$(id -un); export XDG_CACHE_HOME="$K/.cache" BLENDER_USER_RESOURCES="$K/blender-logo3d"
bash "$TU/l3d.sh" --svg "$SVG" --scena przezroczysta --probki 1 --rozdzielczosc 64x36 "$@" \
     --blend "$T/s.blend" -o "$T/x.png" > "$T/log" 2>&1 || { echo "BŁĄD logo3d ($T/log)"; exit 1; }
nice -n 19 /danaco-nexus/danaco-programs/3d/blender/program/blender -b "$T/s.blend" -t "${WATKI:-8}" --python-exit-code 1 \
  --python-expr "
import bpy
for o in list(bpy.data.objects):
    if o.name != 'logo':
        bpy.data.objects.remove(o, do_unlink=True)
lg = bpy.data.objects['logo']
lg.select_set(True); bpy.context.view_layer.objects.active = lg
# osie: logo3d stawia logo w płaszczyźnie XZ (przód −Y); eksporter glTF zamienia Z-góra na Y-góra
bpy.ops.export_scene.gltf(filepath='$T/pelny.glb', export_format='GLB', use_selection=True,
                          export_cameras=False, export_lights=False, export_apply=True)
" >> "$T/log" 2>&1 || { echo "BŁĄD eksportu ($T/log)"; exit 1; }
gltfpack -i "$T/pelny.glb" -o "$OUT" -cc -si "$SI" > /dev/null
# podglądy f3d: bez kwantyzacji (f3d nie czyta meshopt/KHR_mesh_quantization); baza = gltfpack bez
# upraszczania, bo sam gltfpack zmienia materiał/normalne i porównanie z surowym eksportem myli
gltfpack -i "$T/pelny.glb" -o "$T/baza.glb" -noq > /dev/null
gltfpack -i "$T/pelny.glb" -o "$T/podglad.glb" -si "$SI" -noq > /dev/null
tr() { gltf-transform inspect "$1" 2>/dev/null | /usr/bin/grep -m1 TRIANGLES | awk -F'│' '{gsub(/ /,"",$6); print $6}'; }
echo "pełny:  $(stat -c %s "$T/pelny.glb") B, trójkątów $(tr "$T/pelny.glb")"
echo "wynik:  $(stat -c %s "$OUT") B, trójkątów $(tr "$OUT") (gltfpack -cc -si $SI)"
timeout 60 f3d "$T/baza.glb" --output "$T/a.png" --resolution 800,450 >/dev/null 2>&1
timeout 60 f3d "$T/podglad.glb" --output "$T/b.png" --resolution 800,450 >/dev/null 2>&1
if [ -s "$T/a.png" ] && [ -s "$T/b.png" ]; then
  r=$(magick compare -metric RMSE "$T/a.png" "$T/b.png" null: 2>&1 | sed -E 's/.*\(([0-9.e-]+)\).*/\1/')
  echo "uproszczenie vs bez uproszczenia (f3d): RMSE $(awk -v r="$r" 'BEGIN{printf "%.2f", r*100}')% (< 1,5% – niewidoczne)"
  magick "$T/a.png" "$T/b.png" +append "${OUT%.glb}-podglad.png"; echo "podgląd: ${OUT%.glb}-podglad.png (lewo bez uproszczenia, prawo wynik)"
fi
rm -r "$T" >/dev/null 2>&1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `logo3d` · danaco-id-0021 · plik `scripts/glb-web.sh`
