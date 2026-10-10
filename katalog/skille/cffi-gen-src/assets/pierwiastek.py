# skill: cffi-gen-src
# danaco-id: danaco-id-0662
# program: cffi-gen-src
# plik: assets/pierwiastek.py
import cffi

ffibuilder = cffi.FFI()
ffibuilder.cdef("double sqrt(double x);")
ffibuilder.set_source("_matma", "#include <math.h>")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `cffi-gen-src` · danaco-id-0662 · plik `assets/pierwiastek.py`
