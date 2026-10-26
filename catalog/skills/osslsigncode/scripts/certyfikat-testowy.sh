#!/usr/bin/env bash
# skill: osslsigncode
# danaco-id: danaco-id-0810
# program: osslsigncode
# plik: scripts/certyfikat-testowy.sh
#
# Tworzy w bieżącym katalogu samopodpisany certyfikat podpisu kodu do prób: cert.pem, klucz.pem,
# paczkę cert.p12 i plik hasła haslo.txt (prawa 600) do opcji -readpass. Podpis takim
# certyfikatem nie jest zaufany w Windows; produkcja używa certyfikatu z urzędu certyfikacji.
# Użycie: certyfikat-testowy.sh ["CN podmiotu"]
set -euo pipefail

podmiot="${1:-Danaco Test Code Signing}"
umask 077
openssl rand -hex 12 > haslo.txt
openssl req -x509 -newkey rsa:3072 -nodes -keyout klucz.pem -out cert.pem -days 30 \
  -subj "/CN=$podmiot" -addext "extendedKeyUsage=codeSigning" 2>/dev/null
openssl pkcs12 -export -inkey klucz.pem -in cert.pem -out cert.p12 -passout file:haslo.txt
echo "certyfikat próbny: cert.pem, cert.p12 (hasło w haslo.txt), CN=$podmiot"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `osslsigncode` · danaco-id-0810 · plik `scripts/certyfikat-testowy.sh`
