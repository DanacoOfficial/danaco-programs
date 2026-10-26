# skill: carla
# danaco-id: danaco-id-0489
# program: carla
# plik: scripts/jack-dummy.sh
# Nazwany serwer JACK bez karty dźwiękowej (sterownik dummy) na czas zadania. Wczytaj w bieżącej powłoce:
#   . jack-dummy.sh [CZĘSTOTLIWOŚĆ]   ustawia JACK_DEFAULT_SERVER, JACK_PID; czeka do 10 s na gotowość
#   jack_stop                          zatrzymuje serwer po PID
# Nazwa z PID powłoki, żeby nie zderzyć się z serwerami innych agentów; komunikaty o real-time są oczekiwane.
export JACK_NO_AUDIO_RESERVATION=1
export JACK_DEFAULT_SERVER="danaco-carla-$$"
JACK_LOG="${TMPDIR:-/tmp}/jackd-$JACK_DEFAULT_SERVER.log"
jackd -n "$JACK_DEFAULT_SERVER" -d dummy -r "${1:-48000}" -p 1024 > "$JACK_LOG" 2>&1 &
JACK_PID=$!
for _ in $(seq 50); do
  grep -q -E 'dummy|Using|period' "$JACK_LOG" 2> /dev/null && break
  sleep 0.2
done
sleep 1
jack_stop() {
  kill "$JACK_PID" 2> /dev/null
  wait "$JACK_PID" 2> /dev/null
  rm -f "$JACK_LOG"
}
echo "JACK $JACK_DEFAULT_SERVER gotowy"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `carla` · danaco-id-0489 · plik `scripts/jack-dummy.sh`
