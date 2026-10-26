# skill: python-api-pl
# danaco-id: danaco-id-0105
# program: python-api-pl
# plik: scripts/sprawdz-sekrety.py
import os
import sys

for nazwa in sys.argv[1:] or sys.exit("użycie: sprawdz-sekrety.py NAZWA [NAZWA ...]"):
    print(f"{nazwa}: {'ustawiona' if os.environ.get(nazwa) else 'brak'}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-api-pl` · danaco-id-0105 · plik `scripts/sprawdz-sekrety.py`
