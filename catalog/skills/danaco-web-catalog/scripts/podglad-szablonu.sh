#!/bin/bash
# skill: danaco-web-catalog
# danaco-id: danaco-id-0099
# program: danaco-web-catalog
# plik: scripts/podglad-szablonu.sh
# Instaluje zawsze npm (pnpm kończy się kodem 1 przy zablokowanych skryptach budowania, np. esbuild).
# Użycie: podglad-szablonu.sh KATALOG_ZRODEL KATALOG_ROBOCZY PORT TRASA [DODATKOWE_PAKIETY]
# Kopiuje szablon (Next, Vite) do katalogu roboczego, instaluje zależności, buduje wersję produkcyjną, uruchamia ją
# i robi zrzuty desktop.png oraz telefon.png w KATALOG_ROBOCZY/zrzuty. Wersja produkcyjna jest obowiązkowa: serwer
# deweloperski Next nie rysuje wykresów recharts w zrzucie. Szablon wymagający kluczy (Clerk, baza) nie ruszy bez ich
# atrap w zmiennych środowiska; uruchom skrypt z wyeksportowanymi atrapami. Ciężka próba: tylko przez ciezka-proba.sh.
set -u
Z=$1; R=$2; P=$3; TR=$4; DOD=${5:-}
S=$(dirname "$(readlink -f "$0")")
rm -rf "$R/app"; mkdir -p "$R/app" "$R/zrzuty"
cp -r "$Z"/. "$R/app"/ && cd "$R/app" || exit 1
npm install --legacy-peer-deps --no-audit --no-fund > "$R/instalacja.log" 2>&1
[ $? -eq 0 ] || { echo "instalacja kod != 0, zobacz $R/instalacja.log"; exit 1; }
[ -n "$DOD" ] && npm install --legacy-peer-deps --no-audit --no-fund $DOD >> "$R/instalacja.log" 2>&1
if [ -x node_modules/.bin/next ]; then
  NEXT_TELEMETRY_DISABLED=1 node_modules/.bin/next build > "$R/budowa.log" 2>&1 || { echo "budowa kod != 0, zobacz $R/budowa.log"; exit 1; }
  PORT=$P node_modules/.bin/next start -p "$P" > "$R/serwer.log" 2>&1 &
else
  node_modules/.bin/vite build > "$R/budowa.log" 2>&1 || { echo "budowa kod != 0, zobacz $R/budowa.log"; exit 1; }
  node_modules/.bin/vite preview --host 127.0.0.1 --port "$P" --strictPort > "$R/serwer.log" 2>&1 &
fi
PID=$!
trap 'kill $PID 2>/dev/null; pkill -P $PID 2>/dev/null' EXIT
for i in $(seq 1 60); do c=$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:$P$TR"); [ "$c" = 200 ] && break; sleep 2; done
echo "odpowiedź serwera: $c"
[ "$c" = 200 ] || exit 1
NODE_PATH=/danaco-nexus/danaco-programs/code/node/lib/node_modules node "$S/zrzut-strony.cjs" "http://127.0.0.1:$P$TR" "$R/zrzuty"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-web-catalog` · danaco-id-0099 · plik `scripts/podglad-szablonu.sh`
