#!/bin/sh
# skill: xmllint · danaco-id: danaco-id-0472 · program: xmllint · plik: scripts/waliduj-fa3.sh
# Waliduje e-fakturę KSeF FA(3) oficjalnym schematem offline. Schematy MF importują się adresami
# crd.gov.pl, więc skrypt kopiuje je do katalogu tymczasowego i kieruje te adresy katalogiem XML
# na pliki lokalne. Kod wyjścia jak xmllint: 0 zgodna, 3 niezgodna ze schematem, 4 nieczytelna.
set -eu
plik="${1:?użycie: waliduj-fa3.sh <faktura.xml>}"
ZRODLO=/danaco-nexus/danaco-programs/dokumenty/api-pl/srodowisko/lib/python3.13/site-packages/ksef_client/documents/fa3/schemas
KATALOG="$(dirname "$0")/../assets/katalog-ksef-fa3.xml"
robocze=$(mktemp -d "${TMPDIR:-/tmp}/fa3.XXXXXX")
trap 'rm -r "$robocze"' EXIT
cp "$ZRODLO"/*.xsd "$robocze/"
mv "$robocze/schemat_FA(3)_v1-0E.xsd" "$robocze/schemat-fa3.xsd"
sed "s#/SCIEZKA/DO/SCHEMATOW/#$robocze/#" "$KATALOG" > "$robocze/katalog.xml"
kod=0
XML_CATALOG_FILES="$robocze/katalog.xml" xmllint --noout --nonet --schema "$robocze/schemat-fa3.xsd" "$plik" || kod=$?
exit "$kod"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `xmllint` · danaco-id-0472 · plik `scripts/waliduj-fa3.sh`
