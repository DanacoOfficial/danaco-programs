#!/usr/bin/env bash
# skill: pbrt-imgtool
# danaco-id: danaco-id-0026
# program: pbrt-imgtool
# plik: scripts/dobor-spp.sh
# Dobiera liczbę próbek na piksel: renderuje scenę dla kolejnych spp i wzorzec dla najwyższej wartości
# pomnożonej przez 4, po czym wypisuje błąd MSE każdego renderu względem wzorca i czas.
# Użycie: dobor-spp.sh SCENA.pbrt [LISTA_SPP, domyślnie 2,4,8,16,32]    Zmienna WATKI (domyślnie 4).
set -euo pipefail
export LC_ALL=C
[ $# -ge 1 ] && [ -f "$1" ] || { echo "użycie: dobor-spp.sh SCENA.pbrt [2,4,8,16,32]" >&2; exit 2; }
scena=$(realpath "$1"); lista=${2:-2,4,8,16,32}
roboczy=$(mktemp -d "${TMPDIR:-/tmp}/dobor-spp.XXXXXX")
trap 'rm -rf "$roboczy"' EXIT
katalog=$(dirname "$scena")
IFS=',' read -r -a wartosci <<< "$lista"
ostatnia=${wartosci[${#wartosci[@]}-1]}
wzorzec=$((ostatnia * 4))
render() { (cd "$katalog" && nice -n 10 pbrt --nthreads "${WATKI:-4}" --spp "$1" --seed "$2" --outfile "$3" "$scena" > /dev/null 2>&1); }
render "$wzorzec" 99 "$roboczy/wzorzec.exr"
printf '%6s %10s %8s\n' spp MSE czas_s
for s in "${wartosci[@]}"; do
  start=$(date +%s.%N)
  render "$s" 1 "$roboczy/r-$s.exr"
  stop=$(date +%s.%N)
  mse=$(pbrt-imgtool diff --metric MSE --reference "$roboczy/wzorzec.exr" "$roboczy/r-$s.exr" 2>&1 | grep -ao 'MSE = [0-9.e+-]*' | head -n 1 | cut -d' ' -f3 || true)
  printf '%6s %10s %8s\n' "$s" "${mse:-brak}" "$(awk -v a="$start" -v b="$stop" 'BEGIN { printf "%.2f", b - a }')"
done
echo "wzorzec: $wzorzec spp; MSE maleje około dwukrotnie przy podwojeniu spp"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pbrt-imgtool` · danaco-id-0026 · plik `scripts/dobor-spp.sh`
