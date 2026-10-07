/// Kwota w groszach na n rat; reszta w pierwszych ratach.
pub fn rozloz(grosze: i64, n: i64) -> Vec<i64> {
    let baza = grosze / n;
    let reszta = grosze - baza * n;
    (0..n).map(|i| baza + if i < reszta { 1 } else { 0 }).collect()
}

#[cfg(test)]
mod testy {
    use super::*;
    #[test]
    fn sto_na_trzy() { assert_eq!(rozloz(10000, 3).iter().sum::<i64>(), 10000); }
}
