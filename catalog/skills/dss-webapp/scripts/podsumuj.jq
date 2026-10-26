# skill: dss-webapp
# danaco-id: danaco-id-0395
# program: dss-webapp
# plik: scripts/podsumuj.jq
# Jeden wiersz na podpis z raportu waliduj.sh: jq -r -f podsumuj.jq raport.json
.SimpleReport as $s |
"Dokument: \($s.DocumentName)  podpisów: \($s.SignaturesCount)  ważnych: \($s.ValidSignaturesCount)  polityka: \($s.ValidationPolicy.PolicyName)",
($s.signatureOrTimestampOrEvidenceRecord // [] | .[] | select(.Signature) | .Signature |
 "- \(.SignedBy) | \(.Indication)\(if .SubIndication then "/" + .SubIndication else "" end) | poziom: \(.SignatureLevel.value) | format: \(.SignatureFormat) | czas: \(.SigningTime) | najlepszy czas: \(.BestSignatureTime) | zakres: \([.SignatureScope[]?.name] | join(","))",
 (.AdESValidationDetails.Error[]?, .QualificationDetails.Error[]? | "    błąd: \(.value)"))

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `dss-webapp` · danaco-id-0395 · plik `scripts/podsumuj.jq`
