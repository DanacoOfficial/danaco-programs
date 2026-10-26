#!/usr/bin/env bash
# skill: shadcn
# danaco-id: danaco-id-1102
# program: shadcn
# plik: scripts/szkielet-aplikacji.sh
# Zakłada projekt Vite z shadcn/ui (init bez pytań), dodaje komponenty wzorca, dokłada zależności
# (kroje), nakłada pliki wzorca z assets/wzorce i sprawdza typy oraz budowę.
# Użycie: szkielet-aplikacji.sh KATALOG [--wzorzec faktury|faktury-domyslne] [--baza radix|base]
# Katalog nie może istnieć. Wymaga sieci (npm). Kod wyjścia 0 = typy i budowa przeszły.
set -euo pipefail

skill=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
wzorzec=faktury
baza=radix
katalog=""
while [ "$#" -gt 0 ]; do
  case "$1" in
    --wzorzec) wzorzec=$2; shift 2 ;;
    --baza) baza=$2; shift 2 ;;
    -*) echo "Nieznana opcja: $1" >&2; exit 2 ;;
    *) katalog=$1; shift ;;
  esac
done
if [ -z "$katalog" ]; then
  echo "Użycie: $0 KATALOG [--wzorzec NAZWA] [--baza radix|base]" >&2
  exit 2
fi
if [ -e "$katalog" ]; then
  echo "Katalog $katalog już istnieje; szkielet nie nadpisuje projektów." >&2
  exit 1
fi
zrodlo="$skill/assets/wzorce/$wzorzec"
if [ ! -d "$zrodlo/src" ] || [ ! -f "$zrodlo/wzorzec.json" ]; then
  echo "Brak wzorca: $zrodlo" >&2
  exit 2
fi

pole() {
  python3 -I -c 'import json, sys; w = json.load(open(sys.argv[1]))[sys.argv[2]]; print(" ".join(w) if isinstance(w, list) else w)' "$zrodlo/wzorzec.json" "$1"
}
komponenty=$(pole komponenty)
zaleznosci=$(pole zaleznosci)
tytul=$(pole tytul)

mkdir -p "$(dirname "$katalog")"
rodzic=$(cd "$(dirname "$katalog")" && pwd)
nazwa=$(basename "$katalog")
katalog="$rodzic/$nazwa"

cd "$rodzic"
timeout 500 nice -n 10 shadcn init -t vite -b "$baza" -p nova -n "$nazwa" --no-monorepo -y < /dev/null > "$nazwa.init.log" 2>&1
cd "$katalog"
if [ ! -f components.json ]; then
  echo "init nie utworzył components.json; log: $rodzic/$nazwa.init.log" >&2
  exit 1
fi
rm -f "$rodzic/$nazwa.init.log"

# shellcheck disable=SC2086
timeout 300 shadcn add $komponenty -y --overwrite < /dev/null > add.log 2>&1 || true
for komponent in $komponenty; do
  if [ ! -f "src/components/ui/$komponent.tsx" ]; then
    echo "Brak komponentu $komponent po add; log: $katalog/add.log" >&2
    exit 1
  fi
done
rm -f add.log

if [ -n "$zaleznosci" ]; then
  # shellcheck disable=SC2086
  timeout 300 nice -n 10 npm install --no-audit --no-fund $zaleznosci > /dev/null 2>&1
fi

cp -r "$zrodlo/src/." src/
cp "$zrodlo/wzorzec.json" .
sed -i 's|<html lang="en">|<html lang="pl">|; /vite.svg/d' index.html
sed -i "s|<title>.*</title>|<title>$tytul</title>|" index.html

timeout 300 nice -n 10 npx --no-install tsc -b
timeout 300 nice -n 10 npx --no-install vite build > /dev/null
echo "Szkielet gotowy: $katalog (wzorzec $wzorzec, baza $baza, typy i budowa przeszły)"

# ---
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `shadcn` · danaco-id-1102 · plik `scripts/szkielet-aplikacji.sh`
