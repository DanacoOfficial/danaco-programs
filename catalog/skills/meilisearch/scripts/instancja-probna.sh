#!/bin/sh
# skill: meilisearch
# danaco-id: danaco-id-0150
# program: meilisearch
# plik: scripts/instancja-probna.sh
# Instancja próbna: dane w KATALOG/dane, klucz główny losowy w KATALOG/klucz (0600, przekazywany zmienną,
# nie argumentem), nasłuch 127.0.0.1:PORT, 2 wątki indeksowania. Użycie: start KATALOG PORT | stop KATALOG
set -e
akcja="$1"
k="$2"
case "$akcja" in
  start)
    port="$3"
    umask 077
    head -c 24 /dev/urandom | base64 | tr -d '/+=\n' > "$k/klucz"
    MEILI_MASTER_KEY="$(cat "$k/klucz")" meilisearch --db-path "$k/dane" --http-addr "127.0.0.1:$port" \
      --no-analytics --env production --max-indexing-threads 2 > "$k/meilisearch.log" 2>&1 &
    echo $! > "$k/meilisearch.pid"
    proba=0
    until curl -fs --noproxy '*' -o /dev/null "http://127.0.0.1:$port/health"; do
      proba=$((proba + 1))
      if [ "$proba" -gt 100 ]; then
        echo "instancja-probna.sh: Meilisearch nie wstał, dziennik: $k/meilisearch.log" >&2
        exit 1
      fi
      sleep 0.2
    done
    ;;
  stop)
    if [ -f "$k/meilisearch.pid" ]; then
      kill "$(cat "$k/meilisearch.pid")" 2> /dev/null || true
    fi
    ;;
  *)
    echo "użycie: instancja-probna.sh start KATALOG PORT | stop KATALOG" >&2
    exit 64
    ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `meilisearch` · danaco-id-0150 · plik `scripts/instancja-probna.sh`
