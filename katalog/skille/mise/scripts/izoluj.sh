# skill: mise
# danaco-id: danaco-id-0785
# program: mise
# plik: scripts/izoluj.sh
# Wczytuj przez „. izoluj.sh [KATALOG]”: kieruje dane, pamięć, stan i konfigurację mise do jednego
# katalogu (domyślnie ./.mise-izolacja), żeby próba nie mieszała się z pamięcią konta.
baza=$(realpath -m "${1:-$PWD/.mise-izolacja}")
mkdir -p "$baza"
export MISE_DATA_DIR="$baza/dane" MISE_CACHE_DIR="$baza/cache" MISE_STATE_DIR="$baza/stan" MISE_CONFIG_DIR="$baza/config"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mise` · danaco-id-0785 · plik `scripts/izoluj.sh`
