#!/usr/bin/env bash
# skill: journalctl
# danaco-id: danaco-id-1201
# program: journalctl
# plik: scripts/maskuj-sekrety.sh
# Zamazuje sekrety w tekście z dziennika, zanim trafi na ekran, do raportu lub pliku.
# Użycie: journalctl ... | maskuj-sekrety.sh
# Maskuje pary klucz=wartość i klucz: wartość dla nazw typu hasło, token, sekret, klucz API,
# nagłówek Authorization, dane w adresie URL, tokeny GitHub, Slack, OpenAI i Anthropic oraz długie ciągi
# szesnastkowe lub base64 (od 32 znaków). Lista nie jest kompletna: po masce przejrzyj wynik.
set -euo pipefail
sed -E \
  -e 's#(://[^/:@[:space:]]+):[^@/[:space:]]+@#\1:***@#g' \
  -e 's#(([Aa]uthorization|[Pp]roxy-[Aa]uthorization)[=:] *([Bb]earer|[Bb]asic|[Tt]oken)? *)[^[:space:]"]+#\1***#g' \
  -e 's#(([Bb]earer|[Bb]asic) +)[A-Za-z0-9._~+/=-]{8,}#\1***#g' \
  -e 's#((^|[^A-Za-z0-9_])[A-Za-z0-9_.-]*(pass(word|wd)?|has[łl]o|secret|sekret|token|api[_-]?key|klucz|credential|private[_-]?key)[A-Za-z0-9_.-]*) *([=:]|--)? *("[^"]*"|'"'"'[^'"'"']*'"'"'|[^[:space:],;&"'"'"']+)#\1=***#gI' \
  -e 's#(--?[A-Za-z-]*(pass(word)?|token|secret|key)[A-Za-z-]*[ =])[^[:space:]-][^[:space:]]*#\1***#gI' \
  -e 's#\b(gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|xox[baprs]-[A-Za-z0-9-]{10,}|sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16})\b#***#g' \
  -e 's#\b[A-Fa-f0-9]{32,}\b#***#g' \
  -e 's#\b[A-Za-z0-9+/_-]{40,}={0,2}#***#g'

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `journalctl` · danaco-id-1201 · plik `scripts/maskuj-sekrety.sh`
