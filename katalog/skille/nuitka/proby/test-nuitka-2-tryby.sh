#!/bin/bash
set -x
BASE=~/tmp/skille-proby/nuitka
cd "$BASE"

# --- 1) benchmark CPU: interpretowany vs skompilowany (accelerated juz mamy) ---
cat > oblicz.py << 'EOF'
def licz_pierwsze(limit):
    c = 0
    for n in range(2, limit):
        jest = True
        i = 2
        while i * i <= n:
            if n % i == 0:
                jest = False
                break
            i += 1
        if jest:
            c += 1
    return c


if __name__ == "__main__":
    print(licz_pierwsze(120000))
EOF

echo "=== czas interpretowany (3x) ==="
for i in 1 2 3; do /usr/bin/time -f "%e s" python3 oblicz.py 2>&1 | tail -2; done

echo "=== kompilacja oblicz.py (accelerated) ==="
time nuitka --output-dir=oblicz_wynik oblicz.py
ls -la oblicz_wynik/*.bin

echo "=== czas skompilowany (3x) ==="
for i in 1 2 3; do /usr/bin/time -f "%e s" ./oblicz_wynik/oblicz.bin 2>&1 | tail -2; done

# --- 2) onefile ---
echo "=== --onefile ==="
time nuitka --onefile --output-dir=onefile_wynik prosty.py
ls -la onefile_wynik/*.bin
echo "--- dwa uruchomienia onefile (sprawdzenie czy widac rozpakowywanie) ---"
time onefile_wynik/prosty.bin
time onefile_wynik/prosty.bin

# --- 3) standalone ---
echo "=== --standalone ==="
time nuitka --standalone --output-dir=standalone_wynik prosty.py
du -sh standalone_wynik/prosty.dist
ls standalone_wynik/prosty.dist | head -5
./standalone_wynik/prosty.dist/prosty.bin

# --- 4) modul importowalny ---
cat > mojmodul.py << 'EOF'
def kwadrat(x):
    return x * x


def szesc(x):
    return x ** 6
EOF
echo "=== --module ==="
time nuitka --module --output-dir=modul_wynik mojmodul.py
ls -la modul_wynik/*.so modul_wynik/*.pyd 2>&1
echo "--- import skompilowanego modulu z powrotem do Pythona ---"
NUITKA_PY=/danaco-nexus/danaco-programs/kod/nuitka/srodowisko/bin/python
cd modul_wynik && "$NUITKA_PY" -c "import mojmodul; print('kwadrat(7)=', mojmodul.kwadrat(7)); print('plik modulu:', mojmodul.__file__)"
cd ..

# --- 5) symulacja brakujacego kompilatora C ---
echo "=== symulacja braku kompilatora C (CC wskazuje na nieistniejaca sciezke) ==="
CC=/nie/ma/takiego/gcc nuitka --output-dir=zly_kompilator_wynik prosty.py 2>&1 | tail -20
echo "kod: $?"

# --- 6) raport kompilacji XML ---
echo "=== --report=... ==="
nuitka --report=raport-kompilacji.xml --output-dir=raport_wynik prosty.py
ls -la raport-kompilacji.xml
head -c 800 raport-kompilacji.xml; echo

# --- 7) rozmiary koncowe do porownania ---
echo "=== PODSUMOWANIE ROZMIAROW ==="
du -sh oblicz_wynik/oblicz.bin onefile_wynik/prosty.bin standalone_wynik/prosty.dist modul_wynik/*.so 2>&1
