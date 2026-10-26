#!/usr/bin/env bash
# skill: stryker
# danaco-id: danaco-id-1055
# program: stryker
# plik: scripts/projekt-probny.sh
# Zakłada w KATALOG projekt JS z funkcją rabat(), testami vitest i stryker.config.json,
# instaluje lokalnie vitest 4.1.10 (jedyna wersja zgodna z vitest-runner 10).
# Domyślnie testy są słabe; --mocne-testy dodaje dokładne wartości, granicę progu i stałego klienta.
# Użycie: projekt-probny.sh KATALOG [--mocne-testy] [--prog N]
set -euo pipefail
katalog=${1:?Użycie: projekt-probny.sh KATALOG [--mocne-testy] [--prog N]}
shift
mocne=0; prog=60
while [ $# -gt 0 ]; do
  case "$1" in
    --mocne-testy) mocne=1; shift ;;
    --prog) prog=$2; shift 2 ;;
    *) echo "nieznana opcja: $1" >&2; exit 2 ;;
  esac
done
mkdir -p "$katalog/src" "$katalog/test"
cd "$katalog"
printf '{"name":"rabaty","private":true,"type":"module","scripts":{"test":"vitest run"}}\n' > package.json
cat > src/rabat.js <<'JS'
export function rabat(kwotaGr, staly = false) {
  let proc = kwotaGr >= 100000 ? 5 : 0;
  if (staly) proc += 2;
  return Math.floor((kwotaGr * proc) / 100);
}
JS
cat > test/rabat.test.js <<'JS'
import { expect, test } from 'vitest';
import { rabat } from '../src/rabat.js';
test('duza kwota ma rabat', () => { expect(rabat(200000)).toBeGreaterThan(0); });
test('mala kwota bez rabatu', () => { expect(rabat(1000)).toBe(0); });
JS
if [ "$mocne" = 1 ]; then
  cat >> test/rabat.test.js <<'JS'
test('dokladna wartosc', () => { expect(rabat(200000)).toBe(10000); });
test('granica progu', () => { expect(rabat(100000)).toBe(5000); expect(rabat(99999)).toBe(0); });
test('staly klient', () => { expect(rabat(1000, true)).toBe(20); expect(rabat(200000, true)).toBe(14000); });
JS
fi
cat > stryker.config.json <<JSON
{
  "testRunner": "vitest",
  "mutate": ["src/**/*.js"],
  "reporters": ["clear-text", "json", "html"],
  "concurrency": 4,
  "thresholds": { "high": 90, "low": 70, "break": $prog },
  "tempDirName": ".stryker-tmp"
}
JSON
npm install -D --no-audit --no-fund --loglevel=error vitest@4.1.10 > /dev/null
echo "$katalog"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `stryker` · danaco-id-1055 · plik `scripts/projekt-probny.sh`
