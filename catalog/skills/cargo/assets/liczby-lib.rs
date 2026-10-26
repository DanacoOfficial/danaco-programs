// skill: cargo · danaco-id: danaco-id-0649 · program: cargo · plik: assets/liczby-lib.rs
// Biblioteka próbna do przepisu testów: funkcja i dwa testy jednostkowe.
pub fn srednia(v: &[f64]) -> Option<f64> {
    if v.is_empty() { None } else { Some(v.iter().sum::<f64>() / v.len() as f64) }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn pusta() { assert_eq!(srednia(&[]), None); }
    #[test]
    fn trzy() { assert_eq!(srednia(&[1.0, 2.0, 3.0]), Some(2.0)); }
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
