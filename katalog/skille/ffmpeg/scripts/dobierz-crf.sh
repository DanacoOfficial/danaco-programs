#!/usr/bin/env bash
# skill: ffmpeg
# danaco-id: danaco-id-1130
# program: ffmpeg
# plik: scripts/dobierz-crf.sh
# Dobór najwyższego CRF (najmniejszego pliku), który nadal daje zadany VMAF na próbce ze środka filmu.
# Przeszukiwanie połówkowe: VMAF maleje ze wzrostem CRF. Mierzy rozmiar, czas kodowania, VMAF średni,
# najgorszy VMAF klatki i SSIM; wypisuje tabelę TSV i wiersz WYBRANE.
# Użycie: dobierz-crf.sh WEJSCIE x264|x265|av1 CEL_VMAF [SEKUNDY_PROBKI=8] [WATKI=4]
set -euo pipefail
we="$1"; kodek="$2"; cel="$3"; dlugosc="${4:-8}"; watki="${5:-4}"
case "$kodek" in
  x264) nisko=16; wysoko=34 ;;
  x265) nisko=18; wysoko=38 ;;
  av1)  nisko=20; wysoko=63 ;;
  *) echo "kodek: x264, x265 albo av1" >&2; exit 2 ;;
esac
kat=$(mktemp -d "${TMPDIR:-/tmp}/dobierz-crf.XXXXXX")
trap 'rm -rf "$kat"' EXIT
czas_filmu=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$we")
start=$(python3 -c "d=float('$czas_filmu'); n=float('$dlugosc'); print(max(0, d/2-n/2))")
ffmpeg -nostdin -v error -y -ss "$start" -i "$we" -t "$dlugosc" -an -pix_fmt yuv420p -c:v ffv1 "$kat/wzorzec.mkv"
kodowanie() {
  case "$kodek" in
    x264) echo "-c:v libx264 -preset medium -crf $1 -pix_fmt yuv420p -threads $watki" ;;
    x265) echo "-c:v libx265 -preset medium -crf $1 -pix_fmt yuv420p10le -x265-params pools=$watki:log-level=error" ;;
    av1)  echo "-c:v libsvtav1 -preset 8 -crf $1 -pix_fmt yuv420p10le -svtav1-params lp=$watki" ;;
  esac
}
printf 'crf\tbajty\tkb_s\tczas_s\tvmaf\tvmaf_min\tssim\n'
zmierz() {
  local crf="$1" plik="$kat/p$1.mp4" t0 t1
  t0=$(date +%s.%N)
  # shellcheck disable=SC2046
  SVT_LOG=1 ffmpeg -nostdin -v error -y -i "$kat/wzorzec.mkv" $(kodowanie "$crf") "$plik"
  t1=$(date +%s.%N)
  ffmpeg -nostdin -v error -i "$plik" -i "$kat/wzorzec.mkv" -lavfi \
    "[0:v]format=yuv420p,setpts=PTS-STARTPTS[a];[1:v]format=yuv420p,setpts=PTS-STARTPTS[b];[a][b]libvmaf=n_threads=$watki:feature=name=float_ssim:log_fmt=json:log_path=$kat/v$crf.json" \
    -f null -
  python3 - "$crf" "$plik" "$t0" "$t1" "$dlugosc" "$kat/v$crf.json" <<'PY'
import json, os, sys
crf, plik, t0, t1, dlugosc, log = sys.argv[1:]
m = json.load(open(log))["pooled_metrics"]
bajty = os.path.getsize(plik)
print("\t".join([crf, str(bajty), f"{bajty*8/float(dlugosc)/1000:.0f}", f"{float(t1)-float(t0):.1f}",
                 f"{m['vmaf']['mean']:.2f}", f"{m['vmaf']['min']:.2f}", f"{m['float_ssim']['mean']:.4f}"]))
PY
}
najlepszy=""
while [ "$nisko" -le "$wysoko" ]; do
  sr=$(( (nisko + wysoko) / 2 ))
  wiersz=$(zmierz "$sr")
  echo "$wiersz"
  vmaf=$(echo "$wiersz" | cut -f5)
  if python3 -c "import sys; sys.exit(0 if float('$vmaf') >= float('$cel') else 1)"; then
    najlepszy="$wiersz"; nisko=$((sr + 1))
  else
    wysoko=$((sr - 1))
  fi
done
if [ -n "$najlepszy" ]; then
  echo "WYBRANE crf=$(echo "$najlepszy" | cut -f1) kb_s=$(echo "$najlepszy" | cut -f3) vmaf=$(echo "$najlepszy" | cut -f5)"
else
  echo "WYBRANE brak: cel VMAF $cel nieosiągalny w zakresie CRF, obniż cel albo zmień kodek"
fi
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ffmpeg` · danaco-id-1130 · plik `scripts/dobierz-crf.sh`
