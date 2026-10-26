#!/usr/bin/env bash
# skill: sam3
# danaco-id: danaco-id-1167
# program: sam3
# plik: scripts/film-probny.sh
# Film próbny ze znanym ruchem: czerwone koło o promieniu 35 px przesuwa się z x=60 do x=250 (y=120) na tle z teksturą,
# 20 klatek 320x240, 10 kl./s. Znane położenie pozwala sprawdzić śledzenie liczbowo (scripts/kontrola-masek.py).
# Użycie: film-probny.sh WYNIK.mp4
set -euo pipefail
[ $# -eq 1 ] || { echo "użycie: film-probny.sh WYNIK.mp4" >&2; exit 2; }
ffmpeg -nostdin -v error -y -f lavfi -i "nullsrc=s=320x240:r=10:d=2,geq=r='if(lt(hypot(X-(60+100*T),Y-120),35),220,60+40*sin(X/9)*sin(Y/7))':g='if(lt(hypot(X-(60+100*T),Y-120),35),40,90+30*sin(X/11))':b='if(lt(hypot(X-(60+100*T),Y-120),35),40,70)'" \
  -c:v libx264 -pix_fmt yuv420p "$1"
echo "zapisano $1"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `sam3` · danaco-id-1167 · plik `scripts/film-probny.sh`
