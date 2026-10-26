#!/bin/bash
# skill: curl
# danaco-id: danaco-id-0261
# program: curl
# plik: scripts/serwer-testowy.sh
# Użycie: . "$SKILL_DIR/scripts/serwer-testowy.sh"   (wczytanie do bieżącej powłoki, nie uruchomienie)
# Uruchamia serwer scripts/serwer-testowy.py w tle na wolnym porcie powyżej 20000, czeka na gotowość, ustawia zmienną
# URL (adres serwera) i zatrzymuje serwer przy wyjściu z powłoki. Zmienna SERWER_PORT może wskazać własny port.

SKRYPTY="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERWER_PORT="${SERWER_PORT:-$((21000 + RANDOM % 4000))}"
URL="http://127.0.0.1:$SERWER_PORT"
export URL
export NO_PROXY="127.0.0.1,localhost" no_proxy="127.0.0.1,localhost"

python3 "$SKRYPTY/serwer-testowy.py" "$SERWER_PORT" 120 &
SERWER_PID=$!
trap 'kill "$SERWER_PID" 2>/dev/null' EXIT

for _ in $(seq 1 50); do
    if curl --noproxy '*' -s -o /dev/null "$URL/liczby.txt"; then
        return 0 2>/dev/null || exit 0
    fi
    sleep 0.2
done
echo "serwer testowy nie wystartowal na porcie $SERWER_PORT" >&2
return 1 2>/dev/null || exit 1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `curl` · danaco-id-0261 · plik `scripts/serwer-testowy.sh`
