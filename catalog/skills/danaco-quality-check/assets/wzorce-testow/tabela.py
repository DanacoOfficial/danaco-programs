# skill: danaco-quality-check
# danaco-id: danaco-id-0643
# program: danaco-quality-check
# plik: assets/wzorce-testow/tabela.py
# Wzór testu tabelarycznego (pytest). Wartości oczekiwane pochodzą z wymagania, nie z uruchomienia funkcji.
# Wymaganie: od 100 zł włącznie rabat 10%, wynik do groszy; poniżej 100 zł bez rabatu.
import pytest

from sklep import rabaty


@pytest.mark.parametrize(
    ("kwota", "oczekiwana"),
    [
        (0, 0),
        (99.99, 99.99),
        (100, 90.0),
        (123.45, 111.11),
    ],
    ids=["zero", "tuz-pod-progiem", "na-progu", "zaokraglenie-do-groszy"],
)
def test_rabat_progowy(kwota, oczekiwana):
    assert rabaty.rabat_progowy(kwota) == oczekiwana


def test_rabat_progowy_nie_zwieksza_kwoty_powyzej_progu():
    assert rabaty.rabat_progowy(1_000_000) < 1_000_000

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-quality-check` · danaco-id-0643 · plik `assets/wzorce-testow/tabela.py`
