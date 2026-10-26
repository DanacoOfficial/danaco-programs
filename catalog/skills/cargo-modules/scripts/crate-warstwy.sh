#!/bin/bash
# skill: cargo-modules · danaco-id: danaco-id-0657 · program: cargo-modules · plik: scripts/crate-warstwy.sh
# Tworzy w bieżącym katalogu crate mo: domena i infra zależne od siebie, moduł prywatny, plik osierocony.
set -euo pipefail
cargo new --vcs none -q --lib mo
cd mo
mkdir -p src/domena src/infra
printf 'pub mod domena;\npub mod infra;\nmod pomoce;\n' > src/lib.rs
printf 'pub mod zamowienie;\n' > src/domena/mod.rs
cat > src/domena/zamowienie.rs <<'RS'
use crate::infra::baza::Baza;

pub struct Zamowienie {
    pub id: u32,
}

pub fn zapisz(z: &Zamowienie, _b: &Baza) -> bool {
    Baza::zapisz(z.id)
}
RS
printf 'pub mod baza;\n' > src/infra/mod.rs
cat > src/infra/baza.rs <<'RS'
use crate::domena::zamowienie::Zamowienie;

pub struct Baza;

impl Baza {
    pub fn zapisz(id: u32) -> bool {
        id > 0
    }
}

pub fn wczytaj() -> Zamowienie {
    Zamowienie { id: 1 }
}
RS
printf 'pub(crate) fn log() {}\n' > src/pomoce.rs
printf 'pub fn zapomniana() {}\n' > src/stary.rs
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
