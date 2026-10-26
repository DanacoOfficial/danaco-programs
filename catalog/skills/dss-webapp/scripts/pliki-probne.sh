#!/bin/bash
# skill: dss-webapp
# danaco-id: danaco-id-0395
# program: dss-webapp
# plik: scripts/pliki-probne.sh
# Tworzy w bieżącym katalogu pliki do próby walidacji: umowa.pdf (bez podpisu), podp.pdf (PAdES-B
# certyfikatem samopodpisanym) i zmieniony.pdf (podp.pdf z jednym bajtem zmienionym w treści).
# Klucz, certyfikat i hasło powstają z prawami 600 i służą tylko do prób.
set -eu
umask 077
printf '= Umowa\nTreść umowy.\n' > umowa.typ
typst compile --ignore-system-fonts umowa.typ umowa.pdf
openssl rand -hex 12 > haslo.txt
openssl req -x509 -newkey rsa:2048 -keyout klucz.pem -out cert.pem -days 365 -nodes \
  -subj "/CN=Jan Testowy/O=Danaco/C=PL" \
  -addext "keyUsage=critical,digitalSignature,nonRepudiation" 2>/dev/null
openssl pkcs12 -export -inkey klucz.pem -in cert.pem -out podpis.p12 -passout file:haslo.txt
pyhanko sign addsig --use-pades --field Podpis1 pkcs12 --passfile haslo.txt umowa.pdf podp.pdf podpis.p12
python3 -c "
d = bytearray(open('podp.pdf', 'rb').read())
d[d.find(b'stream') + 20] ^= 1
open('zmieniony.pdf', 'wb').write(d)"
echo "pliki próbne: umowa.pdf podp.pdf zmieniony.pdf"

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `dss-webapp` · danaco-id-0395 · plik `scripts/pliki-probne.sh`
