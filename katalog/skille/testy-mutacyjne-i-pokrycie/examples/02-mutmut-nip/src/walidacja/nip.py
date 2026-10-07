"""Walidacja polskiego NIP (10 cyfr, suma kontrolna z wagami 6,5,7,2,3,4,5,6,7 modulo 11)."""
import re

WAGI = (6, 5, 7, 2, 3, 4, 5, 6, 7)


def normalizuj(tekst: str) -> str:
    """Usuwa prefiks PL, spacje i myślniki."""
    t = tekst.strip().upper()
    if t.startswith("PL"):
        t = t[2:]
    return re.sub(r"[\s-]", "", t)


def czy_poprawny(tekst: str) -> bool:
    nip = normalizuj(tekst)
    if len(nip) != 10 or not nip.isdigit():
        return False
    suma = sum(int(c) * w for c, w in zip(nip, WAGI))
    kontrolna = suma % 11
    if kontrolna == 10:
        return False
    return kontrolna == int(nip[9])


def formatuj(tekst: str) -> str:
    """Zapis 123-456-78-90; wyjątek dla niepoprawnego NIP."""
    nip = normalizuj(tekst)
    if not czy_poprawny(nip):
        raise ValueError(f"Niepoprawny NIP: {tekst!r}")
    return f"{nip[:3]}-{nip[3:6]}-{nip[6:8]}-{nip[8:]}"
