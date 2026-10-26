#!/usr/bin/env bash
# skill: codeql | danaco-id: danaco-id-0059 | program: codeql | plik: scripts/budowa-bazy.sh
# Buduje bazę CodeQL dla jednego języka i wypisuje czas oraz rozmiar jednym wierszem TSV.
set -euo pipefail

uzycie() {
  echo "uzycie: budowa-bazy.sh JEZYK KATALOG_ZRODEL BAZA [--polecenie 'POLECENIE BUDOWY'] [--watki N]" >&2
  echo "  JEZYK: python, javascript, go, java, csharp, cpp, ruby, rust, swift, actions" >&2
  exit 3
}

[ $# -ge 3 ] || uzycie
jezyk=$1
zrodla=$2
baza=$3
shift 3
polecenie=""
watki=4
while [ $# -gt 0 ]; do
  case $1 in
    --polecenie) polecenie=$2; shift 2 ;;
    --watki) watki=$2; shift 2 ;;
    *) uzycie ;;
  esac
done

if [ "$watki" -gt 4 ]; then
  echo "budowa-bazy: ponad 4 watki to proba ciezka - uruchom przez ciezka-proba.sh" >&2
  exit 3
fi

opcje=(--language="$jezyk" --source-root="$zrodla" --threads="$watki" --overwrite)
[ -n "$polecenie" ] && opcje+=(--command="$polecenie")

start=$(date +%s.%N)
if ! nice -n 10 codeql database create "$baza" "${opcje[@]}" >"$baza.log" 2>&1; then
  echo "budowa-bazy: blad budowy, koniec dziennika:" >&2
  tail -15 "$baza.log" >&2
  exit 2
fi
koniec=$(date +%s.%N)

czas=$(awk -v a="$start" -v b="$koniec" 'BEGIN { printf "%.1f", b - a }')
rozmiar=$(du -sm "$baza" | cut -f1)
printf '%s\t%s s\t%s MB\t%s\n' "$jezyk" "$czas" "$rozmiar" "$baza"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `codeql` · danaco-id-0059 · plik `scripts/budowa-bazy.sh`
