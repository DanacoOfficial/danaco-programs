#!/usr/bin/env bash
# skill: fastboot
# danaco-id: danaco-id-0938
# program: fastboot
# plik: scripts/odczyt-urzadzenia.sh
# Bezpieczny odczyt informacji z telefonu w trybie fastboot: tylko devices i getvar, każde z limitem czasu.
# Użycie: odczyt-urzadzenia.sh [numer_seryjny]
# Kod wyjścia: 0 odczytano urządzenie, 1 brak urządzenia w trybie fastboot, 2 kilka urządzeń bez wskazania numeru.
set -uo pipefail

numer=${1:-}
lista=$(timeout 10 fastboot devices 2> /dev/null | awk '{ print $1 }')

if [ -z "$lista" ]; then
  echo "brak urządzenia w trybie fastboot (adb reboot bootloader, kabel, reguły USB)" >&2
  exit 1
fi

if [ -z "$numer" ]; then
  if [ "$(printf '%s\n' "$lista" | wc -l)" -gt 1 ]; then
    echo "kilka urządzeń; podaj numer seryjny:" >&2
    printf '%s\n' "$lista" | sed 's/^/  /' >&2
    exit 2
  fi
  numer=$lista
fi

echo "urządzenie: $numer"
for zmienna in product serialno version-bootloader unlocked secure current-slot slot-count is-userspace max-download-size; do
  wartosc=$(timeout 15 fastboot -s "$numer" getvar "$zmienna" 2>&1 | sed -n "s/^$zmienna: *//p" | head -1)
  printf '  %-20s %s\n' "$zmienna" "${wartosc:-brak}"
done

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `fastboot` · danaco-id-0938 · plik `scripts/odczyt-urzadzenia.sh`
