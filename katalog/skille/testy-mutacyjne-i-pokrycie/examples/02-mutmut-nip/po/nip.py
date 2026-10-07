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
    # suma % 11 == 10 nie może równać się żadnej cyfrze – osobny warunek był zbędny
    # (mutmut: mutant `== 10` → `== 11` przeżywał, bo był równoważny).
    return suma % 11 == int(nip[9])


def formatuj(tekst: str) -> str:
    """Zapis 123-456-78-90; wyjątek dla niepoprawnego NIP."""
    nip = normalizuj(tekst)
    if not czy_poprawny(nip):
        raise ValueError(f"Niepoprawny NIP: {tekst!r}")
    return f"{nip[:3]}-{nip[3:6]}-{nip[6:8]}-{nip[8:]}"
