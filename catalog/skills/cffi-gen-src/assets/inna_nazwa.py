# skill: cffi-gen-src
# danaco-id: danaco-id-0662
# program: cffi-gen-src
# plik: assets/inna_nazwa.py
import cffi

ffi = cffi.FFI()
ffi.cdef("int f(int x);")
ffi.set_source("_inna", "int f(int x) { return x; }")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `cffi-gen-src` · danaco-id-0662 · plik `assets/inna_nazwa.py`
