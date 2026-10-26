# skill: darktable-cli
# danaco-id: danaco-id-0957
# program: darktable-cli
# plik: scripts/styl-ekspozycji.py
import argparse
import os
import sqlite3
import struct
import sys

parser = argparse.ArgumentParser(
    description="Dopisuje do bazy stylów darktable (data.db w katalogu --configdir) styl z modułem exposure "
    "o zadanej korekcie EV. Styl dokłada drugą instancję exposure, więc EV działa względem wyniku domyślnego.")
parser.add_argument("konfiguracja", help="katalog podawany darktable-cli jako --core --configdir")
parser.add_argument("ev", type=float, help="korekta ekspozycji w EV, np. -1.5")
parser.add_argument("nazwa", nargs="?", help="nazwa stylu (domyślnie: ekspozycja ±N.NN EV)")
args = parser.parse_args()

nazwa = args.nazwa or f"ekspozycja {args.ev:+.2f} EV"
baza = os.path.join(args.konfiguracja, "data.db")
if not os.path.exists(baza):
    sys.exit(f"brak {baza}: uruchom najpierw raz darktable-cli z --core --configdir {args.konfiguracja}")
polaczenie = sqlite3.connect(baza)
wzor = polaczenie.execute(
    "select blendop_params, blendop_version from style_items where operation='exposure' limit 1").fetchone()
if not wzor:
    sys.exit("w bazie nie ma stylu z modułem exposure, z którego można wziąć parametry mieszania")
polaczenie.execute("delete from style_items where styleid in (select id from styles where name=?)", (nazwa,))
polaczenie.execute("delete from styles where name=?", (nazwa,))
kursor = polaczenie.execute("insert into styles(name, description) values(?, ?)", (nazwa, f"exposure {args.ev:+.2f} EV"))
parametry = struct.pack("<iffffi", 0, -0.000244140625, args.ev, 50.0, -4.0, 0)
polaczenie.execute("insert into style_items values(?,?,?,?,?,?,?,?,?,?,?)",
                   (kursor.lastrowid, 0, 6, "exposure", parametry, 1, wzor[0], wzor[1], 0, "", 0))
polaczenie.commit()
print(nazwa)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `darktable-cli` · danaco-id-0957 · plik `scripts/styl-ekspozycji.py`
