#!/bin/bash
set -x
BASE=~/tmp/skille-proby/python-jakosc-kodu/pyrefly-projekt
cd "$BASE"

echo "=== stan glowny.py (powinien nadal miec blad) ==="
cat glowny.py

echo "=== 1) pyrefly check BEZ configu, preset domyslny basic - potwierdzenie 0 errors (za slabe) ==="
rm -f pyrefly.toml
pyrefly check glowny.py 2>&1

echo "=== 2) pyrefly check --preset default - powinien zlapac blad ==="
pyrefly check --preset default glowny.py 2>&1
echo "kod wyjscia: $?"

echo "=== 3) to samo w JSON ==="
pyrefly check --preset default glowny.py --output-format json -o - 2>/dev/null

echo "=== 4) pyrefly init --non-interactive (bezpieczne w automatyzacji) ==="
pyrefly init --non-interactive . 2>&1
echo "kod wyjscia: $?"
cat pyrefly.toml

echo "=== 5) pyrefly check po zapisaniu configu (powinien juz sam lapac blad bez --preset) ==="
pyrefly check 2>&1
echo "kod wyjscia: $?"

echo "=== 6) preset strict dla porownania ==="
pyrefly check --preset strict glowny.py 2>&1 | tail -15

echo "=== 7) naprawa bledu, ponowne sprawdzenie - czysty wynik ==="
sed -i 's/dodaj(2, "trzy")/dodaj(2, 3)/' glowny.py
pyrefly check 2>&1
echo "kod wyjscia: $?"

echo "=== 8) dump-config ==="
pyrefly dump-config glowny.py 2>&1 | head -20

echo "=== 9) snippet (fragment bez pliku, blad typu wprost) ==="
echo 'x: int = "napis"' | pyrefly snippet 2>&1
echo "kod wyjscia: $?"

echo "=== 10) infer - dodanie adnotacji do funkcji bez typow ==="
cat > bez_typow.py << 'EOF'
def pomnoz(a, b):
    return a * b
EOF
pyrefly infer bez_typow.py 2>&1 | head -20
