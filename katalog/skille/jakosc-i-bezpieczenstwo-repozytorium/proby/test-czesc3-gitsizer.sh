#!/bin/sh
D="$HOME/tmp/skille-proby/jakosc-i-bezpieczenstwo-repozytorium/gitsizer2"
rm -rf "$D"
mkdir -p "$D"
cd "$D"
git init -q
git config user.email "danaco-test@example.invalid"
git config user.name "Danaco Test"

cat > a.py << 'EOF'
def suma(a, b):
    return a + b
EOF
cat > b.py << 'EOF'
def roznica(a, b):
    return a - b
EOF
git add a.py b.py
GIT_AUTHOR_DATE="2026-06-01T10:00:00" GIT_COMMITTER_DATE="2026-06-01T10:00:00" git commit -q -m "Poczatek: a.py i b.py" --author="Ala Nowak <ala@example.invalid>"

cat >> a.py << 'EOF'

def mnozenie(a, b):
    return a * b
EOF
cat > c.md << 'EOF'
# Dokumentacja
Opis modulu a.py i b.py.
EOF
git add a.py c.md
GIT_AUTHOR_DATE="2026-06-05T10:00:00" GIT_COMMITTER_DATE="2026-06-05T10:00:00" git commit -q -m "Dodaj mnozenie, dokumentacja" --author="Ala Nowak <ala@example.invalid>"

sed -i 's/a + b/a + b  # suma/' a.py
sed -i 's/a - b/a - b  # roznica/' b.py
git add a.py b.py
GIT_AUTHOR_DATE="2026-06-10T10:00:00" GIT_COMMITTER_DATE="2026-06-10T10:00:00" git commit -q -m "Komentarze w a.py i b.py razem" --author="Bartek Kowal <bartek@example.invalid>"

cat >> b.py << 'EOF'

def dzielenie(a, b):
    return a / b
EOF
git add b.py
GIT_AUTHOR_DATE="2026-06-15T10:00:00" GIT_COMMITTER_DATE="2026-06-15T10:00:00" git commit -q -m "Dodaj dzielenie do b.py" --author="Bartek Kowal <bartek@example.invalid>"

sed -i 's/a \* b/a * b  # mnozenie/' a.py
sed -i 's/a \/ b/a \/ b  # dzielenie/' b.py
git add a.py b.py
GIT_AUTHOR_DATE="2026-06-20T10:00:00" GIT_COMMITTER_DATE="2026-06-20T10:00:00" git commit -q -m "Kolejne komentarze razem w a.py i b.py" --author="Ala Nowak <ala@example.invalid>"

cat >> c.md << 'EOF'
Dodano dzielenie i mnozenie.
EOF
git add c.md
GIT_AUTHOR_DATE="2026-06-25T10:00:00" GIT_COMMITTER_DATE="2026-06-25T10:00:00" git commit -q -m "Aktualizacja dokumentacji" --author="Bartek Kowal <bartek@example.invalid>"

echo "=== git-sizer --verbose (pelne, threshold=0) ==="
git-sizer --verbose 2>&1

echo
echo "=== prawdziwe klucze JSON (json-version=2) ==="
git-sizer --json --json-version=2 2>/dev/null > wynik-pelny.json
wc -c wynik-pelny.json
python3 -c "
import json
d = json.load(open('wynik-pelny.json'))
for k in sorted(d.keys()):
    v = d[k]
    if isinstance(v, dict):
        print(f\"{k}: value={v.get('value')} unit={v.get('unit')} referenceValue={v.get('referenceValue')} levelOfConcern={v.get('levelOfConcern')} desc={v.get('description')}\")
    else:
        print(f'{k}: {v}')
"

echo
echo "=== dla porownania json-version=1 (domyslny), pierwsze klucze ==="
git-sizer --json 2>/dev/null | python3 -c "import json,sys;d=json.load(sys.stdin);print(sorted(d.keys())[:15])"

cd /
rm -rf "$D"
