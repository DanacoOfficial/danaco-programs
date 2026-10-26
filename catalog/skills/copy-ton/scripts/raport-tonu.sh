#!/usr/bin/env bash
# skill: copy-ton
# danaco-id: danaco-id-0386
# program: copy-ton
# plik: scripts/raport-tonu.sh
# Uruchamia copy-ton dla kilku wersji tekstu z tym samym tonem docelowym i wypisuje wyniki jedna pod drugą z nagłówkiem
# nazwy pliku, żeby porównać ton przed i po redakcji. Wyniki zapisuje też w plikach NAZWA.ton.txt obok tekstów.
# Użycie: raport-tonu.sh TON_DOCELOWY PLIK [PLIK ...]
cel="${1:?podaj ton docelowy, np. przyjazny-swobodny}"
shift
if [ "$#" -eq 0 ]; then
  echo "BŁĄD: podaj co najmniej jeden plik tekstu" >&2
  exit 2
fi
for plik in "$@"; do
  [ -r "$plik" ] || { echo "BŁĄD: nie można odczytać pliku $plik" >&2; exit 1; }
  echo "=== ${plik} (cel: ${cel})"
  copy-ton "$plik" --cel "$cel" | tee "${plik%.*}.ton.txt"
done

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `copy-ton` · danaco-id-0386 · plik `scripts/raport-tonu.sh`
