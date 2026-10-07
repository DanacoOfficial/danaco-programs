#!/bin/bash
set -e
export PATH=/danaco/programy/bin:$PATH
cd ~/tmp/skille-proby/keepassxc-cli
rm -f test.kdbx
echo "== 1. utworzenie bazy (haslo przez stdin) =="
{ echo "TestoweHaslo123!"; echo "TestoweHaslo123!"; } | keepassxc-cli db-create -p -q test.kdbx
ls -la test.kdbx

echo "== 2. dodanie wpisu z reczne podanym haslem =="
{ echo "TestoweHaslo123!"; echo "SekretneHaslo1"; } | keepassxc-cli add -p -u "jan.kowalski" --url "https://example.com" test.kdbx "Serwer testowy"

echo "== 3. dodanie wpisu z wygenerowanym haslem =="
echo "TestoweHaslo123!" | keepassxc-cli add -g -L 20 -U -l -n -s test.kdbx "Konto wygenerowane"

echo "== 4. listowanie wpisow =="
echo "TestoweHaslo123!" | keepassxc-cli ls test.kdbx

echo "== 5. pokazanie wpisu (bez ujawniania hasla) =="
echo "TestoweHaslo123!" | keepassxc-cli show test.kdbx "Serwer testowy"

echo "== 6. pokazanie z ujawnieniem atrybutow chronionych =="
echo "TestoweHaslo123!" | keepassxc-cli show -s -a Password test.kdbx "Serwer testowy"

echo "== 7. generator hasel z polityka =="
keepassxc-cli generate -L 24 -U -l -n -s --exclude-similar

echo "== 8. oszacowanie zlozonosci hasla =="
echo "korrekt-koń-baterja-spinacz" | keepassxc-cli estimate

echo "== 9. utworzenie grupy =="
echo "TestoweHaslo123!" | keepassxc-cli mkdir test.kdbx "Serwery"

echo "== 10. przeniesienie wpisu do grupy =="
echo "TestoweHaslo123!" | keepassxc-cli mv test.kdbx "Serwer testowy" "Serwery/Serwer testowy"

echo "== 11. wyszukiwanie =="
echo "TestoweHaslo123!" | keepassxc-cli search test.kdbx "serwer"

echo "== 12. eksport do CSV =="
echo "TestoweHaslo123!" | keepassxc-cli export -f csv test.kdbx | head -5

echo "== 13. informacje o bazie =="
echo "TestoweHaslo123!" | keepassxc-cli db-info test.kdbx

echo "== 14. analiza hasel (health check) =="
echo "TestoweHaslo123!" | keepassxc-cli analyze test.kdbx || true

echo "== 15. usuniecie wpisu =="
echo "TestoweHaslo123!" | keepassxc-cli rm test.kdbx "Konto wygenerowane"

echo "OK - wszystkie kroki wykonane"
