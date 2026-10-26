#!/usr/bin/env bash
# skill: qmake6
# danaco-id: danaco-id-0842
# program: qmake6
# plik: scripts/buduj-poza-zrodlami.sh
# Buduje projekt Qt z pliku .pro w osobnym katalogu (źródła zostają czyste) i wypisuje ścieżkę binarki.
# Użycie: buduj-poza-zrodlami.sh PLIK.pro [KATALOG_BUDOWY] [KONFIGURACJA]
# KONFIGURACJA: release (domyślnie) lub debug. Liczba zadań make jest ograniczona do 4.
# Kody wyjścia: 0 zbudowano, 1 błąd qmake lub make, 2 błąd użycia.
set -euo pipefail

projekt=${1:-}
budowa=${2:-build}
konfiguracja=${3:-release}
if [ ! -f "$projekt" ] || { [ "$konfiguracja" != release ] && [ "$konfiguracja" != debug ]; }; then
  echo "BŁĄD: użycie: buduj-poza-zrodlami.sh PLIK.pro [KATALOG_BUDOWY] [release|debug]" >&2
  exit 2
fi
projekt=$(readlink -f "$projekt")
mkdir -p "$budowa"
cd "$budowa"

export LANG=C.UTF-8
if ! qmake6 "$projekt" "CONFIG+=$konfiguracja" > qmake.log 2>&1; then
  grep -m3 'ERROR' qmake.log >&2 || tail -n 3 qmake.log >&2
  exit 1
fi
if ! nice -n 10 make -j4 > make.log 2>&1; then
  grep -m5 -E 'error|undefined reference' make.log >&2 || tail -n 5 make.log >&2
  exit 1
fi
cel=$(sed -n 's/^TARGET *= *//p' Makefile | head -n 1)
echo "zbudowano: $PWD/$cel ($konfiguracja)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `qmake6` · danaco-id-0842 · plik `scripts/buduj-poza-zrodlami.sh`
