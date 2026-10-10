---
name: cosign
description: "Podpisuje i weryfikuje obrazy kontenerów, pliki wydań i atestacje w ekosystemie Sigstore (cosign 3.1.3): para kluczy, podpis pliku z pakietem bundle, weryfikacja i wykrycie podmiany, atestacja SBOM do wydania, podpis i weryfikacja obrazu w rejestrze OCI, podpis bez klucza przez OIDC i dziennik przejrzystości Rekor. Używaj zawsze, gdy trzeba udowodnić pochodzenie obrazu lub archiwum wydania, sprawdzić podpis przed wdrożeniem, dołączyć SBOM jako podpisaną atestację albo spełnić wymagania łańcucha dostaw (SLSA, podpisane wydania)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0258
  program: cosign
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "3.1.3"
---

# cosign

Narzędzie Sigstore do podpisów: plików (`sign-blob`, `verify-blob`), obrazów OCI w rejestrze
(`sign`, `verify`) i atestacji in-toto (`attest`, `attest-blob`). Od linii 3 wynik podpisu to
**pakiet bundle** (`--bundle plik`, format `application/vnd.dev.sigstore.bundle.v0.3+json`)
z podpisem, kluczem lub certyfikatem i wpisem dziennika przejrzystości.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `cosign` → nakładka `/danaco-nexus/danaco-programs/bin/cosign` |
| wersja | GitVersion v3.1.3 |
| pamięć TUF | `TUF_ROOT=$DANACO_KONTO/sigstore/tuf` (ustawia nakładka) |
| hasło klucza | zmienna `COSIGN_PASSWORD` (bez niej pytanie w terminalu) |
| podpis bez publikacji | `cosign signing-config create --out bez-rekor.json` — konfiguracja bez Rekor i TSA |

**Domyślnie podpis trafia do publicznego dziennika Rekor** (`rekor.sigstore.dev`): skrót pliku
i klucz publiczny stają się publiczne na zawsze. Dla wydań publicznych to zaleta; dla artefaktów
klienta i prób utwórz konfigurację bez usług (`cosign signing-config create --out bez-rekor.json`,
wynik: puste `rekorTlogConfig` i `tsaConfig`) i podpisuj z `--signing-config bez-rekor.json`, a przy weryfikacji
`--insecure-ignore-tlog=true` (świadome pominięcie dziennika).

Kiedy co innego: wykaz składników (SBOM) — `syft`; podatności — `trivy`; podpis commita lub pliku
kluczem SSH — `ssh-keygen -Y sign` (skill `ssh`); podpis dokumentu PDF — narzędzia PAdES z dziedziny
dokumenty; szyfrowanie sekretów — `sops`, `age`.

## Przepisy

### Para kluczy, podpis pliku wydania i weryfikacja

```bash przepis
export COSIGN_PASSWORD=haslo-proby
cosign signing-config create --out bez-rekor.json
cosign generate-key-pair > /dev/null 2>&1 && ls cosign.key cosign.pub
echo "sklep 1.4.0" > sklep-1.4.0.tar
cosign sign-blob --key cosign.key --bundle sklep-1.4.0.bundle --signing-config bez-rekor.json -y sklep-1.4.0.tar 2>&1 | tail -1
cosign verify-blob --key cosign.pub --bundle sklep-1.4.0.bundle --insecure-ignore-tlog=true sklep-1.4.0.tar 2>&1 | tail -1
# oczekiwane: cosign.pub
# oczekiwane: Wrote bundle to file sklep-1.4.0.bundle
# oczekiwane: Verified OK
```

### Wykrycie podmiany pliku

```bash przepis
export COSIGN_PASSWORD=haslo-proby
cosign signing-config create --out bez-rekor.json
cosign generate-key-pair > /dev/null 2>&1
echo "sklep 1.4.0" > wydanie.tar
cosign sign-blob --key cosign.key --bundle wydanie.bundle --signing-config bez-rekor.json -y wydanie.tar > /dev/null 2>&1
echo "wstrzykniety kod" >> wydanie.tar
cosign verify-blob --key cosign.pub --bundle wydanie.bundle --insecure-ignore-tlog=true wydanie.tar > wynik.txt 2>&1 || echo "kod=$?"
grep -o 'invalid signature' wynik.txt
# oczekiwane: kod=1
# oczekiwane: invalid signature
```

### Bundle bez wpisu Rekor wymaga świadomej decyzji przy weryfikacji

```bash przepis
export COSIGN_PASSWORD=haslo-proby
cosign signing-config create --out bez-rekor.json
cosign generate-key-pair > /dev/null 2>&1
echo "raport" > raport.pdf
cosign sign-blob --key cosign.key --bundle raport.bundle --signing-config bez-rekor.json -y raport.pdf > /dev/null 2>&1
python3 -c "import json; print('wpisy Rekor:', len(json.load(open('raport.bundle'))['verificationMaterial'].get('tlogEntries', [])))"
cosign verify-blob --key cosign.pub --bundle raport.bundle raport.pdf 2>&1 | grep -o 'not enough verified log entries' || true
# oczekiwane: wpisy Rekor: 0
# oczekiwane: not enough verified log entries
```

Bez `--insecure-ignore-tlog=true` weryfikacja wymaga wpisu w dzienniku — tak ma być dla wydań
publicznych. Wydania wewnętrzne mogą zamiast Rekor mieć znacznik czasu z własnego TSA.

### Atestacja SBOM do pliku wydania

```bash przepis
export COSIGN_PASSWORD=haslo-proby
cosign signing-config create --out bez-rekor.json
cosign generate-key-pair > /dev/null 2>&1
echo "sklep 1.4.0" > wydanie.tar
echo '{"spdxVersion":"SPDX-2.3","SPDXID":"SPDXRef-DOCUMENT","name":"sklep","packages":[]}' > sbom.spdx.json
cosign attest-blob --predicate sbom.spdx.json --type spdxjson --key cosign.key --bundle sbom.bundle --signing-config bez-rekor.json -y wydanie.tar > /dev/null 2>&1
cosign verify-blob-attestation --key cosign.pub --bundle sbom.bundle --type spdxjson --insecure-ignore-tlog=true wydanie.tar 2>&1 | tail -1
# oczekiwane: Verified OK
```

Prawdziwy SBOM tworzy `syft dir:. -o spdx-json=sbom.spdx.json`.

## Obrazy w rejestrze OCI

```bash przepis-bez-uruchomienia
# powód: wymaga rejestru OCI z prawem zapisu (na serwerze nie działa lokalny rejestr)
cosign sign --key cosign.key --signing-config bez-rekor.json -y rejestr.example.pl/sklep@sha256:4f1c…
cosign verify --key cosign.pub --insecure-ignore-tlog=true rejestr.example.pl/sklep@sha256:4f1c… | jq '.[0].critical.image'
cosign tree rejestr.example.pl/sklep@sha256:4f1c…
```

Podpisuj i weryfikuj **po skrócie** (`@sha256:…`), nie po tagu — tag można przestawić na inny
obraz po podpisaniu. Skrót obrazu z `podman inspect --format '{{.Digest}}'` albo z wyniku `push`.
Logowanie do rejestru: `cosign login` albo dane `podman login` (`~/.docker/config.json`).

```bash przepis-bez-uruchomienia
# powód: podpis bez klucza wymaga tożsamości OIDC (przeglądarka albo token CI) i publikuje wpis w Rekor
cosign sign -y rejestr.example.pl/sklep@sha256:4f1c…
cosign verify --certificate-identity=wdrozenia@danaco.pl --certificate-oidc-issuer=https://accounts.google.com rejestr.example.pl/sklep@sha256:4f1c…
```

```bash przepis-bez-uruchomienia
# powód: wymaga obrazu w rejestrze i klucza projektu
cosign attest --predicate sbom.spdx.json --type spdxjson --key cosign.key -y rejestr.example.pl/sklep@sha256:4f1c…
cosign verify-attestation --key cosign.pub --type spdxjson rejestr.example.pl/sklep@sha256:4f1c…
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| skrót i klucz w publicznym dzienniku | domyślny podpis z Rekor | `--signing-config` bez Rekor dla artefaktów niepublicznych |
| `not enough verified log entries … 0 < 1` | bundle bez wpisu Rekor | `--insecure-ignore-tlog=true` świadomie albo podpis z Rekor |
| `invalid signature when validating ASN.1` | plik zmieniony po podpisie albo inny klucz | odrzuć artefakt |
| pytanie o hasło w skrypcie | brak `COSIGN_PASSWORD` | zmienna z menedżera sekretów |
| podpis „zniknął” po wdrożeniu | weryfikacja po tagu | zawsze `@sha256:` |
| `cosign.key` w repozytorium | klucz prywatny to sekret | `sops`, menedżer sekretów, prawa 0600 |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cosign` · danaco-id-0258 · plik `SKILL.md`
