#!/bin/bash
# Walidacja podpisu przez REST EU DSS: waliduj.sh PLIK [PORT] -> JSON raportu na stdout
plik=$1; port=${2:-8080}
b64=$(base64 -w0 "$plik")
printf '{"signedDocument":{"bytes":"%s","name":"%s"},"originalDocuments":[],"policy":null,"signatureId":null}' "$b64" "$(basename "$plik")" |
curl -s -m 120 -H 'Content-Type: application/json' -H 'Accept: application/json' --data-binary @- \
  "http://127.0.0.1:$port/services/rest/validation/validateSignature"
