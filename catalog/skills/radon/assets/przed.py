# Skill radon · danaco-id-0844 · plik assets/przed.py
def stawka_vat(kategoria, kraj, firma):
    if kraj == "PL":
        if kategoria == "ksiazka":
            return 5
        elif kategoria == "zywnosc":
            return 5
        elif kategoria == "lek":
            return 8
        elif kategoria == "usluga":
            return 23
        else:
            return 23
    elif kraj in ("DE", "FR") and firma:
        return 0
    elif kraj in ("DE", "FR") and not firma:
        return 23
    else:
        return 23

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
