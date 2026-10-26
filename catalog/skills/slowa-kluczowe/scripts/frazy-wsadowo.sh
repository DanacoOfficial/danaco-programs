#!/usr/bin/env bash
# skill: slowa-kluczowe · danaco-id: danaco-id-1105 · program: slowa-kluczowe · plik: scripts/frazy-wsadowo.sh
# Uruchamia frazy_wsadowo.py Pythonem i modelem z nakładki slowa-kluczowe, z niskim priorytetem.
set -euo pipefail
NAKLADKA="$(command -v slowa-kluczowe)"
PY="$(sed -n 's|^exec \([^ ]*\) .*|\1|p' "$NAKLADKA")"
MODEL="$(sed -n 's|^export MMLW_MODEL="\${MMLW_MODEL:-\(.*\)}"$|\1|p' "$NAKLADKA")"
[ -x "$PY" ] || { echo "nie znaleziono Pythona środowiska slowa-kluczowe" >&2; exit 1; }
export MMLW_MODEL="${MMLW_MODEL:-$MODEL}"
exec nice -n 10 "$PY" "$(dirname "$0")/frazy_wsadowo.py" "$@"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `slowa-kluczowe` · danaco-id-1105 · plik `scripts/frazy-wsadowo.sh`
