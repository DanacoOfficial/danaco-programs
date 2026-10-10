# skill: torchfrtrace
# danaco-id: danaco-id-0050
# program: torchfrtrace
# plik: scripts/uzupelnij-pg-config.py
import pickle
import sys

# Zrzuty z backendu gloo (torch 2.14) mają pg_config z pustą nazwą, a wpisy odwołują się do grup
# po numerze; torchfrtrace kończy się wtedy KeyError. Skrypt dopisuje grupy z wpisów.
if len(sys.argv) < 3:
    sys.exit('użycie: uzupelnij-pg-config.py "[0, 1]" slad_0 slad_1 ...')
procesy = sys.argv[1]
for plik in sys.argv[2:]:
    with open(plik, "rb") as f:
        zrzut = pickle.load(f)
    for wpis in zrzut["entries"]:
        nazwa, opis = wpis["process_group"]
        zrzut["pg_config"].setdefault(nazwa, {"name": nazwa, "desc": opis, "ranks": procesy})
    zrzut["pg_config"].pop("", None)
    with open(plik, "wb") as f:
        pickle.dump(zrzut, f)
    print(f"{plik}: grupy {sorted(zrzut['pg_config'])}, wpisów {len(zrzut['entries'])}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `torchfrtrace` · danaco-id-0050 · plik `scripts/uzupelnij-pg-config.py`
