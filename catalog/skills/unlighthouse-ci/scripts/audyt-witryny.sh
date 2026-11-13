#!/bin/bash
# skill: unlighthouse-ci
# danaco-id: danaco-id-1058
# program: unlighthouse-ci
# plik: scripts/audyt-witryny.sh
# Uruchamia unlighthouse-ci z prywatnym TMPDIR i po zakończeniu zamyka Chrome, który został po przebiegu.
# Unlighthouse 0.19 zostawia osierocony Chrome (puppeteer startuje go w osobnej sesji, więc kill grupy nie
# wystarcza); profil Chrome leży w TMPDIR, po nim poznajemy procesy tego przebiegu.
# Użycie: audyt-witryny.sh <opcje unlighthouse-ci>   kod wyjścia = kod unlighthouse-ci
set -uo pipefail
# Krótka ścieżka: gniazdo SingletonSocket Chrome w profilu nie może przekroczyć 107 znaków.
prywatny=$(mktemp -d "/danaco-nexus/danaco-cache/accounts/$(id -un)/tmp/ul-XXXXXX")
TMPDIR="$prywatny" unlighthouse-ci "$@"
kod=$?
pkill -f -- "--user-data-dir=$prywatny/" 2>/dev/null
sleep 1
pkill -9 -f -- "--user-data-dir=$prywatny/" 2>/dev/null
rm -rf "$prywatny"
exit "$kod"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `unlighthouse-ci` · danaco-id-1058 · plik `scripts/audyt-witryny.sh`
