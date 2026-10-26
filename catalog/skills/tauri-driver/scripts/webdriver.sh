# skill: tauri-driver
# danaco-id: danaco-id-1056
# program: tauri-driver
# plik: scripts/webdriver.sh
# Funkcje powłoki do sterowania mostem tauri-driver surowym protokołem WebDriver (curl i jq).
# Użycie: . webdriver.sh; wd_start KATALOG; wd_sesja /ścieżka/binarki; wd_el '#id'; …; wd_stop
# wd_start ustawia WD (adres mostu) i izoluje dane aplikacji w KATALOG/dane (XDG_DATA_HOME).

wd_start() {
  local kat=${1:?katalog przebiegu}
  mkdir -p "$kat/dane"
  WD_PORT=$(( 20000 + RANDOM % 20000 ))
  XDG_DATA_HOME="$kat/dane" XDG_CACHE_HOME="$kat/dane/cache" \
    setsid nohup xvfb-run -a tauri-driver --port "$WD_PORT" --native-port "$((WD_PORT + 1))" \
    >"$kat/driver.log" 2>&1 &
  WD="http://127.0.0.1:$WD_PORT"
  for _ in $(seq 60); do
    if curl -sf "$WD/status" >/dev/null; then
      WD_PGID=$(ps -o pgid= -p "$(pgrep -f -n "tauri-driver --port $WD_PORT ")" | tr -d ' ')
      return 0
    fi
    sleep 0.3
  done
  echo "most tauri-driver nie wstał, log: $kat/driver.log" >&2
  return 1
}

wd_sesja() {
  local odp
  odp=$(curl -s -X POST "$WD/session" -H 'Content-Type: application/json' \
    -d "{\"capabilities\":{\"alwaysMatch\":{\"tauri:options\":{\"application\":\"${1:?ścieżka binarki}\"}}}}")
  SID=$(jq -r '.value.sessionId // empty' <<<"$odp")
  [ -n "$SID" ] || { jq -r '.value.message' <<<"$odp" >&2; return 1; }
}

wd_post() { curl -s -X POST "$WD/session/$SID/$1" -H 'Content-Type: application/json' -d "${2:-{\}}"; }
wd_el() { wd_post element "{\"using\":\"css selector\",\"value\":\"$1\"}" | jq -r '.value | to_entries[0].value'; }
wd_klik() { wd_post "element/$1/click" >/dev/null; }
wd_wpisz() { wd_post "element/$1/value" "{\"text\":\"$2\"}" >/dev/null; }
wd_tekst() { curl -s "$WD/session/$SID/element/$1/text" | jq -r .value; }
wd_js() { wd_post execute/sync "{\"script\":\"$1\",\"args\":[]}" | jq -c .value; }
wd_zrzut() { curl -s "$WD/session/$SID/screenshot" | jq -r .value | base64 -d >"${1:?plik.png}"; }

# Czeka (do 10 s), aż tekst elementu będzie równy oczekiwanemu; wynik invoke przychodzi asynchronicznie.
wd_czekaj_tekst() {
  local t
  for _ in $(seq 50); do
    t=$(wd_tekst "$1"); [ "$t" = "$2" ] && { echo "$t"; return 0; }
    sleep 0.2
  done
  echo "$t"; return 1
}

wd_stop() {
  [ -n "${SID:-}" ] && curl -s -X DELETE "$WD/session/$SID" >/dev/null
  SID=
  # setsid w wd_start daje mostowi własną grupę procesów: Xvfb, WebKitWebDriver i aplikacja kończą się razem.
  [ -n "${WD_PGID:-}" ] && kill -- "-$WD_PGID" 2>/dev/null
  return 0
}

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tauri-driver` · danaco-id-1056 · plik `scripts/webdriver.sh`
