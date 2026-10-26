# skill: codeql | danaco-id: danaco-id-0059 | program: codeql | plik: assets/ramy-wewnetrzne/aplikacja.py
import wewnetrzne_ramy as ramy


def klienci_z_miasta():
    miasto = ramy.pobierz_parametr("miasto")
    return ramy.surowe_sql("SELECT * FROM klienci WHERE miasto = '" + miasto + "'")  # [V:sqli]


def klienci_z_miasta_bezpiecznie():
    miasto = ramy.pobierz_parametr("miasto")
    return ramy.sql_z_parametrami("SELECT * FROM klienci WHERE miasto = ?", [miasto])  # [S:sqli]


def liczba_klientow():
    return ramy.surowe_sql("SELECT count(*) FROM klienci")  # [S:sqli]

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `codeql` · danaco-id-0059 · plik `assets/ramy-wewnetrzne/aplikacja.py`
