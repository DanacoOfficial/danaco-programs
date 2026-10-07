#!/bin/bash
set -x
BASE=~/tmp/skille-proby/nuitka
mkdir -p "$BASE"
cd "$BASE"

# --- G) przekazywanie argumentow wiersza polecen do skompilowanej binarki ---
cat > argv_test.py << 'EOF'
import sys
print("argumenty:", sys.argv[1:])
print("liczba:", len(sys.argv) - 1)
EOF
nuitka --output-dir=argv_wynik argv_test.py
echo "--- interpretowany ---"
python3 argv_test.py alfa beta "gamma delta"
echo "--- skompilowany, te same argumenty ---"
./argv_wynik/argv_test.bin alfa beta "gamma delta"

# --- H) selektywne wykluczenie jednego modulu z --follow-imports przez --nofollow-import-to ---
mkdir -p proj_h && cd proj_h
cat > modul_a.py << 'EOF'
def z_a():
    return "wynik z modulu A"
EOF
cat > modul_b.py << 'EOF'
def z_b():
    return "wynik z modulu B"
EOF
cat > main_h.py << 'EOF'
from modul_a import z_a
try:
    from modul_b import z_b
    print(z_a(), "|", z_b())
except ModuleNotFoundError as e:
    print(z_a(), "| modul_b niedostepny:", e)
EOF
nuitka --follow-imports --nofollow-import-to=modul_b --output-dir=wynik_h main_h.py
rm -f modul_a.py modul_b.py
echo "--- uruchomienie: modul_a ma byc wbudowany, modul_b wykluczony i niedostepny ---"
./wynik_h/main_h.bin
echo "kod wyjscia: $?"
