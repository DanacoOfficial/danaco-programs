# skill: hypothesis
# danaco-id: danaco-id-1026
# program: hypothesis
# plik: assets/test_wzorzec.py
# Wzorzec pliku testów właściwościowych Hypothesis: round-trip, niezmiennik, idempotentność, wyrocznia,
# strategia złożona i dane z polskimi znakami. Uruchomienie: python -m pytest -q test_wzorzec.py
import json
from dataclasses import dataclass

from hypothesis import assume, example, given, settings, strategies as st


def formatuj_kwote(grosze):
    zl, reszta = divmod(abs(grosze), 100)
    znak = "-" if grosze < 0 else ""
    return f"{znak}{zl},{reszta:02d} zł"


def parsuj_kwote(tekst):
    znak = -1 if tekst.startswith("-") else 1
    liczba = tekst.removeprefix("-").removesuffix(" zł")
    zl, reszta = liczba.split(",")
    return znak * (int(zl) * 100 + int(reszta))


@dataclass(frozen=True)
class Pozycja:
    nazwa: str
    ilosc: int
    cena_gr: int


@st.composite
def pozycje(draw):
    nazwa = draw(st.text(alphabet="aąbcćdeęfghijklłmnńoóprsśtuwyzźżAĄBCĆ -", min_size=1, max_size=30))
    ilosc = draw(st.integers(min_value=1, max_value=100))
    cena = draw(st.integers(min_value=1, max_value=10**7))
    return Pozycja(nazwa.strip() or "x", ilosc, cena)


@example(0)
@example(-1)
@given(st.integers(min_value=-10**12, max_value=10**12))
def test_round_trip_kwoty(grosze):
    assert parsuj_kwote(formatuj_kwote(grosze)) == grosze


@given(st.lists(st.integers()))
def test_sortowanie_zachowuje_elementy_i_porzadek(lista):
    wynik = sorted(lista)
    assert sorted(wynik) == wynik
    assert len(wynik) == len(lista)
    assert all(a <= b for a, b in zip(wynik, wynik[1:]))


@given(st.lists(pozycje(), min_size=1, max_size=20))
def test_suma_pozycji_jak_wyrocznia(lista):
    suma = sum(p.ilosc * p.cena_gr for p in lista)
    wolno = 0
    for p in lista:
        for _ in range(p.ilosc):
            wolno += p.cena_gr
    assert suma == wolno


@given(st.dictionaries(st.text(min_size=1, max_size=8), st.integers(), max_size=5))
def test_json_round_trip_slownika(slownik):
    assert json.loads(json.dumps(slownik)) == slownik


@settings(max_examples=200)
@given(st.integers(), st.integers())
def test_dzielenie_z_zalozeniem(a, b):
    assume(b != 0)
    assert a == (a // b) * b + a % b

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hypothesis` · danaco-id-1026 · plik `assets/test_wzorzec.py`
