#!/bin/bash
set -x
BASE=~/tmp/skille-proby/python-jakosc-kodu/pyrefly-projekt
mkdir -p "$BASE"
cd "$BASE"

cat > matematyka.py << 'EOF'
def dodaj(a: int, b: int) -> int:
    return a + b


def powitanie(imie: str) -> str:
    return f"Witaj, {imie}!"
EOF

cat > glowny.py << 'EOF'
from matematyka import dodaj, powitanie


def main() -> None:
    wynik: int = dodaj(2, "trzy")  # blad typu: str zamiast int
    print(powitanie("Ala"))
    print(wynik)


if __name__ == "__main__":
    main()
EOF

echo "=== 1) pyrefly check (tryb projektowy, bez configu) ==="
time pyrefly check
echo "kod wyjscia: $?"

echo "=== 2) pyrefly check na konkretnym pliku, format json ==="
pyrefly check glowny.py --output-format json -o -
echo "kod wyjscia: $?"

echo "=== 3) pyrefly check --output-format min-text ==="
pyrefly check --output-format min-text
echo "kod wyjscia: $?"

echo "=== 4) pyrefly init (tworzy config) ==="
pyrefly init .
echo "kod wyjscia: $?"
cat pyrefly.toml 2>&1

echo "=== 5) pyrefly dump-config ==="
pyrefly dump-config glowny.py 2>&1 | head -30

echo "=== 6) pyrefly snippet (fragment kodu bez pliku) ==="
echo 'x: int = "napis"' | pyrefly snippet 2>&1
echo "kod wyjscia: $?"

echo "=== 7) naprawa bledu i ponowne sprawdzenie (czysty wynik) ==="
sed -i 's/dodaj(2, "trzy")/dodaj(2, 3)/' glowny.py
time pyrefly check
echo "kod wyjscia: $?"
