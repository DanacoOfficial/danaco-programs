#!/bin/sh
# skill: bench · danaco-id: danaco-id-1062 · program: bench · plik: scripts/ustaw-porty.sh
# Porty i liczba procesów bencha dla serwera współdzielonego: domyślne 8000, 9000, 11000, 13000
# i 65 procesów gunicorn kolidują z innymi zadaniami. Uruchamiaj w katalogu frappe-bench.
set -eu
baza="${1:?użycie: ustaw-porty.sh <pierwszy port z przydzielonego zakresu (zajmie 7 kolejnych)>}"
[ -f sites/common_site_config.json ] || { echo "to nie jest katalog frappe-bench" >&2; exit 1; }
bench set-config -g redis_cache "redis://127.0.0.1:$baza"
bench set-config -g redis_queue "redis://127.0.0.1:$((baza + 1))"
bench set-config -g redis_socketio "redis://127.0.0.1:$baza"
bench set-config -g -p webserver_port "$((baza + 4))"
bench set-config -g -p socketio_port "$((baza + 5))"
bench set-config -g -p file_watcher_port "$((baza + 6))"
bench set-config -g -p gunicorn_workers 2
echo "redis $baza i $((baza + 1)), web $((baza + 4)), socketio $((baza + 5)), gunicorn 2"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
