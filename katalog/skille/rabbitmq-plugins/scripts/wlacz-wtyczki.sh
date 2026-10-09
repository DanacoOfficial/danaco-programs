#!/usr/bin/env bash
# skill: rabbitmq-plugins
# danaco-id: danaco-id-0324
# program: rabbitmq-plugins
# plik: scripts/wlacz-wtyczki.sh
# Włącza wtyczki w pliku enabled_plugins projektu bez działającego węzła (--offline) i wypisuje zawartość pliku.
# Odmawia pracy na pliku wewnątrz /danaco-nexus/danaco-programs (katalog tylko do odczytu).
# Użycie: wlacz-wtyczki.sh PLIK_ENABLED_PLUGINS WTYCZKA [WTYCZKA ...]
plik="${1:?podaj plik enabled_plugins w katalogu projektu}"
shift
if [ "$#" -eq 0 ]; then
  echo "BŁĄD: podaj co najmniej jedną wtyczkę, np. rabbitmq_management" >&2
  exit 2
fi
mkdir -p "$(dirname "$plik")"
plik="$(cd "$(dirname "$plik")" && pwd)/$(basename "$plik")"
case "$plik" in
  /danaco-nexus/danaco-programs/*) echo "BŁĄD: plik nie może leżeć w /danaco-nexus/danaco-programs" >&2; exit 1 ;;
esac
RABBITMQ_ENABLED_PLUGINS_FILE="$plik" rabbitmq-plugins --offline enable "$@" || exit 1
echo "plik: ${plik}"
echo "zawartość: $(cat "$plik")"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rabbitmq-plugins` · danaco-id-0324 · plik `scripts/wlacz-wtyczki.sh`
