#!/bin/bash
set -x
BASE=~/tmp/skille-proby/nuitka
cd "$BASE"

# --- A) projekt 2-plikowy: accelerated bez --follow-imports (domyslnie off) ---
mkdir -p proj_a && cd proj_a
cat > pomocnik.py << 'EOF'
def formatuj(x):
    return f"[{x}]"
EOF
cat > main_a.py << 'EOF'
from pomocnik import formatuj
print(formatuj("dziala"))
EOF
nuitka --output-dir=wynik_a main_a.py
echo "--- uruchomienie z obecnym pomocnik.py ---"
./wynik_a/main_a.bin
echo "--- usuwamy pomocnik.py i probujemy ponownie (oczekiwany blad importu) ---"
mv pomocnik.py pomocnik.py.schowany
./wynik_a/main_a.bin
echo "kod wyjscia: $?"
mv pomocnik.py.schowany pomocnik.py
cd ..

# --- B) to samo z --follow-imports: modul wlaczony DO binarki ---
mkdir -p proj_b && cd proj_b
cat > pomocnik.py << 'EOF'
def formatuj(x):
    return f"[{x}]"
EOF
cat > main_b.py << 'EOF'
from pomocnik import formatuj
print(formatuj("dziala"))
EOF
nuitka --follow-imports --output-dir=wynik_b main_b.py
echo "--- usuwamy pomocnik.py PRZED pierwszym uruchomieniem (test czy jest wbudowany) ---"
rm -f pomocnik.py
./wynik_b/main_b.bin
echo "kod wyjscia: $?"
cd ..

# --- C) zaleznosc zewnetrzna zainstalowana w srodowisku nuitka (zstandard) ---
mkdir -p proj_c && cd proj_c
cat > main_c.py << 'EOF'
import zstandard
print("zstandard wersja:", zstandard.__version__)
dane = zstandard.compress(b"test kompresji" * 100)
print("skompresowano bajtow:", len(dane))
EOF
NUITKA_PY=/danaco-nexus/danaco-programs/kod/nuitka/srodowisko/bin/python
"$NUITKA_PY" main_c.py
nuitka --output-dir=wynik_c main_c.py
./wynik_c/main_c.bin
cd ..

# --- D) czysta weryfikacja kodu wyjscia przy braku kompilatora (bez zaburzania przez potok) ---
cd "$BASE"
CC=/nie/ma/takiego/gcc nuitka --output-dir=zly_kompilator_wynik2 prosty.py > zly_kompilator_log.txt 2>&1
echo "prawdziwy kod wyjscia nuitka przy zlym CC: $?"
tail -5 zly_kompilator_log.txt

# --- E) naprawa: bez CC (domyslny gcc wykryty automatycznie) ---
nuitka --output-dir=naprawiony_wynik prosty.py > naprawiony_log.txt 2>&1
echo "kod wyjscia po naprawie (bez CC): $?"
tail -3 naprawiony_log.txt

# --- F) atrybut __compiled__ jako pewny test czy modul jest skompilowany ---
NUITKA_PY=/danaco-nexus/danaco-programs/kod/nuitka/srodowisko/bin/python
cd modul_wynik 2>/dev/null && "$NUITKA_PY" -c "import mojmodul; print('compiled attr:', getattr(mojmodul, '__compiled__', 'BRAK'))"
