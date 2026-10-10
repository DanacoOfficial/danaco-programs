---
name: lancuch-dostaw
description: "Bezpieczeństwo łańcucha dostaw oprogramowania: `cosign` podpisuje i weryfikuje obrazy kontenerów oraz artefakty (podpis bez klucza przez OIDC albo kluczem), `syft` generuje SBOM (wykaz składników) w formatach SPDX i CycloneDX z obrazu, katalogu lub archiwum. Sięgaj przy „podpisz obraz”, „zweryfikuj podpis”, „wygeneruj SBOM”, „co jest w tym obrazie”, „wykaz zależności do audytu”, „wymóg łańcucha dostaw / SLSA”. Wynik SBOM podajesz dalej do skanera `grype`/`trivy`."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
---

# lancuch-dostaw — cosign (podpis) + syft (SBOM)

## 1. Do czego i kiedy
- `cosign` — podpisuje i weryfikuje obrazy kontenerów oraz artefakty w rejestrze OCI; wspiera
  podpis kluczem i bez klucza (keyless, OIDC + Rekor), załączniki (attestation), SBOM jako warstwę.
- `syft` — tworzy SBOM (Software Bill of Materials): wykaz pakietów i wersji z obrazu, katalogu
  źródeł albo archiwum, w formatach SPDX i CycloneDX.

Używaj, gdy łańcuch dostaw wymaga dowodu pochodzenia obrazu (podpis) i jawnego wykazu składników
(SBOM) do audytu podatności.

## 2. Wywołania
```sh
# SBOM z obrazu lub katalogu
syft <obraz>:tag -o spdx-json=sbom.spdx.json
syft dir:. -o cyclonedx-json=sbom.cdx.json

# Podpis kluczem
cosign generate-key-pair                      # cosign.key + cosign.pub (klucz chroń hasłem)
cosign sign --key cosign.key <rejestr>/<obraz>:tag
cosign verify --key cosign.pub <rejestr>/<obraz>:tag

# Dołączenie SBOM i attestacja
cosign attest --predicate sbom.spdx.json --type spdxjson --key cosign.key <obraz>:tag
```

## 3. Pułapki
- Klucz prywatny `cosign.key` to sekret — trzymaj w `sops`/menedżerze sekretów, nigdy w repo/logach.
- Podpis keyless wymaga dostępu do Rekor/Fulcio (sieć) i tożsamości OIDC; w środowisku bez tego
  użyj podpisu kluczem.
- SBOM jest tak dobry jak dane wejściowe — dla obrazów skanuj konkretny tag/digest, nie `latest`.
- `syft` wykrywa składniki, nie podatności; podatności znajdź skanerem (`grype`, `trivy`) na
  podstawie wygenerowanego SBOM.

## 4. Powiązane
`syft` -> `grype`/`trivy` (podatności), `podman`/`buildah` (obrazy), `kubernetes` (wdrożenie
podpisanych obrazów). Wersje: cosign 3.1.3, syft 1.54.0.
