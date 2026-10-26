#!/bin/sh
# skill: bench · danaco-id: danaco-id-1062 · program: bench · plik: scripts/przygotuj-bin.sh
# Katalog bin projektu z poleceniami, których bench szuka pod innymi nazwami niż na serwerze:
# redis-server (valkey-server) i yarn (corepack z Node 24). Wypisuje wiersz export PATH do eval.
set -eu
projekt="$(realpath "${1:?użycie: przygotuj-bin.sh <katalog projektu>}")"
mkdir -p "$projekt/bin" "$projekt/.cache/npm"
python3 -c 'import os,sys; c=sys.argv[2]; os.path.lexists(c) and os.remove(c); os.symlink(os.path.realpath(sys.argv[1]), c)' \
  /danaco-nexus/danaco-programs/bin/valkey-server "$projekt/bin/redis-server"
NODE24=/danaco-nexus/danaco-programs/code/node24/program/bin
COREPACK_ENABLE_DOWNLOAD_PROMPT=0 PATH="$NODE24:$PATH" "$NODE24/corepack" enable --install-directory "$projekt/bin"
echo "export COREPACK_ENABLE_DOWNLOAD_PROMPT=0 NPM_CONFIG_CACHE=$projekt/.cache/npm PATH=$projekt/bin:$NODE24:\$PATH"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
