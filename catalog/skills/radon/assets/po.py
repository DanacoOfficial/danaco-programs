# Skill radon · danaco-id-0844 · plik assets/po.py
STAWKI_PL = {"ksiazka": 5, "zywnosc": 5, "lek": 8}
ODWROTNE_OBCIAZENIE = ("DE", "FR")


def stawka_vat(kategoria, kraj, firma):
    if kraj == "PL":
        return STAWKI_PL.get(kategoria, 23)
    if kraj in ODWROTNE_OBCIAZENIE and firma:
        return 0
    return 23

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
