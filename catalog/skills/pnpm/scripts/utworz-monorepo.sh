#!/bin/sh
# skill: pnpm
# danaco-id: danaco-id-0818
# program: pnpm
# plik: scripts/utworz-monorepo.sh
# Tworzy monorepo próbne w katalogu z argumentu: @d/ui (is-number z katalogu wersji) i @d/strona (zależna od @d/ui).
set -eu
cel=${1:?podaj katalog docelowy}
mkdir -p "$cel/packages/ui" "$cel/packages/strona"
printf '{"name":"mono","private":true}\n' > "$cel/package.json"
printf 'packages:\n  - packages/*\ncatalog:\n  is-number: 7.0.0\n' > "$cel/pnpm-workspace.yaml"
printf '{"name":"@d/ui","version":"1.0.0","dependencies":{"is-number":"catalog:"},"scripts":{"build":"echo build-ui"}}\n' \
  > "$cel/packages/ui/package.json"
printf '{"name":"@d/strona","version":"1.0.0","dependencies":{"@d/ui":"workspace:*"},"scripts":{"build":"echo build-strona"}}\n' \
  > "$cel/packages/strona/package.json"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pnpm` · danaco-id-0818 · plik `scripts/utworz-monorepo.sh`
