# skill: xdotool | danaco-id: danaco-id-0370 | program: xdotool | plik: scripts/formularz.py
"""Okno próbne Tk: pole tekstowe i przycisk; Enter albo klik zapisuje tekst do pliku i zamyka okno.

Użycie: python3 formularz.py PLIK_WYNIKU

Okno ma tytuł "Formularz testowy" (po nim szuka go `xdotool search --name`) i stałą geometrię
400x120 w punkcie 50,50, więc przepisy mogą liczyć klik od lewego górnego rogu okna. Pole ma fokus
od startu; plik wyniku powstaje dopiero po zatwierdzeniu, a jego brak oznacza, że zdarzenia nie dotarły.
"""

import sys
import tkinter as tk

wynik = sys.argv[1]
okno = tk.Tk()
okno.title("Formularz testowy")
okno.geometry("400x120+50+50")
pole = tk.Entry(okno, width=40)
pole.pack(pady=10)
pole.focus_set()


def zapisz(_zdarzenie=None):
    with open(wynik, "w", encoding="utf-8") as plik:
        plik.write(pole.get())
    okno.destroy()


tk.Button(okno, text="Zapisz", command=zapisz).pack()
okno.bind("<Return>", zapisz)
okno.mainloop()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
