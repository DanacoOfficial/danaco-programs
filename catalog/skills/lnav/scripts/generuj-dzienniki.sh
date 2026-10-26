#!/bin/bash
# skill: lnav
# danaco-id: danaco-id-0296
# program: lnav
# plik: scripts/generuj-dzienniki.sh
# Tworzy w bieżącym katalogu powtarzalne dzienniki próbne: syslog.log (60 wierszy), caddy-access.log (40 wierszy JSON
# jak z Caddy), access.log (30 wierszy combined), app.jsonl (20 wierszy JSON aplikacji z polami czas, poziom, tresc)
# oraz wzorcowy własny format lnav cfg/formats/installed/format-danaco-app.json (do użycia z lnav -I "$PWD/cfg").
set -euo pipefail
: > syslog.log; : > caddy-access.log; : > access.log; : > app.jsonl
for i in $(seq 0 59); do
  t=$(printf '10:%02d:%02d' $((i / 2)) $(( (i % 2) * 30 + 5 )))
  case $((i % 5)) in
    0) echo "Sep 29 $t serwer kernel: ERROR błąd dysku sda: I/O error" ;;
    1) echo "Sep 29 $t serwer sshd[$((1000 + i))]: Accepted publickey for admin" ;;
    2) echo "Sep 29 $t serwer cron[$((2000 + i))]: WARNING dysk zapełniony w 91%" ;;
    *) echo "Sep 29 $t serwer danaco-api[42]: INFO żądanie obsłużone" ;;
  esac >> syslog.log
done
statusy=(200 200 200 304 404 500 200 200)
uri=(/ /cennik /kontakt /wp-login.php /cennik /api/faktury /blog /)
for i in $(seq 0 39); do
  s=${statusy[$((i % 8))]}; u=${uri[$((i % 8))]}
  ts=$((1790676000 + i * 45))
  printf '{"level":"info","ts":%d.5,"logger":"http.log.access","msg":"handled request","request":{"remote_ip":"10.0.0.%d","client_ip":"10.0.0.%d","proto":"HTTP/2.0","method":"GET","host":"przyklad.pl","uri":"%s","headers":{"User-Agent":["curl/8"]}},"bytes_read":0,"user_id":"","duration":0.%03d,"size":%d,"status":%d,"resp_headers":{}}\n' \
    "$ts" $((i % 7)) $((i % 7)) "$u" $(( (i * 37) % 900 + 10 )) $((i * 100 + 512)) "$s" >> caddy-access.log
done
for i in $(seq 0 29); do
  s=$([ $((i % 3)) -eq 0 ] && echo 404 || echo 200)
  printf '10.1.1.%d - - [29/Sep/2026:10:%02d:00 +0000] "GET /strona-%d HTTP/1.1" %d 1024 "-" "Mozilla/5.0"\n' $((i % 4)) "$i" $((i % 5)) "$s" >> access.log
done
for i in $(seq 0 19); do
  p=$([ $((i % 4)) -eq 0 ] && echo error || echo info)
  m=$([ $((i % 2)) -eq 0 ] && echo faktury || echo platnosci)
  printf '{"czas":"2026-09-29T10:%02d:00Z","poziom":"%s","tresc":"operacja %d","modul":"%s","czas_ms":%d}\n' "$i" "$p" "$i" "$m" $((100 + i)) >> app.jsonl
done
mkdir -p cfg/formats/installed
cat > cfg/formats/installed/format-danaco-app.json <<'FORMAT'
{
  "$schema": "https://lnav.org/schemas/format-v1.schema.json",
  "danaco_app_log": {
    "title": "Dziennik aplikacji Danaco (JSON)",
    "description": "Wiersze JSON: czas, poziom, tresc, modul, czas_ms",
    "json": true,
    "timestamp-field": "czas",
    "level-field": "poziom",
    "body-field": "tresc",
    "value": {
      "modul": { "kind": "string", "identifier": true },
      "czas_ms": { "kind": "integer" },
      "poziom": { "kind": "string" },
      "tresc": { "kind": "string" }
    }
  }
}
FORMAT
wc -l syslog.log caddy-access.log access.log app.jsonl | tail -n 1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `lnav` · danaco-id-0296 · plik `scripts/generuj-dzienniki.sh`
