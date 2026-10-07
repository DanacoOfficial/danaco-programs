pub fn parsuj_naglowek(dane: &[u8]) -> Option<u8> {
    if dane.len() >= 2 && dane[0] == 0xAB {
        if dane[1] == 0xFF {
            panic!("celowy blad przy bajcie 0xFF");
        }
        Some(dane[1])
    } else {
        None
    }
}
