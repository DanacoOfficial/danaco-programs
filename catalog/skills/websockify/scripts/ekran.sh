# skill: websockify
# danaco-id: danaco-id-0363
# program: websockify
# plik: scripts/ekran.sh
# Własny ekran Xvfb z ciasteczkiem MIT-MAGIC-COOKIE. Wczytaj w bieżącej powłoce:
#   . ekran.sh [SZERxWYSxGLEBIA]      ustawia DISPLAY, XAUTHORITY, EKRAN_PID, EKRAN_KATALOG
#   ekran_stop                         zatrzymuje Xvfb i usuwa katalog ekranu
# Numer ekranu wybierany od :140 z pominięciem zajętych gniazd i blokad (pracuje tu wielu agentów);
# -noreset zachowuje stan (kursor, układ klawiatury) między osobnymi wywołaniami programów.
: "${TMPDIR:=/danaco-nexus/danaco-cache/accounts/$(id -un)/tmp}"
for n in $(seq 140 239); do
  [ -e "/tmp/.X11-unix/X$n" ] || [ -e "/tmp/.X$n-lock" ] || break
done
EKRAN_KATALOG="$TMPDIR/ekran-$n"
export DISPLAY=":$n" XAUTHORITY="$EKRAN_KATALOG/Xauthority"
mkdir -p "$EKRAN_KATALOG" && chmod 700 "$EKRAN_KATALOG"
touch "$XAUTHORITY"
xauth -q -f "$XAUTHORITY" add "$DISPLAY" . "$(mcookie)"
Xvfb "$DISPLAY" -screen 0 "${1:-1280x800x24}" -nolisten tcp -noreset -auth "$XAUTHORITY" 2> "$EKRAN_KATALOG/xvfb.log" &
EKRAN_PID=$!
for _ in $(seq 50); do
  xdpyinfo > /dev/null 2>&1 && break
  sleep 0.1
done
ekran_stop() {
  kill "$EKRAN_PID" 2> /dev/null
  wait "$EKRAN_PID" 2> /dev/null
  rm -r "$EKRAN_KATALOG" 2> /dev/null || true
}
echo "ekran $DISPLAY gotowy"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `websockify` · danaco-id-0363 · plik `scripts/ekran.sh`
