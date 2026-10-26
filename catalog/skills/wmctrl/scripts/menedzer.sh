# skill: wmctrl
# danaco-id: danaco-id-0366
# program: wmctrl
# plik: scripts/menedzer.sh
# Menedżer okien openbox na bieżącym ekranie (DISPLAY, XAUTHORITY). Wczytaj w bieżącej powłoce:
#   . menedzer.sh        ustawia MENEDZER_PID i czeka, aż wmctrl -m zobaczy menedżera (do 10 s)
#   menedzer_stop        zatrzymuje openbox po PID
# wmctrl działa tylko przez menedżera zgodnego z EWMH; na gołym Xvfb kończy się kodem 1.
: "${DISPLAY:?brak DISPLAY - najpierw wczytaj ekran.sh}"
openbox > /dev/null 2>&1 &
MENEDZER_PID=$!
for _ in $(seq 50); do
  wmctrl -m > /dev/null 2>&1 && break
  sleep 0.2
done
menedzer_stop() {
  kill "$MENEDZER_PID" 2> /dev/null
  wait "$MENEDZER_PID" 2> /dev/null
}
echo "menedżer okien: $(wmctrl -m 2> /dev/null | sed -n 's/^Name: //p')"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `wmctrl` · danaco-id-0366 · plik `scripts/menedzer.sh`
