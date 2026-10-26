# skill: cffi-gen-src
# danaco-id: danaco-id-0662
# program: cffi-gen-src
# plik: assets/dodawanie.py
import cffi

ffibuilder = cffi.FFI()
ffibuilder.cdef("int dodaj_c(int a, int b);")
ffibuilder.set_source("_dodaj", "int dodaj_c(int a, int b) { return a + b; }")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `cffi-gen-src` · danaco-id-0662 · plik `assets/dodawanie.py`
