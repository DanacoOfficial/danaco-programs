.SimpleReport as $s |
"Dokument: \($s.DocumentName)  podpisow: \($s.SignaturesCount)  waznych: \($s.ValidSignaturesCount)  polityka: \($s.ValidationPolicy.PolicyName)",
($s.signatureOrTimestampOrEvidenceRecord // [] | .[] | select(.Signature) | .Signature |
 "- \(.SignedBy) | \(.Indication)\(if .SubIndication then "/" + .SubIndication else "" end) | poziom: \(.SignatureLevel.value) | format: \(.SignatureFormat) | czas: \(.SigningTime) | najlepszy czas: \(.BestSignatureTime) | zakres: \([.SignatureScope[]?.name]|join(","))",
 (.AdESValidationDetails.Error[]?, .QualificationDetails.Error[]? | "    blad: \(.value)"))
