#!/usr/bin/env bash
# skill: vitest
# danaco-id: danaco-id-1059
# program: vitest
# plik: scripts/wlasciwosci-probne.sh
# Zakłada w bieżącym katalogu projekt próbny: funkcja rabat z progiem 1000 zł i testy właściwościowe fast-check.
# Użycie: wlasciwosci-probne.sh   (potem: vitest run)
set -euo pipefail

mkdir -p test
ln -sfn /danaco-nexus/danaco-programs/code/node/lib/node_modules node_modules
echo '{"type":"module"}' > package.json
cat > rabat.js <<'EOF2'
export function rabat(k, staly) {
  const proc = (k >= 100000 ? 5 : 0) + (staly ? 2 : 0);
  return Math.floor((k * proc) / 100);
}
export const doZaplaty = (k) => k - rabat(k, false);
EOF2
cat > test/rabat.test.js <<'EOF2'
import { test, expect } from 'vitest';
import fc from 'fast-check';
import { rabat, doZaplaty } from '../rabat.js';
test('rabat mieści się w granicach', () => fc.assert(fc.property(fc.nat(1e10), fc.boolean(),
  (k, s) => { const r = rabat(k, s); return r >= 0 && r <= k * 0.07; })));
test('wąski generator przy progu znajduje błąd', () => {
  expect(() => fc.assert(fc.property(fc.integer({ min: 90000, max: 110000 }), fc.nat(10000),
    (k, d) => doZaplaty(k + d) >= doZaplaty(k)), { seed: 7 })).toThrow(/Counterexample/);
});
EOF2
echo "projekt próbny gotowy: uruchom vitest run"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `vitest` · danaco-id-1059 · plik `scripts/wlasciwosci-probne.sh`
