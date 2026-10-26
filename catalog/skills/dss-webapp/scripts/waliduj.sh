#!/bin/bash
# skill: dss-webapp
# danaco-id: danaco-id-0395
# program: dss-webapp
# plik: scripts/waliduj.sh
# Walidacja podpisu przez REST EU DSS; raport JSON (SimpleReport, DetailedReport) na stdout.
# Użycie: waliduj.sh PLIK_PODPISANY PORT [PLIK_ORYGINALNY]
# Trzeci argument podaj przy podpisie odłączonym (.p7s, .xades obok dokumentu).
set -eu
plik=${1:?podaj plik}
port=${2:?podaj port}
oryginal=${3:-}
orig_json='[]'
if [ -n "$oryginal" ]; then
  orig_json=$(printf '[{"bytes":"%s","name":"%s"}]' "$(base64 -w0 "$oryginal")" "$(basename "$oryginal")")
fi
printf '{"signedDocument":{"bytes":"%s","name":"%s"},"originalDocuments":%s,"policy":null,"signatureId":null}' \
  "$(base64 -w0 "$plik")" "$(basename "$plik")" "$orig_json" |
  curl -sf -m 180 -H 'Content-Type: application/json' -H 'Accept: application/json' --data-binary @- \
    "http://127.0.0.1:$port/services/rest/validation/validateSignature"

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `dss-webapp` · danaco-id-0395 · plik `scripts/waliduj.sh`
