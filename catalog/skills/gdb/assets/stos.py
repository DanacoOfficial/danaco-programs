# skill: gdb
# danaco-id: danaco-id-0708
# program: gdb
# plik: assets/stos.py
# Skrypt Pythona dla gdb: pułapka warunkowa na poziom(n == 1), odczyt zmiennej i licznik ramek.
# Użycie: gdb -batch -x stos.py --args ./awaria 4
import gdb
gdb.execute("break poziom if n == 1")
gdb.execute("run 4")
print("ramka:", gdb.selected_frame().name(), "n =", int(gdb.parse_and_eval("n")))
bt = gdb.execute("bt", to_string=True)
print("ramek:", bt.count("\n#") + 1)
gdb.execute("kill")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `gdb` · danaco-id-0708 · plik `assets/stos.py`
