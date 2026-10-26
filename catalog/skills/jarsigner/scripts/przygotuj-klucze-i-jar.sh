#!/bin/sh
# skill: jarsigner
# danaco-id: danaco-id-0735
# program: jarsigner
# plik: scripts/przygotuj-klucze-i-jar.sh
# W bieżącym katalogu: app.jar (klasa i zasób), ca.p12 z kluczem firmowego CA, firma.p12 z kluczem
# podpisującym (certyfikat wystawiony przez CA, łańcuch długości 2) i zaufane.p12 z samym certyfikatem CA.
# Hasło wszystkich magazynów bierze ze zmiennej HASLO.
set -eu
: "${HASLO:?ustaw zmienną HASLO}"
mkdir -p zrodla/pl/danaco klasy
cat > zrodla/pl/danaco/Main.java <<'JAVA'
package pl.danaco;
public class Main { public static void main(String[] a) { System.out.println("aplikacja podpisana"); } }
JAVA
echo 'zasób aplikacji' > klasy/komunikat.txt
javac -d klasy zrodla/pl/danaco/Main.java
jar --create --file app.jar --main-class pl.danaco.Main -C klasy .
keytool -genkeypair -alias ca -keyalg EC -validity 3650 -keystore ca.p12 -storepass:env HASLO \
    -dname 'CN=Danaco Test CA, O=Danaco, C=PL' -ext bc:c >/dev/null 2>&1
keytool -genkeypair -alias firma -keyalg RSA -keysize 3072 -validity 3650 -keystore firma.p12 \
    -storepass:env HASLO -dname 'CN=Danaco Test, O=Danaco, C=PL' >/dev/null 2>&1
keytool -certreq -alias firma -keystore firma.p12 -storepass:env HASLO -file firma.csr
keytool -gencert -alias ca -keystore ca.p12 -storepass:env HASLO -infile firma.csr -outfile firma.crt -validity 365 \
    -ext ku:c=digitalSignature -ext eku=codeSigning
keytool -exportcert -alias ca -keystore ca.p12 -storepass:env HASLO -file ca.crt >/dev/null 2>&1
keytool -importcert -noprompt -alias ca -file ca.crt -keystore firma.p12 -storepass:env HASLO >/dev/null 2>&1
keytool -importcert -alias firma -file firma.crt -keystore firma.p12 -storepass:env HASLO >/dev/null 2>&1
keytool -importcert -noprompt -alias ca -file ca.crt -keystore zaufane.p12 -storepass:env HASLO >/dev/null 2>&1
echo "utworzono app.jar, firma.p12 (alias firma) i zaufane.p12 (alias ca)"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `jarsigner` · danaco-id-0735 · plik `scripts/przygotuj-klucze-i-jar.sh`
