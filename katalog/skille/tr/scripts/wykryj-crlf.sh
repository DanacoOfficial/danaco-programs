#!/usr/bin/env bash
# skill: tr
# danaco-id: danaco-id-0226
# program: tr
# plik: scripts/wykryj-crlf.sh
# Podaje, ile znaków CR (końce linii z Windows) jest w pliku, i opcjonalnie zapisuje wersję z LF.
# Użycie: wykryj-crlf.sh PLIK_WEJSCIOWY [PLIK_WYJSCIOWY]
plik="${1:?podaj plik wejściowy}"
wyjscie="${2:-}"
[ -r "$plik" ] || { echo "BŁĄD: nie można odczytać pliku $plik" >&2; exit 1; }
liczba="$(tr -cd '\r' < "$plik" | wc -c)"
echo "znaków CR w ${plik}: ${liczba}"
if [ -n "$wyjscie" ]; then
  tr -d '\r' < "$plik" > "$wyjscie"
  echo "zapisano ${wyjscie}: $(tr -cd '\r' < "$wyjscie" | wc -c) znaków CR"
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tr` · danaco-id-0226 · plik `scripts/wykryj-crlf.sh`
