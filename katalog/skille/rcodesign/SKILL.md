---
name: rcodesign
description: "Podpisywanie i notaryzacja aplikacji macOS/iOS z poziomu Linuksa (`rcodesign`, apple-codesign 0.29.0) — bez potrzeby posiadania Maca. Generowanie certyfikatów testowych i żądań podpisania (CSR), podpisywanie binarek Mach-O/bundle/.dmg/.pkg, weryfikacja i porównywanie podpisów, inspekcja struktury Mach-O, przesyłanie do notaryzacji Apple (wymaga konta Apple Developer). Sięgaj po ten skill, gdy zadanie klienta dotyczy przygotowania/weryfikacji podpisu kodu dla aplikacji macOS/iOS, gdy pada „code signing\", „notarization\", „CSR dla Apple\", „certyfikat Apple Developer\", albo gdy trzeba zbadać podpis cudzej aplikacji `.app`/`.pkg`/`.dmg` bez dostępu do macOS."
license: >
  apple-codesign (`rcodesign`) — Mozilla Public License 2.0 (MPL-2.0). Licencja typu "weak copyleft"
  na poziomie pliku — pozwala łączyć z kodem zamkniętym, modyfikacje PLIKÓW samej biblioteki wymagają
  udostępnienia zmian, nie dotyczy to jednak aplikacji klienta PODPISYWANYCH tym narzędziem (te nie są
  „dziełem pochodnym" w rozumieniu MPL). Certyfikaty i klucze Apple Developer, z którymi program
  współpracuje, podlegają osobno warunkom umowy Apple Developer Program.
---

# rcodesign — podpis kodu Apple i notaryzacja z Linuksa

`rcodesign` (apple-codesign 0.29.0, MPL-2.0) zastępuje na Linuksie `codesign`, `notarytool` i
`stapler`. Sprawdzone 02.10.2026 na danaco-nexus na prawdziwych binarkach Mach-O zbudowanych
krzyżowo przez Go (`GOOS=darwin GOARCH=arm64|amd64 go build`, 2,5 MB, 7 s) i bundlu `.app`.

## 1. Wiedza: co Apple sprawdza i jaki certyfikat do czego

| Cel dystrybucji | Certyfikat | Wymagania podpisu | Dalej |
|---|---|---|---|
| macOS poza App Store (strona, DMG, PKG) | **Developer ID Application** (pliki .app, .dmg), **Developer ID Installer** (.pkg) | hardened runtime (`runtime`), bezpieczny znacznik czasu Apple, wszystkie zagnieżdżone binarki podpisane, bez uprawnienia `get-task-allow` | notaryzacja + zszycie biletu (`staple`) |
| Mac App Store / App Store iOS | Apple Distribution + profil (provisioning profile) | uprawnienia zgodne z profilem | wysyłka przez App Store Connect, bez notaryzacji |
| testy na własnych urządzeniach | Apple Development + profil deweloperski | `get-task-allow` dozwolone | — |
| lokalnie, bez dystrybucji | podpis ad-hoc (bez certyfikatu) | binarki arm64 **muszą** mieć co najmniej ad-hoc, inaczej macOS ich nie uruchomi | — |

Gatekeeper na macOS uruchomi pobraną aplikację bez ostrzeżeń tylko wtedy, gdy jest podpisana
certyfikatem Developer ID **i** notaryzowana. Certyfikat samopodpisany (`Signed by Apple?: false`)
nadaje się wyłącznie do ćwiczenia łańcucha poleceń. Notaryzacja wymaga konta Apple Developer
(99 USD/rok) i klucza App Store Connect API (Issuer ID, Key ID, plik `AuthKey_<ID>.p8`) — agent go
nie ma; bez klucza zadanie kończy się na podpisie.

**Struktura podpisu Mach-O** (widoczna w `print-signature-info`): CodeDirectory (skróty stron kodu
i „slotów specjalnych”: Info (1) = skrót Info.plist, Resources (3) = skrót `CodeResources`,
Entitlements (5/7)), RequirementSet (wymaganie „designated”: identyfikator + kotwica certyfikatu),
CMS Signature (podpis, Team ID, znacznik czasu). Flagi: `ADHOC`, `LINKER_SIGNED` (podpis linkera —
sprawdzone: Go sam podpisuje binarki arm64 ad-hoc, amd64 zostawia bez podpisu), `RUNTIME`
(hardened runtime).

## 2. Przepisy

### Przepis 1 — podpis binarki i kontrola

```bash
rcodesign generate-self-signed-certificate --person-name "Danaco Test" --algorithm ecdsa \
  --team-id DANACO01 --profile developer-id-application --pem-filename cert   # tylko do prób
rcodesign analyze-certificate --pem-source cert.crt     # Subject CN, Team ID, Guessed Certificate Profile, Signed by Apple?
rcodesign sign --pem-source cert.crt --pem-source cert.key \
  --code-signature-flags runtime --binary-identifier pl.danaco.czesc aplikacja
rcodesign print-signature-info aplikacja | grep -E 'flags: Code|identifier:|apple_team_id|signing_time'
rcodesign verify aplikacja; echo $?                     # 0 = „no problems detected!”
```
Sprawdzone: podpis 0,25 s; wynik ma sloty CodeDirectory, RequirementSet, CMS, flagę `RUNTIME`,
identyfikator `pl.danaco.czesc` i **znacznik czasu z serwera Apple** (`time_stamp_token: apple_team_id:
Apple Certification Authority` — domyślny `--timestamp-url` działa przez sieć serwera).
Podpis zastępuje istniejący (ad-hoc linkera) w miejscu — pracuj na kopii.

Przed podpisem realnym certyfikatem zawsze `analyze-certificate`: profil musi pasować do celu z
tabeli (np. `DeveloperIdApplication`), Team ID — do konta klienta, data ważności — przyszła.

### Przepis 2 — bundle .app z uprawnieniami

```bash
rcodesign sign --pem-source cert.crt --pem-source cert.key --code-signature-flags runtime \
  --entitlements-xml-file uprawnienia.plist Aplikacja.app
/danaco-nexus/danaco-programs/katalog/skille/rcodesign/references/sprawdz_bundle.sh Aplikacja.app; echo $?
```
`sign` na katalogu podpisuje zagnieżdżone binarki od środka, potem główną, i tworzy
`Contents/_CodeSignature/CodeResources` (skróty zasobów). Sprawdzone 0,43 s dla bundla z binarką
uniwersalną.

**`rcodesign verify` przyjmuje tylko Mach-O** (na bundlu: `verify command only works on Mach-O
binaries`) i **nie sprawdza Info.plist** — po dopisaniu komentarza do Info.plist `verify` na
binarce dalej mówi „no problems detected!”. Dlatego `references/sprawdz_bundle.sh`: weryfikuje
każdą binarkę w bundlu, porównuje skrót Info.plist ze slotem „Info (1)”, sprawdza `CodeResources`
i wypisuje flagi, identyfikator, Team ID, czas podpisu. Sprawdzone: podpisany bundle → kod 0;
po zmianie Info.plist → `BLAD: Info.plist zmieniony po podpisaniu`, kod 1.

Uprawnienia (entitlements) — tylko te, których aplikacja potrzebuje; każde dodatkowe Apple bada przy
notaryzacji/recenzji. Typowe dla aplikacji Electron/Tauri z hardened runtime:
`com.apple.security.cs.allow-jit`, `…allow-unsigned-executable-memory` (Electron),
`com.apple.security.network.client`. Nigdy `com.apple.security.get-task-allow` w wersji do
dystrybucji.

### Przepis 3 — binarka uniwersalna (arm64 + x86_64)

```bash
rcodesign macho-universal-create -o aplikacja aplikacja-arm64 aplikacja-amd64
rcodesign sign --pem-source cert.crt --pem-source cert.key --code-signature-flags runtime aplikacja
```
Sprawdzone: `file` → `Mach-O universal binary with 2 architectures`, podpis obejmuje oba plastry,
`verify` — bez problemów.

### Przepis 4 — wykrycie zmiany po podpisie

```bash
rcodesign verify zmieniona; echo $?
# code digest mismatch for entry 1; recorded digest d17e…, actual 9560…  → kod 1
rcodesign diff-signatures przed after      # porównanie dwóch podpisów (identyfikator, sloty, CMS)
```
Sprawdzone: zmiana 1 bajtu w kodzie → `code digest mismatch`, kod 1. Binarka bez podpisu (Go amd64)
też daje kod 1. Program sam ostrzega: „the verify command is known to be buggy… we highly recommend
using Apple's tooling” — `verify` OK nie jest dowodem, że Apple zaakceptuje podpis; brak OK jest
pewnym sygnałem problemu.

### Przepis 5 — przygotowanie do notaryzacji i notaryzacja (z kluczem klienta)

```bash
rcodesign sign --for-notarization --p12-file "$P12" --p12-password-file "$HASLO_PLIK" \
  --entitlements-xml-file uprawnienia.plist Aplikacja.app
rcodesign encode-app-store-connect-api-key -o "$TMPDIR/asc.json" "$ISSUER_ID" "$KEY_ID" "$KLUCZ_P8"
rcodesign notary-submit --api-key-file "$TMPDIR/asc.json" --staple Aplikacja.dmg   # wysyła, czeka, zszywa bilet (--api-key-path to alias)
rcodesign notary-log --api-key-file "$TMPDIR/asc.json" ID_ZGLOSZENIA               # przy odrzuceniu — powody
```
`--for-notarization` sprawdza wymagania przed podpisem. Sprawdzone komunikaty:
- bez certyfikatu: `--for-notarization requires use of a Developer ID signing certificate`;
- certyfikat samopodpisany: `requires use of an Apple-issued signing certificate; current certificate is not signed by Apple`;
- certyfikat Apple Development: `hint: use a Developer ID Application, Developer ID Installer, or Developer ID Kernel certificate`.

Klucze: plik `.p8` i hasło P12 tylko ze ścieżek wskazanych przez klienta, nigdy w poleceniu ani w
odpowiedzi; plik `asc.json` usuń po pracy. Bez klucza — raportuj: „podpisano; notaryzacja wymaga
klucza App Store Connect klienta” (krok niewykonany, nie „błąd”).

### Przepis 6 — CSR dla prawdziwego certyfikatu

```bash
rcodesign generate-certificate-signing-request --pem-source klucz.pem --csr-pem-file zadanie.csr
```
Klient wgrywa `zadanie.csr` w developer.apple.com → Certificates i pobiera certyfikat `.cer`;
klucz prywatny zostaje u klienta (lub w `/etc/danaco/klucze`). Certyfikat i klucz w PKCS#12 —
`references/p12-i-narzedzia-dodatkowe.md`.

## 3. Ocena cudzej aplikacji (audyt podpisu)

```bash
rcodesign print-signature-info Aplikacja.app/Contents/MacOS/Aplikacja > podpis.yaml
rcodesign extract cms-info Aplikacja.app/Contents/MacOS/Aplikacja      # łańcuch certyfikatów, czas
rcodesign extract requirements Aplikacja.app/Contents/MacOS/Aplikacja
/danaco-nexus/danaco-programs/katalog/skille/rcodesign/references/sprawdz_bundle.sh Aplikacja.app
```
Na co patrzeć: `flags` zawiera `RUNTIME` (bez tego notaryzacja niemożliwa); Team ID zgodny z
deklarowanym wydawcą; znacznik czasu obecny (bez niego podpis wygasa razem z certyfikatem);
`ADHOC` w aplikacji „do dystrybucji” = niepodpisana w praktyce; wszystkie binarki w bundlu
(frameworki, helpery Electron) podpisane tym samym Team ID. `.ipa` i `.zip` najpierw rozpakuj
(`unzip`), `.dmg` — `7z x`.

## 4. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `specified path is not of a recognized type` | plik nie jest Mach-O/bundle/DMG/PKG (np. `.ipa` = ZIP) | rozpakuj, podpisuj `.app` |
| `Invalid magic number` | to nie Mach-O | `file plik` |
| `verify command only works on Mach-O binaries` | podano bundle | `sprawdz_bundle.sh` |
| zmiana Info.plist niewykryta | `verify` nie sprawdza slotu Info | `sprawdz_bundle.sh` |
| notaryzacja: „The executable does not have the hardened runtime enabled” | brak `--code-signature-flags runtime` | podpisz ponownie z `runtime` lub `--for-notarization` |
| notaryzacja: „The signature does not include a secure timestamp” | `--timestamp-url none` albo brak sieci przy podpisie | podpis z domyślnym serwerem Apple |
| aplikacja arm64 „uszkodzona” na Macu | brak jakiegokolwiek podpisu | co najmniej ad-hoc (`rcodesign sign plik`) |
| `macOS Keychain integration supported on macOS` | `keychain-*` na Linuksie | certyfikaty jako pliki PEM/P12 |

## 5. Łączenie z innymi programami

- `go`, `zig`, `cargo` — budowa binarek Mach-O krzyżowo (np. do testów łańcucha podpisu);
  `tauri`, `flutter`, `electron` — bundle aplikacji, które podpisuje się na końcu.
- `openssl x509 -in cert.crt -text -noout` — niezależny odczyt certyfikatu.
- `apksigner`, `jarsigner` — podpis Androida i Javy; `osslsigncode` — Authenticode (Windows).
- `7z`, `unzip` — rozpakowanie `.dmg`, `.ipa`, `.zip` do audytu.

Licencja: MPL-2.0 (dotyczy kodu `rcodesign`, nie podpisywanych aplikacji). Certyfikaty i
notaryzacja — warunki Apple Developer Program.
