#!/usr/bin/env bash
# skill: idevice-id
# danaco-id: danaco-id-0942
# program: idevice_id
# plik: scripts/stan-srodowiska.sh
# Rozpoznaje stan środowiska dla rodziny libimobiledevice: brak demona, brak urządzenia albo gotowe.
# Użycie: stan-srodowiska.sh
# Kod wyjścia: 0 urządzenie widoczne, 1 brak urządzenia, 3 brak demona usbmuxd.
set -uo pipefail

echo "stan środowiska:"

if ! pgrep -x usbmuxd > /dev/null; then
  echo "  usbmuxd: nie działa (brak procesu)"
  if [ -S /var/run/usbmuxd ]; then
    echo "  gniazdo /var/run/usbmuxd istnieje, ale bez demona nie wystarcza"
  fi
  echo "werdykt: brak-demona"
  exit 3
fi
echo "  usbmuxd: działa"

lista=$(timeout 10 idevice_id -l < /dev/null 2>&1)
kod=$?
if [ "$kod" -ne 0 ]; then
  echo "  idevice_id -l: $lista (kod $kod)"
  echo "werdykt: brak-demona"
  exit 3
fi

if [ -z "$lista" ]; then
  echo "  urządzenia: brak (kabel, odblokowany ekran, zaufanie komputera)"
  echo "werdykt: brak-urzadzenia"
  exit 1
fi

liczba=$(printf '%s\n' "$lista" | wc -l)
echo "  urządzenia: $liczba"
printf '%s\n' "$lista" | sed 's/^/  UDID: /'
echo "werdykt: gotowe"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `idevice-id` · danaco-id-0942 · plik `scripts/stan-srodowiska.sh`
