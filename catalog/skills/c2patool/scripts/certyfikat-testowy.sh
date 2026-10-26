#!/usr/bin/env bash
# skill: c2patool · danaco-id: danaco-id-0950 · program: c2patool · plik: scripts/certyfikat-testowy.sh
# Tworzy w bieżącym katalogu testowy łańcuch: ca-cert.pem (własne CA), klucz.pem i cert.pem (leaf + CA).
set -eo pipefail
dni=${1:-30}
openssl ecparam -name prime256v1 -genkey -noout -out ca-klucz.pem
openssl req -new -x509 -key ca-klucz.pem -out ca-cert.pem -days "$((dni * 2))" \
  -subj "/CN=Danaco Test CA/O=Danaco/C=PL" \
  -addext "basicConstraints=critical,CA:true" -addext "keyUsage=critical,keyCertSign,cRLSign" 2>/dev/null
openssl ecparam -name prime256v1 -genkey -noout -out klucz.pem
openssl req -new -key klucz.pem -out leaf.csr -subj "/CN=Danaco Signer/O=Danaco/C=PL" 2>/dev/null
printf 'basicConstraints=critical,CA:false\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=critical,emailProtection\n' > leaf.ext
openssl x509 -req -in leaf.csr -CA ca-cert.pem -CAkey ca-klucz.pem -CAcreateserial \
  -out leaf-cert.pem -days "$dni" -extfile leaf.ext 2>/dev/null
cat leaf-cert.pem ca-cert.pem > cert.pem
rm leaf.csr leaf.ext ca-cert.srl
echo "łańcuch testowy: cert.pem (leaf + CA), klucz.pem, ca-cert.pem"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `c2patool` · danaco-id-0950 · plik `scripts/certyfikat-testowy.sh`
