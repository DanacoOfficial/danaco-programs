#!/bin/sh
BASE="$HOME/tmp/skille-proby/jakosc-i-bezpieczenstwo-repozytorium"
rm -rf "$BASE"
mkdir -p "$BASE"/{zizmor,checkstyle,ktlint,code-maat-git-sizer,iwyu,squawk}

echo "############################################"
echo "### 1. ZIZMOR"
echo "############################################"
cd "$BASE/zizmor"
mkdir -p .github/workflows
cat > .github/workflows/test.yml << 'EOF'
name: Recenzja PR
on:
  pull_request_target:
    types: [opened, synchronize]

permissions: write-all

jobs:
  komentarz:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          ref: ${{ github.event.pull_request.head.sha }}
      - name: Wypisz tytul PR
        run: |
          echo "Nowy PR: ${{ github.event.pull_request.title }}"
          npm install
          npm test
EOF
echo "--- plik wejsciowy ---"
cat .github/workflows/test.yml
echo "--- zizmor --offline (plain) ---"
time zizmor --offline .github/workflows/test.yml 2>&1 | tee wynik-plain.txt || true
echo "--- zizmor --offline --format json (liczba ustalen) ---"
zizmor --offline --format json .github/workflows/test.yml > wynik.json 2>wynik-json.stderr || true
python3 -c "import json;d=json.load(open('wynik.json'));print('liczba ustalen:', len(d));[print('-', x['ident'], x['determinations']['severity'] if 'determinations' in x else '') for x in d]" 2>&1 | head -20
echo "--- rozmiar wynik.json ---"
wc -c wynik.json

echo
echo "############################################"
echo "### 2. CHECKSTYLE"
echo "############################################"
cd "$BASE/checkstyle"
mkdir -p src
cat > src/Faktura.java << 'EOF'
package pl.danaco.przyklad;

public class Faktura{
    public int Numer_Faktury;
    private String klient;

    public Faktura(int n,String k){
        Numer_Faktury=n;
        klient = k;
    }

    public String opisz()
    {
        return "Faktura " + Numer_Faktury + " dla " + klient;
    }
}
EOF
echo "--- plik wejsciowy ---"
cat src/Faktura.java
echo "--- checkstyle -c /google_checks.xml ---"
time checkstyle -c /google_checks.xml src 2>&1 | tee wynik-google.txt || true
echo "kod wyjscia: $?"
echo "--- checkstyle -c /sun_checks.xml ---"
time checkstyle -c /sun_checks.xml src 2>&1 | tee wynik-sun.txt || true
echo "--- checkstyle z raportem XML ---"
checkstyle -c /google_checks.xml -f xml -o raport.xml src 2>&1 | tail -5 || true
wc -c raport.xml 2>&1
head -c 600 raport.xml 2>&1; echo

echo
echo "############################################"
echo "### 3. KTLINT"
echo "############################################"
cd "$BASE/ktlint"
mkdir -p src
cat > src/Faktura.kt << 'EOF'
package pl.danaco.przyklad

data class Faktura(val numer:Int,val klient:String) {
    fun opisz():String{
        return "Faktura "+numer+" dla "+klient
    }
}

fun main() {
val f=Faktura(1,"Testowy klient")
println(f.opisz())
}
EOF
echo "--- plik wejsciowy ---"
cat src/Faktura.kt
echo "--- ktlint (lint, domyslny ruleset) ---"
time ktlint "src/**/*.kt" 2>&1 | tee wynik-lint.txt || true
echo "kod wyjscia: $?"
echo "--- ktlint --reporter=json ---"
ktlint --reporter=json "src/**/*.kt" > wynik.json 2>wynik-json.stderr || true
cat wynik.json
echo
echo "--- ktlint -F (autoformat) ---"
cp src/Faktura.kt src/Faktura.kt.przed
time ktlint -F "src/**/*.kt" 2>&1 | tee wynik-fix.txt || true
echo "--- roznica przed/po ---"
diff -u src/Faktura.kt.przed src/Faktura.kt || true

echo
echo "############################################"
echo "### 4-5. CODE-MAAT + GIT-SIZER (wspolne male repo)"
echo "############################################"
cd "$BASE/code-maat-git-sizer"
rm -rf repo
mkdir repo && cd repo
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

echo "--- log repo ---"
git log --oneline --all
echo "--- liczba commitow ---"
git rev-list --all --count

echo
echo "=== GIT-SIZER (repo czyste, male) ==="
time git-sizer 2>&1 | tee ../wynik-git-sizer.txt
echo "--- git-sizer --json --json-version=2 (fragment) ---"
git-sizer --json --json-version=2 2>/dev/null > ../wynik-git-sizer.json
python3 -c "import json;d=json.load(open('../wynik-git-sizer.json'));print(json.dumps({k:d[k] for k in list(d)[:8]}, indent=1))"
wc -c ../wynik-git-sizer.json

echo
echo "=== CODE-MAAT: przygotowanie logu git2 ==="
git log --all --numstat --date=short --pretty=format:'--%h--%ad--%aN' --no-renames > ../log.txt
echo "--- log.txt (poczatek) ---"
head -20 ../log.txt
wc -l ../log.txt
cd ..

echo "--- code-maat -a summary ---"
time code-maat -l log.txt -c git2 -a summary 2>&1 | tee wynik-summary.txt

echo "--- code-maat -a revisions (bez progu) ---"
code-maat -l log.txt -c git2 -a revisions -n 1 2>&1 | tee wynik-revisions.txt

echo "--- code-maat -a coupling (progi obnizone dla malego repo) ---"
code-maat -l log.txt -c git2 -a coupling -n 1 -m 1 -i 1 2>&1 | tee wynik-coupling.txt

echo "--- code-maat -a authors ---"
code-maat -l log.txt -c git2 -a authors -n 1 2>&1 | tee wynik-authors.txt

echo "--- code-maat -a age -n 1 ---"
code-maat -l log.txt -c git2 -a age -n 1 2>&1 | tee wynik-age.txt

echo "--- code-maat -a author-churn -n 1 ---"
code-maat -l log.txt -c git2 -a author-churn -n 1 2>&1 | tee wynik-author-churn.txt

echo
echo "############################################"
echo "### 6. INCLUDE-WHAT-YOU-USE"
echo "############################################"
cd "$BASE/iwyu"
cat > przyklad.cpp << 'EOF'
#include <vector>
#include <map>

std::vector<int> liczby = {1, 2, 3};

int main() {
    std::string napis = "test";
    return static_cast<int>(napis.size() + liczby.size());
}
EOF
echo "--- plik wejsciowy ---"
cat przyklad.cpp
echo "--- include-what-you-use przyklad.cpp (std=c++17) ---"
time include-what-you-use -std=c++17 przyklad.cpp > wynik.txt 2>&1
cat wynik.txt
echo "kod wyjscia: $?"

echo
echo "############################################"
echo "### 7. SQUAWK"
echo "############################################"
cd "$BASE/squawk"
cat > 003_zmiany_users.sql << 'EOF'
ALTER TABLE users ADD COLUMN wiek INT NOT NULL;
ALTER TABLE users DROP COLUMN stare_pole;
CREATE INDEX idx_users_email ON users (email);
EOF
echo "--- plik wejsciowy ---"
cat 003_zmiany_users.sql
echo "--- squawk (tty) ---"
time squawk 003_zmiany_users.sql 2>&1 | tee wynik-tty.txt || true
echo "kod wyjscia: $?"
echo "--- squawk --reporter json ---"
squawk --reporter json 003_zmiany_users.sql > wynik.json 2>wynik-json.stderr || true
cat wynik.json
echo
echo "--- squawk --exclude ---"
squawk --exclude=require-concurrent-index-creation 003_zmiany_users.sql 2>&1 | tee wynik-exclude.txt || true

echo
echo "############################################"
echo "### GOTOWE"
echo "############################################"
du -sh "$BASE"
find "$BASE" -type f | sort
