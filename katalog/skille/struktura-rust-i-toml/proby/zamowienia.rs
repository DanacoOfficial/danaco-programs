use crate::pomoce::zapisz_log;
use crate::uzytkownicy::Uzytkownik;

pub struct Zamowienie {
    pub klient: Uzytkownik,
    pub kwota: u32,
}

pub fn utworz(klient: Uzytkownik, kwota: u32) -> Zamowienie {
    zapisz_log("tworze zamowienie");
    Zamowienie { klient, kwota }
}
