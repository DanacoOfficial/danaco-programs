# skill: unar
# danaco-id: danaco-id-0356
# program: unar
# plik: scripts/zrob-archiwa-testowe.py
"""Tworzy archiwa ZIP z polskimi nazwami plików do przepisów skilla.

Użycie: python3 zrob-archiwa-testowe.py [KATALOG]
W KATALOGU (domyślnie bieżącym) powstają: test-pl.zip (katalog Faktury z jednym plikiem oraz dwa pliki w korzeniu,
nazwy z polskimi znakami) i pojedynczy.zip (jeden plik w korzeniu).
"""
import os
import sys
import zipfile

ARCHIWUM_WIELOELEMENTOWE = "test-pl.zip"
ARCHIWUM_POJEDYNCZE = "pojedynczy.zip"

ZAWARTOSC = {
    "Faktury/faktura-żółć.txt": "faktura żółć\n",
    "dane-księgowość.txt": "księgowość dane\n",
    "raport-kwiecień.txt": "raport kwiecień\n",
}


def zapisz_wieloelementowe(sciezka):
    with zipfile.ZipFile(sciezka, "w", zipfile.ZIP_DEFLATED) as archiwum:
        archiwum.writestr("Faktury/", "")
        for nazwa, tresc in ZAWARTOSC.items():
            archiwum.writestr(nazwa, tresc.encode("utf-8"))


def zapisz_pojedyncze(sciezka):
    with zipfile.ZipFile(sciezka, "w", zipfile.ZIP_DEFLATED) as archiwum:
        archiwum.writestr("jedyny.txt", "jedyny plik\n".encode("utf-8"))


if len(sys.argv) > 2:
    sys.exit(__doc__)
katalog = sys.argv[1] if len(sys.argv) == 2 else "."
os.makedirs(katalog, exist_ok=True)

zapisz_wieloelementowe(os.path.join(katalog, ARCHIWUM_WIELOELEMENTOWE))
zapisz_pojedyncze(os.path.join(katalog, ARCHIWUM_POJEDYNCZE))
print("utworzono", ARCHIWUM_WIELOELEMENTOWE, "i", ARCHIWUM_POJEDYNCZE, "w", os.path.abspath(katalog))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `unar` · danaco-id-0356 · plik `scripts/zrob-archiwa-testowe.py`
