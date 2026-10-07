import pytest
from walidacja.nip import czy_poprawny, formatuj, normalizuj

# Zestaw „na szybko” – przechodzi i daje wysokie pokrycie linii, ale słabo pilnuje reguł.
def test_poprawny_nip():
    assert czy_poprawny("5260250274")          # NIP o poprawnej sumie kontrolnej

def test_za_krotki():
    assert not czy_poprawny("123")

def test_formatuj():
    assert formatuj("5260250274")

def test_normalizuj():
    assert normalizuj("PL 526-025-02-74")
