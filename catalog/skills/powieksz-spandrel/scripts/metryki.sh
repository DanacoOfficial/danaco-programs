#!/bin/bash
# skill: powieksz-spandrel
# danaco-id: danaco-id-1279
# program: powieksz-spandrel
# plik: scripts/metryki.sh
# PSNR i SSIM wyniku względem wzorca tego samego rozmiaru: metryki.sh WYNIK.png WZORZEC.png
set -uo pipefail
export LC_ALL=C
wynik=${1:?podaj wynik}
wzorzec=${2:?podaj wzorzec}
psnr=$(ffmpeg -nostdin -hide_banner -i "$wynik" -i "$wzorzec" -lavfi "[0:v][1:v]psnr" -f null - 2>&1 | grep -o "average:[0-9.a-z]*" | head -1 | cut -d: -f2)
ssim=$(ffmpeg -nostdin -hide_banner -i "$wynik" -i "$wzorzec" -lavfi "[0:v][1:v]ssim" -f null - 2>&1 | grep -o "All:[0-9.]*" | head -1 | cut -d: -f2)
echo "PSNR ${psnr} dB, SSIM ${ssim}"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `powieksz-spandrel` · danaco-id-1279 · plik `scripts/metryki.sh`
