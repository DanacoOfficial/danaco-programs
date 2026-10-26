#!/usr/bin/env bash
# skill: knip
# danaco-id: danaco-id-0765
# program: knip
# plik: scripts/projekt-probny.sh
# Użycie: projekt-probny.sh KATALOG [sklep|monorepo]   (domyślnie sklep)
# Zakłada projekt próbny do nauki i testów knip; katalog nie może istnieć.
set -euo pipefail
cel="${1:?podaj katalog docelowy}"
rodzaj="${2:-sklep}"
if [ -e "$cel" ]; then
  echo "projekt-probny.sh: $cel już istnieje" >&2
  exit 2
fi

sklep() {
  mkdir -p "$cel/src/lib"
  cat > "$cel/package.json" <<'JSON'
{
  "name": "sklep-demo",
  "version": "1.0.0",
  "private": true,
  "type": "module",
  "main": "src/index.js",
  "scripts": { "start": "node src/index.js", "cli": "node src/cli.js" },
  "dependencies": { "is-odd": "3.0.1", "zod": "3.23.8" },
  "devDependencies": { "left-pad": "1.3.0" }
}
JSON
  printf '%s\n' 'import { z } from "zod";' 'import dayjs from "dayjs";' \
    'import { brutto } from "./lib/cena.js";' 'import { a } from "./lib/a.js";' \
    'import "./brak.js";' '' 'console.log(z, dayjs, brutto(100), a);' > "$cel/src/index.js"
  printf '%s\n' 'import isOdd from "is-odd";' '' 'console.log(isOdd(3));' > "$cel/src/cli.js"
  printf '%s\n' 'export const STAWKA = 23;' 'export function netto(x) { return x / 1.23; }' \
    'export function brutto(x) { return x * 1.23; }' 'export { brutto as cenaBrutto };' '' \
    '/** @public */' 'export const API_CEN = 1;' > "$cel/src/lib/cena.js"
  printf '%s\n' 'import { b } from "./b.js";' '' 'export const a = () => b;' > "$cel/src/lib/a.js"
  printf '%s\n' 'import { a } from "./a.js";' '' 'export const b = () => a;' > "$cel/src/lib/b.js"
  printf '%s\n' 'export const nic = 1;' > "$cel/src/martwy.js"
}

monorepo() {
  mkdir -p "$cel/pakiety/a/src" "$cel/pakiety/b/src"
  printf '%s\n' '{"name":"mono","private":true,"workspaces":["pakiety/*"]}' > "$cel/package.json"
  printf '%s\n' '{"name":"@demo/a","main":"src/index.js","type":"module","dependencies":{"@demo/b":"*"}}' \
    > "$cel/pakiety/a/package.json"
  printf '%s\n' 'import { suma } from "@demo/b";' 'import chunk from "lodash/chunk.js";' \
    'console.log(suma(1, 2), chunk);' > "$cel/pakiety/a/src/index.js"
  printf '%s\n' '{"name":"@demo/b","main":"src/index.js","type":"module","dependencies":{"chalk":"5.0.0"}}' \
    > "$cel/pakiety/b/package.json"
  printf '%s\n' 'export const suma = (a, b) => a + b;' 'export const roznica = (a, b) => a - b;' \
    > "$cel/pakiety/b/src/index.js"
}

case "$rodzaj" in
  sklep) sklep ;;
  monorepo) monorepo ;;
  *) echo "projekt-probny.sh: nieznany rodzaj $rodzaj (sklep albo monorepo)" >&2; exit 2 ;;
esac
echo "projekt $rodzaj w $cel"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `knip` · danaco-id-0765 · plik `scripts/projekt-probny.sh`
