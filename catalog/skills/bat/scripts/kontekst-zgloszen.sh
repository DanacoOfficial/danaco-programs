#!/usr/bin/env bash
# skill: bat | danaco-id: danaco-id-0637 | program: bat | plik: scripts/kontekst-zgloszen.sh
#
# Czyta ze standardowego wejścia zgłoszenia w formacie plik:linia:kolumna: komunikat
# i dla każdego pokazuje fragment pliku z numerami wierszy poleceniem bat.
# Użycie: narzedzie | kontekst-zgloszen.sh [-k LICZBA_WIERSZY_KONTEKSTU] [-m MAKSYMALNA_LICZBA_ZGLOSZEN]

set -eu

kontekst=1
maksimum=20

while getopts "k:m:" opcja; do
  case "$opcja" in
    k) kontekst="$OPTARG" ;;
    m) maksimum="$OPTARG" ;;
    *) echo "Użycie: $0 [-k kontekst] [-m maksimum]" >&2; exit 2 ;;
  esac
done

case "$kontekst$maksimum" in
  *[!0-9]*) echo "Opcje -k i -m wymagają liczb całkowitych." >&2; exit 2 ;;
esac

licznik=0
while IFS=: read -r plik linia kolumna reszta; do
  [ "$licznik" -lt "$maksimum" ] || break
  case "$linia" in
    ''|*[!0-9]*) continue ;;
  esac
  if [ ! -f "$plik" ]; then
    echo "== $plik:$linia: brak pliku" >&2
    continue
  fi
  echo "== $plik:$linia:$kolumna$reszta"
  bat --paging=never --color=never -n -r "$linia::$kontekst" "$plik"
  licznik=$((licznik + 1))
done

echo "Pokazano zgłoszeń: $licznik"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `bat` · danaco-id-0637 · plik `scripts/kontekst-zgloszen.sh`
