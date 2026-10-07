#!/bin/bash
set -x
BASE=~/tmp/skille-proby/python-jakosc-kodu/deptry-projekt
mkdir -p "$BASE"
cd "$BASE"

cat > pyproject.toml << 'EOF'
[project]
name = "przyklad-deptry"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
    "click",
]
EOF

cat > main.py << 'EOF'
import json
import os
from packaging.version import Version

def main():
    print(json.dumps({"wersja": str(Version("1.2.3"))}))
    print(os.getcwd())

if __name__ == "__main__":
    main()
EOF

echo "=== 1) deptry . (wynik domyslny tekstowy) ==="
deptry .
echo "kod wyjscia: $?"

echo "=== 2) deptry . z wynikiem JSON do pliku ==="
deptry . -o raport-deptry.json
cat raport-deptry.json
echo "kod wyjscia: $?"

echo "=== 3) deptry . z pominieciem konkretnego kodu bledu (DEP002 nieuzywana) ==="
deptry . --ignore DEP002
echo "kod wyjscia: $?"

echo "=== 4) deptry --verbose (wiecej szczegolow o skanowanych plikach) ==="
deptry . --verbose 2>&1 | head -40

echo "=== 5) deptry na projekcie z requirements.txt zamiast pyproject.toml ==="
mkdir -p ../deptry-projekt-req
cd ../deptry-projekt-req
cat > requirements.txt << 'EOF'
click
EOF
cp ../deptry-projekt/main.py .
deptry . --requirements-files requirements.txt
echo "kod wyjscia: $?"
