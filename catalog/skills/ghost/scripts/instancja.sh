#!/usr/bin/env bash
# skill: ghost
# danaco-id: danaco-id-1081
# program: ghost
# plik: scripts/instancja.sh
# Zakłada, uruchamia i zatrzymuje lokalną instancję Ghost 6 (SQLite) z archiwum wzorcowego w podanym katalogu.
# Użycie: instancja.sh start KATALOG PORT [URL_PUBLICZNY]   zakłada instancję (jeśli nie istnieje), ustawia adres publiczny i uruchamia
#         instancja.sh stop KATALOG                          zatrzymuje instancję
#         instancja.sh usun KATALOG                          zatrzymuje i usuwa instancję wraz z wpisem w rejestrze Ghost-CLI
# Przy adresie https Ghost przekierowuje zwykłe żądania http na https (301), więc żądania do portu lokalnego wymagają nagłówka X-Forwarded-Proto: https.
# Instalacja z archiwum trwa ok. 30 s i zajmuje 1,2 GB, więc KATALOG ma leżeć w katalogu projektu lub w $TMPDIR, nie w ~.
set -euo pipefail
archiwum=/danaco-nexus/danaco-programs/applications/ghost/program/ghost-6.65.0.tgz
polecenie=${1:?użycie: instancja.sh start|stop|usun KATALOG [PORT] [URL]}
katalog=$(realpath -m "${2:?podaj katalog instancji}")
case "$polecenie" in
start)
  port=${3:?podaj port powyżej 20000}
  url=${4:-http://127.0.0.1:$port}
  if [ ! -f "$katalog/config.development.json" ]; then
    mkdir -p "$katalog"
    nice -n 19 ionice -c3 timeout -k 10 600 ghost install local --archive "$archiwum" --no-start --no-prompt --port "$port" --dir "$katalog" > "$katalog.install.log" 2>&1 \
      || { echo "instalacja nie powiodła się, dziennik: $katalog.install.log" >&2; exit 1; }
    rm -f "$katalog.install.log"
  fi
  (cd "$katalog" && ghost config url "$url" --no-prompt > /dev/null && ghost config server.port "$port" --no-prompt > /dev/null)
  (cd "$katalog" && ghost start --no-prompt > /dev/null)
  schemat=${url%%:*}
  kod=000
  for _ in $(seq 1 40); do
    kod=$(curl -s -o /dev/null -w '%{http_code}' -H "X-Forwarded-Proto: $schemat" "http://127.0.0.1:$port/" || true)
    [ "$kod" = 200 ] && break
    sleep 1
  done
  [ "$kod" = 200 ] || { echo "Ghost nie odpowiada na porcie $port (ostatni kod $kod)" >&2; exit 1; }
  echo "instancja działa: http://127.0.0.1:$port (adres publiczny $url, katalog $katalog)"
  ;;
stop)
  (cd "$katalog" && ghost stop --no-prompt > /dev/null 2>&1) || true
  echo "zatrzymano $katalog"
  ;;
usun)
  (cd "$katalog" && ghost stop --no-prompt > /dev/null 2>&1) || true
  (cd "$katalog" && ghost uninstall --no-prompt --force > /dev/null 2>&1) || true
  echo "usunięto instancję $katalog"
  ;;
*)
  echo "użycie: instancja.sh start|stop|usun KATALOG [PORT] [URL]" >&2
  exit 2
  ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ghost` · danaco-id-1081 · plik `scripts/instancja.sh`
