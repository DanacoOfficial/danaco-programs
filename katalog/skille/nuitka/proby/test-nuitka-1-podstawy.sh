#!/bin/bash
set -x
BASE=~/tmp/skille-proby/nuitka
mkdir -p "$BASE"
cd "$BASE"
LOCK=/danaco-nexus/danaco-cache/blokady/ciezki-proces.lock

cat > prosty.py << 'EOF'
def powitaj(imie):
    return f"Czesc, {imie}!"


if __name__ == "__main__":
    print(powitaj("Nexus"))
EOF

echo "=== czas zwyklego uruchomienia interpretera (baza porownawcza) ==="
time python3 prosty.py

echo "=== 1) kompilacja domyslna (accelerated) ==="
flock "$LOCK" nice -n 19 ionice -c3 timeout 900 nuitka prosty.py
echo "kod wyjscia: $?"
ls -la prosty* 2>&1
find . -maxdepth 1 -name "prosty.bin" -o -name "prosty" 2>/dev/null

echo "=== uruchomienie skompilowanej binarki (accelerated) ==="
if [ -f ./prosty.bin ]; then BIN=./prosty.bin; else BIN=./prosty; fi
time "$BIN"
file "$BIN"
ls -la "$BIN"

echo "=== rozmiar katalogu budowy ==="
du -sh prosty.build 2>&1
