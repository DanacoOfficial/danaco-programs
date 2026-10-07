#!/usr/bin/env python3
"""Dodaje do bazy stylow darktable (data.db w katalogu --configdir) styl z korekta ekspozycji.

Uzycie:
  python3 styl-ekspozycji.py KATALOG_KONFIGURACJI EV [NAZWA]
  darktable-cli plik.nef wynik.jpg --style "NAZWA" --core --configdir KATALOG_KONFIGURACJI

Baza data.db powstaje przy pierwszym uruchomieniu darktable-cli z danym --configdir
(wtedy tez importuje sie 534 stylow z wydania). Styl dopisuje DRUGA instancje modulu
exposure (nie zastepuje domyslnej) - EV dziala wzgledem wyniku domyslnego.
Parametry exposure w wersji 6 modulu (darktable 5.x): tryb, czern, EV, percentyl,
poziom docelowy, kompensacja ekspozycji z EXIF.
"""
import sqlite3, struct, sys, os

if len(sys.argv) < 3:
    sys.exit(__doc__)
konf, ev = sys.argv[1], float(sys.argv[2])
nazwa = sys.argv[3] if len(sys.argv) > 3 else f"ekspozycja {ev:+.2f} EV"
db_path = os.path.join(konf, "data.db")
if not os.path.exists(db_path):
    sys.exit(f"brak {db_path} - uruchom najpierw raz darktable-cli z --core --configdir {konf}")
db = sqlite3.connect(db_path)
wiersz = db.execute("select blendop_params, blendop_version from style_items "
                    "where operation='exposure' limit 1").fetchone()
if not wiersz:
    sys.exit("w bazie nie ma zadnego stylu z modulem exposure (baza z innej wersji?)")
db.execute("delete from style_items where styleid in (select id from styles where name=?)", (nazwa,))
db.execute("delete from styles where name=?", (nazwa,))
cur = db.execute("insert into styles(name, description) values(?, ?)", (nazwa, f"exposure {ev:+.2f} EV"))
params = struct.pack("<iffffi", 0, -0.000244140625, ev, 50.0, -4.0, 0)
db.execute("insert into style_items values(?,?,?,?,?,?,?,?,?,?,?)",
           (cur.lastrowid, 0, 6, "exposure", params, 1, wiersz[0], wiersz[1], 0, "", 0))
db.commit()
print(nazwa)
