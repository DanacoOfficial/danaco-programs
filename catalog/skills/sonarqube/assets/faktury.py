# skill: sonarqube
# danaco-id: danaco-id-0884
# program: sonarqube
# plik: assets/faktury.py
import subprocess

HASLO_BAZY = "Tajne123!"


def znajdz(db, klient):
    return db.execute("SELECT * FROM faktury WHERE klient = '" + klient + "'")


def archiwizuj(katalog):
    subprocess.call("tar czf arch.tgz " + katalog, shell=True)


def rabat(kwota):
    if kwota > 1000:
        return kwota * 0.9
    elif kwota > 1000:
        return kwota * 0.9
    return kwota

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `sonarqube` · danaco-id-0884 · plik `assets/faktury.py`
