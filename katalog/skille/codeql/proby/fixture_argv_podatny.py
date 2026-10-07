import os
import sys

def glowna():
    # PODATNOSC CELOWA: sys.argv to rozpoznane przez CodeQL zrodlo danych niezaufanych
    nazwa_pliku = sys.argv[1]
    os.system('cat ' + nazwa_pliku)

if __name__ == '__main__':
    glowna()
