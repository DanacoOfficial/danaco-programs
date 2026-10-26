// skill: cargo-expand · danaco-id: danaco-id-0653 · program: cargo-expand · plik: assets/faktura-lib.rs
// Biblioteka próbna: derive, macro_rules! i test do rozwijania przez cargo expand.
#[derive(Debug, Clone, PartialEq)]
pub struct Faktura {
    pub numer: String,
    pub kwota: u64,
}

macro_rules! podwoj {
    ($x:expr) => {
        $x * 2
    };
}

pub fn podwojona_kwota() -> u64 {
    podwoj!(21)
}

#[cfg(test)]
mod tests {
    #[test]
    fn porownanie() {
        assert_eq!(super::podwojona_kwota(), 42);
    }
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
