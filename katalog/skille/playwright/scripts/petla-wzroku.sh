#!/usr/bin/env bash
# skill: playwright
# danaco-id: danaco-id-1046
# program: playwright
# plik: scripts/petla-wzroku.sh
# Jeden obrót pętli „zbuduj → zrzut → oceń”: serwuje katalog ze stroną na porcie powyżej 20000,
# uruchamia ocena-wizualna.mjs w trzech szerokościach i wypisuje ścieżki zrzutów do obejrzenia.
# Użycie: petla-wzroku.sh KATALOG_STRONY [PLIK=index.html] [WYNIKI=ocena] [argumenty ocena-wizualna.mjs]
# Kod wyjścia: kod oceny (0 czysto, 1 błędy), 2 błąd uruchomienia.
set -u
KATALOG="${1:?podaj katalog ze stroną}"; PLIK="${2:-index.html}"; WYNIKI="${3:-ocena}"
shift $(( $# < 3 ? $# : 3 ))
[ -f "$KATALOG/$PLIK" ] || { echo "brak pliku $KATALOG/$PLIK" >&2; exit 2; }
SKRYPTY="$(cd "$(dirname "$0")" && pwd)"
PORT=$((20000 + RANDOM % 20000))
python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$KATALOG" >/dev/null 2>&1 &
SERWER=$!
trap 'kill "$SERWER" 2>/dev/null' EXIT
sleep 1
export PLAYWRIGHT_BROWSERS_PATH=/danaco-nexus/danaco-programs/web/playwright
node "$SKRYPTY/ocena-wizualna.mjs" "http://127.0.0.1:$PORT/$PLIK" --katalog "$WYNIKI" "$@"
KOD=$?
echo "OBEJRZYJ (Read na PNG): $(ls "$WYNIKI"/*.png 2>/dev/null | grep -v roznica- | tr '\n' ' ')"
exit $KOD

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `playwright` · danaco-id: danaco-id-1046 · plik `scripts/petla-wzroku.sh`
