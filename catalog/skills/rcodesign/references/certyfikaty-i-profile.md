---
skill: rcodesign
danaco-id: danaco-id-0944
program: rcodesign
plik: references/certyfikaty-i-profile.md
temat: "Certyfikaty do podpisu Apple: CSR, PEM i P12, profile, uprawnienia i tożsamość podpisu"
---
# Certyfikaty i profile

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy przygotowujesz certyfikat do podpisu (własny testowy lub klienta), tworzysz żądanie CSR
albo ustalasz uprawnienia aplikacji.

## Certyfikat testowy

```bash
rcodesign generate-self-signed-certificate --person-name "Danaco Test" --algorithm ecdsa \
  --team-id DANACO01 --profile developer-id-application --pem-filename cert
rcodesign analyze-certificate --pem-source cert.crt
```

Powstają `cert.crt` i `cert.key`. Raport `analyze-certificate` pokazuje `Subject CN`, `Team ID`, `Guessed Certificate
Profile` i `Signed by Apple?`. Certyfikat samopodpisany ma `false` i służy tylko do prób łańcucha poleceń.
Dostępne profile (`--profile`): `apple-development` (domyślny), `apple-distribution`, `mac-installer-distribution`,
`developer-id-application` i `developer-id-installer`.

## Żądanie CSR dla prawdziwego certyfikatu

```bash
rcodesign generate-certificate-signing-request --pem-source klucz.pem --csr-pem-file zadanie.csr
```

Klient wgrywa `zadanie.csr` w developer.apple.com (Certificates), pobiera certyfikat `.cer` i łączy go z kluczem
prywatnym, który nigdy nie opuszcza jego zasobów. Dokończenie podpisu wymaga tego klucza.

## PEM i P12

| Format | Kiedy | Opcje `sign` |
|---|---|---|
| PEM (`.crt` + `.key`) | automatyzacja, klucz bez hasła | `--pem-source cert.crt --pem-source cert.key` |
| PKCS#12 (`.p12`) | jeden plik chroniony hasłem, eksport z Keychain | `--p12-file c.p12 --p12-password-file haslo.txt` |

Hasło podawaj plikiem (`--p12-password-file`, prawa 0600), nie `--p12-password`: hasło w wierszu polecenia widać na
liście procesów. Certyfikat testowy w P12: `generate-self-signed-certificate --p12-file c.p12 --p12-password-file haslo.txt`.

## Uprawnienia (entitlements)

Plik plist przekazujesz `--entitlements-xml-file`. Zasada: tylko te uprawnienia, których aplikacja potrzebuje, bo
każde dodatkowe Apple bada przy notaryzacji.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>com.apple.security.network.client</key><true/>
</dict></plist>
```

| Klucz | Zastosowanie |
|---|---|
| `com.apple.security.cs.allow-jit` | Electron, silniki JavaScript z JIT |
| `com.apple.security.cs.allow-unsigned-executable-memory` | Electron |
| `com.apple.security.network.client` | połączenia wychodzące w aplikacji z piaskownicą |
| `com.apple.security.get-task-allow` | tylko kompilacje deweloperskie, nigdy w dystrybucji |

## Flagi podpisu

`--code-signature-flags runtime` włącza hardened runtime (wymagane do notaryzacji). `--binary-identifier` ustawia
identyfikator pojedynczej binarki, a dla pakietu identyfikator pochodzi z `CFBundleIdentifier`.
`--team-name`, `--timestamp-url` (domyślnie serwer Apple) i `--exclude` zawężają podpis; `--shallow` podpisuje tylko
główny plik pakietu, bez zagnieżdżonych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rcodesign` · danaco-id-0944 · plik `references/certyfikaty-i-profile.md`
