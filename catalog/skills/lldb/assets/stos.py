# skill: lldb
# danaco-id: danaco-id-0775
# program: lldb
# plik: assets/stos.py
# Skrypt Pythona dla lldb: polecenie "stos" wypisuje powód zatrzymania, liczbę ramek i funkcję ramki 0.
# Użycie: lldb -b -o 'command script import stos.py' -o 'command script add -f stos.stos stos' -o run -k stos -k quit -- ./awaria 2
import lldb


def stos(debugger, command, result, internal_dict):
    watek = debugger.GetSelectedTarget().GetProcess().GetSelectedThread()
    print("sygnał:", watek.GetStopDescription(100))
    print("ramek:", watek.GetNumFrames())
    print("funkcja:", watek.GetFrameAtIndex(0).GetFunctionName())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `lldb` · danaco-id-0775 · plik `assets/stos.py`
