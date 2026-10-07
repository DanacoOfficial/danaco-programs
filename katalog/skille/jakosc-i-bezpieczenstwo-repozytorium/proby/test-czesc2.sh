#!/bin/sh
BASE="$HOME/tmp/skille-proby/jakosc-i-bezpieczenstwo-repozytorium"

echo "############################################"
echo "### KODY WYJSCIA - bez zaklocenia przez potok"
echo "############################################"
cd "$BASE/zizmor"
zizmor --offline .github/workflows/test.yml > /dev/null 2>&1
echo "zizmor (z ustaleniami) kod wyjscia: $?"
zizmor --offline --min-severity high .github/workflows/test.yml > /dev/null 2>&1
echo "zizmor --min-severity high kod wyjscia: $?"

cd "$BASE/checkstyle"
checkstyle -c /google_checks.xml src > /dev/null 2>&1
echo "checkstyle google_checks (tylko warning) kod wyjscia: $?"
checkstyle -c /sun_checks.xml src > /dev/null 2>&1
echo "checkstyle sun_checks (errors) kod wyjscia: $?"

cd "$BASE/ktlint"
ktlint "src/**/*.kt" > /dev/null 2>&1
echo "ktlint (z bledami stylu) kod wyjscia: $?"
ktlint -F "src/**/*.kt" > /dev/null 2>&1
echo "ktlint -F drugie uruchomienie (juz naprawione) kod wyjscia: $?"

cd "$BASE/squawk"
squawk 003_zmiany_users.sql > /dev/null 2>&1
echo "squawk (z ustaleniami) kod wyjscia: $?"

echo
echo "############################################"
echo "### CHECKSTYLE - wlasna minimalna konfiguracja"
echo "############################################"
cd "$BASE/checkstyle"
cat > wlasne_reguly.xml << 'EOF'
<?xml version="1.0"?>
<!DOCTYPE module PUBLIC
    "-//Checkstyle//DTD Checkstyle Configuration 1.3//EN"
    "https://checkstyle.org/dtds/configuration_1_3.dtd">
<module name="Checker">
    <module name="TreeWalker">
        <module name="MethodName">
            <property name="format" value="^[a-z][a-zA-Z0-9]*$"/>
        </module>
        <module name="MemberName">
            <property name="format" value="^[a-z][a-zA-Z0-9]*$"/>
        </module>
        <module name="EmptyLineSeparator"/>
        <module name="NeedBraces"/>
    </module>
</module>
EOF
time checkstyle -c wlasne_reguly.xml src 2>&1 | tee wynik-wlasne.txt
echo "kod wyjscia (osobno): "
checkstyle -c wlasne_reguly.xml src > /dev/null 2>&1; echo $?

echo
echo "############################################"
echo "### CODE-MAAT - coupling z progami DOMYSLNYMI (pulapka)"
echo "############################################"
cd "$BASE/code-maat-git-sizer"
echo "--- domyslne progi (min-revs=5, min-shared-revs=5) na repo z 6 commitami ---"
code-maat -l log.txt -c git2 -a coupling 2>&1 | tee wynik-coupling-domyslne.txt
echo "(koniec, sprawdz czy puste)"

echo
echo "############################################"
echo "### IWYU - wersja poprawiona (kod kompilujacy sie), realne sugestie"
echo "############################################"
cd "$BASE/iwyu"
cat > przyklad2.cpp << 'EOF'
#include <vector>
#include <map>

std::map<int, int> licznik;

int main() {
    std::pair<int, int> p = {1, 2};
    licznik[p.first] = p.second;
    return static_cast<int>(licznik.size());
}
EOF
echo "--- plik wejsciowy (poprawiony) ---"
cat przyklad2.cpp
echo "--- include-what-you-use przyklad2.cpp ---"
include-what-you-use -std=c++17 przyklad2.cpp > wynik2.txt 2>&1
ec=$?
cat wynik2.txt
echo "kod wyjscia: $ec"

echo
echo "############################################"
echo "### ZIZMOR - formaty dodatkowe"
echo "############################################"
cd "$BASE/zizmor"
zizmor --offline --format sarif .github/workflows/test.yml > wynik.sarif 2>wynik-sarif.stderr
echo "rozmiar sarif:"; wc -c wynik.sarif
python3 -c "import json;d=json.load(open('wynik.sarif'));print('schema OK, run count:', len(d['runs']))"
zizmor --offline --format github .github/workflows/test.yml > wynik-github.txt 2>&1
head -3 wynik-github.txt

echo
echo "############################################"
echo "### SQUAWK - opcja --pg-version (dalej statycznie, bez bazy)"
echo "############################################"
cd "$BASE/squawk"
time squawk --pg-version 15.0 003_zmiany_users.sql > wynik-pgver.txt 2>&1
echo "kod wyjscia: $?"
tail -3 wynik-pgver.txt
echo "--- squawk plik nieistniejacy (sprawdzenie zachowania bledu, bez polaczenia z siecia/baza) ---"
squawk brak-takiego-pliku.sql 2>&1
echo "kod wyjscia: $?"

echo
echo "GOTOWE CZESC 2"
