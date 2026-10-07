"""Testy po analizie mutantów: każdy test zabija konkretną grupę przetrwałych mutantów."""
import pytest
from walidacja.nip import czy_poprawny, formatuj, normalizuj


@pytest.mark.parametrize("wejscie", [
    "5260250274",            # forma kanoniczna
    "526-025-02-74",         # myślniki
    "526 025 02 74",         # spacje
    "PL5260250274",          # prefiks VAT UE (wielkie litery)
    "pl 526-025-02-74",      # prefiks małymi + separatory  → zabija upper→lower, "PL"→"pl"
])
def test_poprawne_formy_zapisu(wejscie):
    assert czy_poprawny(wejscie)


@pytest.mark.parametrize("wejscie", [
    "5260250275",            # zła cyfra kontrolna
    "1234567890",            # suma % 11 == 10 – NIP z definicji niepoprawny → zabija `return False`→`True`
    "526025027",             # 9 cyfr
    "52602502744",           # 11 cyfr
    "52602502A4",            # litera
    "",
])
def test_niepoprawne(wejscie):
    assert not czy_poprawny(wejscie)


def test_normalizuj_dokladnie():
    assert normalizuj("  pl 526-025-02-74 ") == "5260250274"   # zabija t[2:]→t[3:], wzorce re.sub


def test_formatuj_dokladny_uklad():
    assert formatuj("PL5260250274") == "526-025-02-74"          # zabija 6 mutantów wycinków


def test_formatuj_niepoprawny_komunikat():
    with pytest.raises(ValueError, match=r"Niepoprawny NIP: '123'"):
        formatuj("123")
