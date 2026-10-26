#!/usr/bin/env bash
# skill: journalctl
# danaco-id: danaco-id-1201
# program: journalctl
# plik: scripts/przyczyna-restartu.sh
# Zestawia dowody przyczyny restartu: listę rozruchów, ostatnie wiersze poprzedniego rozruchu i słowa kluczowe zamknięcia.
# Użycie: przyczyna-restartu.sh [NR_ROZRUCHU=-1]
# Zmienna DZIENNIK wskazuje polecenie dziennika (domyślnie "sudo journalctl"). Bez uprawnień wynik jest niepełny.
# Zamknięcie czyste kończy się wierszem "Journal stopped" i celem reboot.target albo poweroff.target;
# brak takiego wiersza oznacza przerwanie bez zamknięcia (zanik zasilania, panika jądra, twardy reset).
set -euo pipefail
nr="${1:--1}"
dz="${DZIENNIK:-sudo journalctl}"
echo "== rozruchy"
$dz -q --no-pager --list-boots | tail -n 4
echo "== koniec rozruchu $nr (ostatnie 6 wierszy)"
$dz -q --no-pager -b "$nr" -n 6 -o short-iso | cut -c1-170
echo "== sygnały zamknięcia w rozruchu $nr"
$dz -q --no-pager -b "$nr" -o short-iso \
  -g 'Reached target (reboot|poweroff|halt|kexec)|Journal stopped|Kernel panic|Watchdog|watchdog did not stop|Received SIGTERM from PID 1|Power key|System is rebooting|System is powering down' \
  | cut -c1-170 | tail -n 8
echo "== kto zlecił restart (logind, ssh, unattended-upgrades)"
$dz -q --no-pager -b "$nr" -o short-iso \
  -g 'System is (rebooting|powering)|Reboot|Rebooting|unattended-upgrade.*(reboot|Rebooting)|shutdown.*scheduled' \
  | cut -c1-170 | tail -n 5

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `journalctl` · danaco-id-1201 · plik `scripts/przyczyna-restartu.sh`
