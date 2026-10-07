pub fn klasyfikuj(x: i32) -> &'static str {
    if x < 0 {
        "ujemna"
    } else if x == 0 {
        "zero"
    } else {
        "dodatnia"
    }
}

#[cfg(test)]
mod testy {
    use super::*;
    #[test]
    fn test_dodatnia() {
        assert_eq!(klasyfikuj(5), "dodatnia");
    }
    #[test]
    fn test_zero() {
        assert_eq!(klasyfikuj(0), "zero");
    }
}
