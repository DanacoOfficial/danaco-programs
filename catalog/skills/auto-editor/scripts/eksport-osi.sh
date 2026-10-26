#!/bin/sh
# skill: auto-editor
# danaco-id: danaco-id-1127
# program: auto-editor
# plik: scripts/eksport-osi.sh
#
# Eksport osi czasu auto-editor z kontrolą nazwy wyniku. auto-editor bierze z -o tylko rdzeń nazwy
# i dokleja rozszerzenie trybu, więc skrypt wylicza prawdziwą nazwę i sprawdza, czy plik powstał.
# Użycie: eksport-osi.sh NAGRANIE RDZEN TRYB [opcje auto-editor...]
# TRYB: kdenlive | resolve | premiere | shotcut | v3. Wypisuje ścieżkę wyniku; kod 1, gdy go brak.

if [ "$#" -lt 3 ]; then
  echo "Użycie: eksport-osi.sh NAGRANIE RDZEN TRYB [opcje auto-editor...]" >&2
  exit 2
fi
nagranie=$1
rdzen=${2%.*}
tryb=$3
shift 3
case "$tryb" in
  kdenlive) rozszerzenie=kdenlive ;;
  resolve) rozszerzenie=fcpxml ;;
  premiere) rozszerzenie=xml ;;
  shotcut) rozszerzenie=mlt ;;
  v3) rozszerzenie=v3 ;;
  *) echo "Nieznany tryb eksportu: $tryb" >&2; exit 2 ;;
esac
auto-editor "$nagranie" --export "$tryb" -o "$rdzen.$rozszerzenie" --progress none "$@" >/dev/null || exit 1
if [ -s "$rdzen.$rozszerzenie" ]; then
  echo "$rdzen.$rozszerzenie"
else
  echo "Brak pliku wyniku: $rdzen.$rozszerzenie" >&2
  exit 1
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `auto-editor` · danaco-id-1127 · plik `scripts/eksport-osi.sh`
