# skill: xdotool | danaco-id: danaco-id-0370 | program: xdotool | plik: scripts/schowek.py
"""Wystawia tekst w schowku X11 (CLIPBOARD) przez N sekund, do wklejenia ctrl+v w aplikacji.

Na serwerze nie ma xclip ani xsel. Użycie: python3 schowek.py TEKST [SEKUNDY]

Schowek X11 istnieje tylko, dopóki właściciel zaznaczenia działa, dlatego skrypt trzyma niewidoczne
okno Tk przez podany czas (domyślnie 5 s), a wklejenie ctrl+v trzeba wysłać w tym oknie czasowym.
Tak wpisuje się polskie znaki, których `xdotool type` nie odwzorowuje na każdym układzie klawiatury.
"""

import sys
import tkinter as tk

tekst = sys.argv[1]
sekundy = float(sys.argv[2]) if len(sys.argv) > 2 else 5
okno = tk.Tk()
okno.withdraw()
okno.clipboard_clear()
okno.clipboard_append(tekst)
okno.update()
okno.after(int(sekundy * 1000), okno.destroy)
okno.mainloop()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
