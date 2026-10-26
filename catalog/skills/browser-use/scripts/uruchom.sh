#!/bin/sh
# skill: browser-use
# danaco-id: danaco-id-1064
# program: browser-use
# plik: scripts/uruchom.sh
# Uruchamia plik Pythona (kroki browser-use) w przeglądarce z podanym portem, w osobnym demonie, i zatrzymuje demona po zakończeniu.
# Użycie: uruchom.sh PORT NAZWA_DEMONA plik.py   (NAZWA_DEMONA: własna krótka nazwa zadania, np. rejestracja-klienta)
# Plik ma używać pomocników browser-use (new_tab, js, click_at_xy itd.); bez znacznika karty w tytule, bo BH_TAB_MARKER=0.
set -eu
port="${1:?użycie: uruchom.sh PORT NAZWA_DEMONA plik.py}"
nazwa="${2:?brak nazwy demona}"
plik="${3:?brak pliku .py}"
export BU_NAME="$nazwa" BU_CDP_URL="http://127.0.0.1:$port" BH_TAB_MARKER=0
kod=0
browser-use < "$plik" || kod=$?
browser-use --reload > /dev/null 2>&1 || true
exit "$kod"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `browser-use` · danaco-id-1064 · plik `scripts/uruchom.sh`
