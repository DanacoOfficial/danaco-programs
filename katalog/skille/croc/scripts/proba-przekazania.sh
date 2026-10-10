#!/bin/bash
# skill: croc
# danaco-id: danaco-id-0260
# program: croc
# plik: scripts/proba-przekazania.sh
# Próba przekazania pliku przez własny przekaźnik croc na 127.0.0.1: losowy kod i hasło przekaźnika
# w plikach 0600, nadawca z --no-local, odbiór z kontrolą sha256, próba ze złym hasłem, sprzątanie.
# Użycie: proba-przekazania.sh PLIK
set -uo pipefail
plik=${1:?podaj plik do przekazania}
umask 077
wolna_pula() {
  python3 - <<'PY'
import random, socket
for _ in range(200):
    baza = random.randint(20000, 60000)
    try:
        gniazda = []
        for p in range(baza, baza + 5):
            s = socket.socket(); s.bind(("127.0.0.1", p)); gniazda.append(s)
        print(baza)
        break
    except OSError:
        pass
PY
}
PORT=$(wolna_pula)
python3 -c "import secrets; print('-'.join(secrets.token_hex(3) for _ in range(3)))" > kod
python3 -c "import secrets; print(secrets.token_hex(8))" > haslo-przekaznika
CROC_PASS="$(< haslo-przekaznika)" croc relay --host 127.0.0.1 --port "$PORT" > relay.log 2>&1 < /dev/null &
echo $! > relay.pid
sleep 1
CROC_PASS="$(< haslo-przekaznika)" CROC_SECRET="$(< kod)" timeout 60 croc --relay "127.0.0.1:$PORT" send --no-local "$plik" > nadawca.log 2>&1 < /dev/null &
nadawca=$!
sleep 1
mkdir -p odbior
if CROC_PASS="$(< haslo-przekaznika)" CROC_SECRET="$(< kod)" timeout 60 croc --relay "127.0.0.1:$PORT" --yes --overwrite --out odbior > odbiorca.log 2>&1 < /dev/null; then
  if [ "$(sha256sum < "$plik")" = "$(sha256sum < "odbior/$(basename "$plik")")" ]; then echo "odebrano, sha256 zgodne"; else echo "sumy różne"; fi
else
  echo "odbiór nieudany: $(tail -1 odbiorca.log)"
fi
wait "$nadawca" 2>/dev/null
mkdir -p zle
CROC_PASS="zle-haslo" CROC_SECRET="inny-kod-123" timeout 30 croc --relay "127.0.0.1:$PORT" --yes --out zle > zle.log 2>&1 < /dev/null || echo "złe hasło przekaźnika: kod=$?"
grep -o 'bad password' zle.log | head -1
kill "$(cat relay.pid)"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `croc` · danaco-id-0260 · plik `scripts/proba-przekazania.sh`
