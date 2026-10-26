#!/bin/sh
# skill: expo-nowy · danaco-id: danaco-id-1250 · program: expo-nowy · plik: scripts/pomiar-apk.sh
# Buduje APK release (expo-apk.sh) i mierzy czas, rozmiar oraz zawartość: najcięższe pliki wewnątrz APK i podpis.
# Budowa to ciężka próba: puszczaj ją przez ciezka-proba.sh, w tle (run_in_background), nie na pierwszym planie.
set -eu
projekt="${1:?użycie: pomiar-apk.sh <katalog projektu> [architektura]}"
arch="${2:-arm64-v8a}"
ten="$(cd "$(dirname "$0")" && pwd)"
start=$(date +%s)
apk=$("$ten/expo-apk.sh" "$projekt" "$arch" | tail -n 1)
czas=$(( $(date +%s) - start ))
bajty=$(stat -c %s "$apk")
printf 'czas budowy: %s s\nrozmiar APK: %s MB (%s B)\narchitektura: %s\nplik: %s\n' "$czas" "$(awk -v b="$bajty" 'BEGIN{printf "%.1f", b/1048576}')" "$bajty" "$arch" "$apk"
echo "--- najcięższe pliki w APK (po kompresji, kB) ---"
python3 -I - "$apk" <<'PY'
import sys, zipfile
z = zipfile.ZipFile(sys.argv[1])
for i in sorted(z.infolist(), key=lambda i: -i.compress_size)[:6]:
    print(f"{i.compress_size/1024:8.0f}  {i.filename}")
PY
sdk=/danaco-nexus/danaco-programs/code/android/sdk
aps=$(ls "$sdk"/build-tools/*/apksigner | sort -V | tail -1)
echo "--- podpis ---"
"$aps" verify --print-certs "$apk" 2>&1 | grep -E 'DN:|Verifies' | head -3 || true
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `expo-nowy` · danaco-id-1250 · plik `scripts/pomiar-apk.sh`
