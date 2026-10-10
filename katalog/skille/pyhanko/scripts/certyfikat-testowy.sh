#!/bin/bash
# skill: pyhanko
# danaco-id: danaco-id-0434
# program: pyhanko
# plik: scripts/certyfikat-testowy.sh
# Tworzy w bieżącym katalogu certyfikat samopodpisany do prób podpisu (nie do dokumentów klienta):
# podpis.p12 (klucz i certyfikat), cert.pem (do --trust), klucz.pem, haslo.txt (hasło PKCS#12).
# Wszystkie pliki z prawami 600.
# Użycie: certyfikat-testowy.sh ["/CN=Jan Testowy/O=Danaco/C=PL"]
set -eu
umask 077
podmiot=${1:-/CN=Jan Testowy/O=Danaco/C=PL}
openssl rand -hex 12 > haslo.txt
openssl req -x509 -newkey rsa:2048 -keyout klucz.pem -out cert.pem -days 365 -nodes \
  -subj "$podmiot" -addext "keyUsage=critical,digitalSignature,nonRepudiation" 2>/dev/null
openssl pkcs12 -export -inkey klucz.pem -in cert.pem -out podpis.p12 -passout file:haslo.txt
echo "certyfikat testowy: podpis.p12, cert.pem, haslo.txt ($podmiot)"

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pyhanko` · danaco-id-0434 · plik `scripts/certyfikat-testowy.sh`
