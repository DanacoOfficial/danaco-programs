#!/bin/bash
# skill: radicale
# danaco-id: danaco-id-0330
# program: radicale
# plik: scripts/radicale-testowy.sh
# Użycie: . "$SKILL_DIR/scripts/radicale-testowy.sh"   (wczytanie do bieżącej powłoki, nie uruchomienie)
# Zmienne opcjonalne przed wczytaniem: RADICALE_PRAWA=zespol (reguły z assets/prawa-zespol.ini), RADICALE_HASLO (domyślnie
# haslo123), RADICALE_PORT, RADICALE_KATALOG (domyślnie ./radicale-test).
# Zakłada w katalogu roboczym konta jan, anna i ola (htpasswd bcrypt), uruchamia radicale w tle na 127.0.0.1 i wolnym
# porcie powyżej 20000, czeka na gotowość, ustawia URL i zatrzymuje serwer przy wyjściu z powłoki.

SKRYPTY_RADICALE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RADICALE_KATALOG="${RADICALE_KATALOG:-$PWD/radicale-test}"
RADICALE_PORT="${RADICALE_PORT:-$((21000 + RANDOM % 4000))}"
RADICALE_HASLO="${RADICALE_HASLO:-haslo123}"
URL="http://127.0.0.1:$RADICALE_PORT"
export URL RADICALE_HASLO
export NO_PROXY="127.0.0.1,localhost" no_proxy="127.0.0.1,localhost"

mkdir -p "$RADICALE_KATALOG/dane"
for konto in jan anna ola; do
    (umask 077; printf '%s\n' "$RADICALE_HASLO" | radicale-haslo "$konto" "$RADICALE_KATALOG/users" > /dev/null)
done

opcje_praw=()
if [ "${RADICALE_PRAWA:-}" = "zespol" ]; then
    cp "$SKRYPTY_RADICALE/../assets/prawa-zespol.ini" "$RADICALE_KATALOG/rights"
    opcje_praw=(--rights-type from_file --rights-file "$RADICALE_KATALOG/rights")
fi

radicale --server-hosts "127.0.0.1:$RADICALE_PORT" \
    --auth-type htpasswd --auth-htpasswd-filename "$RADICALE_KATALOG/users" --auth-htpasswd-encryption bcrypt \
    --auth-cache-logins True --storage-filesystem-folder "$RADICALE_KATALOG/dane" \
    ${opcje_praw[@]+"${opcje_praw[@]}"} > "$RADICALE_KATALOG/radicale.log" 2>&1 &
RADICALE_PID=$!
trap 'kill "$RADICALE_PID" 2>/dev/null' EXIT

for _ in $(seq 1 50); do
    kod="$(curl -s -o /dev/null -w '%{http_code}' --max-time 2 "$URL/" || true)"
    if [ "$kod" != "000" ]; then
        return 0 2>/dev/null || exit 0
    fi
    sleep 0.2
done
echo "radicale nie wystartowal na porcie $RADICALE_PORT" >&2
return 1 2>/dev/null || exit 1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `radicale` · danaco-id-0330 · plik `scripts/radicale-testowy.sh`
