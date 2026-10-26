#!/usr/bin/env bash
# skill: cargo-fuzz
# danaco-id: danaco-id-1006
# program: cargo-fuzz
# plik: scripts/zaloz-cel.sh
# Zakłada w KATALOG crate "ramka" z parserem ramki DNC1 i cel fuzzingu fuzz_target_1.
# Wersja domyślna ma błąd (brak kontroli długości), --naprawiony używa b.get(), więc nie panikuje.
# Użycie: zaloz-cel.sh KATALOG [--naprawiony]
set -euo pipefail
katalog=${1:?Użycie: zaloz-cel.sh KATALOG [--naprawiony]}
mkdir -p "$katalog/src"
cd "$katalog"
printf '[package]\nname = "ramka"\nversion = "0.1.0"\nedition = "2021"\n\n[dependencies]\n' > Cargo.toml
if [ "${2:-}" = "--naprawiony" ]; then
  wycinek='b.get(5..5 + n)'
else
  wycinek='Some(&b[5..5 + n])'
fi
cat > src/lib.rs <<RS
/// Ramka: 4 bajty "DNC1", 1 bajt długości, potem dane.
pub fn parsuj(b: &[u8]) -> Option<&[u8]> {
    if b.len() < 5 || &b[0..4] != b"DNC1" {
        return None;
    }
    let n = b[4] as usize;
    $wycinek
}
RS
cargo fuzz init > /dev/null
cat > fuzz/fuzz_targets/fuzz_target_1.rs <<'RS'
#![no_main]
use libfuzzer_sys::fuzz_target;

fuzz_target!(|data: &[u8]| {
    let _ = ramka::parsuj(data);
});
RS
echo "$katalog"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `cargo-fuzz` · danaco-id-1006 · plik `scripts/zaloz-cel.sh`
