#!/usr/bin/env bash
# skill: flutter-rust-bridge-codegen
# danaco-id: danaco-id-0941
# program: flutter_rust_bridge_codegen
# plik: scripts/nowy-most.sh
# Tworzy szkielet mostu Dart-Rust: crate z modułem api, pakiet Dart i pierwsze generate.
# Użycie: nowy-most.sh NAZWA_CRATE
# Wynik: katalog NAZWA_CRATE z src/api.rs, dart/lib/src/rust i src/frb_generated.rs; kod 0 gdy generate się powiodło.
set -euo pipefail

if [ "$#" -ne 1 ] || [ -e "$1" ]; then
  echo "BŁĄD: podaj nazwę nieistniejącego jeszcze katalogu crate" >&2
  exit 2
fi

nazwa=$1
cargo new --vcs none -q --lib "$nazwa"
cd "$nazwa"

printf '[package]\nname = "%s"\nversion = "0.1.0"\nedition = "2024"\n\n[lib]\ncrate-type = ["cdylib", "staticlib", "rlib"]\n\n[dependencies]\n' "$nazwa" > Cargo.toml
cargo add -q flutter_rust_bridge@=2.13.0

printf 'mod frb_generated;\npub mod api;\n' > src/lib.rs
cat > src/api.rs <<'RUST'
pub fn powitaj(imie: String) -> String {
    format!("Witaj, {imie}")
}

#[flutter_rust_bridge::frb(sync)]
pub fn dodaj(a: i32, b: i32) -> i32 {
    a + b
}
RUST

mkdir -p dart/lib/src
printf 'name: %s_dart\nenvironment:\n  sdk: ">=3.0.0 <4.0.0"\n' "$nazwa" > dart/pubspec.yaml

nice -n 10 timeout 600 flutter_rust_bridge_codegen generate --rust-input crate::api --rust-root . \
  --dart-output dart/lib/src/rust --no-build-runner --no-dart-format
echo "most gotowy: $nazwa"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `flutter-rust-bridge-codegen` · danaco-id-0941 · plik `scripts/nowy-most.sh`
