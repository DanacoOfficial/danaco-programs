#!/usr/bin/env bash
# skill: journalctl
# danaco-id: danaco-id-1201
# program: journalctl
# plik: scripts/okno-wokol.sh
# Pokazuje wpisy z okna wokół zdarzenia, maskuje sekrety i obcina długie wiersze.
# Użycie: okno-wokol.sh "RRRR-MM-DD GG:MM:SS" [SEKUNDY_PRZED_I_PO=30] [PRIORYTET_MAX=7]
# Zmienna DZIENNIK wskazuje polecenie dziennika (domyślnie journalctl; na danaco-nexus dla całego dziennika "sudo journalctl").
# Czas jest w UTC, jak dziennik serwera.
set -euo pipefail
czas="${1:?podaj czas zdarzenia, np. \"2026-10-10 21:14:17\"}"
okno="${2:-30}"
prio="${3:-7}"
katalog=$(dirname "$(readlink -f "$0")")
od=$(date -u -d "$czas UTC - $okno seconds" '+%Y-%m-%d %H:%M:%S')
do_=$(date -u -d "$czas UTC + $okno seconds" '+%Y-%m-%d %H:%M:%S')
${DZIENNIK:-journalctl} -q --no-pager --utc --since "$od" --until "$do_" -p "$prio" -o short-iso-precise \
  | bash "$katalog/maskuj-sekrety.sh" | cut -c1-220

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `journalctl` · danaco-id-1201 · plik `scripts/okno-wokol.sh`
