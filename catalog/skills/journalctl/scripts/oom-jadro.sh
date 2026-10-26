#!/usr/bin/env bash
# skill: journalctl
# danaco-id: danaco-id-1201
# program: journalctl
# plik: scripts/oom-jadro.sh
# Wyciąga z dziennika jądra istotne wiersze OOM killera, bez kilkudziesięciu wierszy śladu stosu.
# Użycie: oom-jadro.sh [opcje journalctl, np. -b -1 albo --since -1d]
# Zmienna DZIENNIK wskazuje polecenie dziennika (domyślnie "sudo journalctl": komunikaty jądra są w dzienniku systemowym).
# Wiersz constraint=CONSTRAINT_MEMCG to przekroczony limit pamięci grupy (usługi), CONSTRAINT_NONE to brak pamięci w całym serwerze.
set -euo pipefail
${DZIENNIK:-sudo journalctl} -q --no-pager -k -o short-iso "${@:--b}" \
  -g 'invoked oom-killer|Out of memory: Killed|Memory cgroup out of memory|oom-kill:constraint|oom_reaper: reaped' \
  | cut -c1-230

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `journalctl` · danaco-id-1201 · plik `scripts/oom-jadro.sh`
