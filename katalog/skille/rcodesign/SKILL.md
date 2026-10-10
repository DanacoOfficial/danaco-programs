---
name: rcodesign
description: "rcodesign 0.29.0 (apple-codesign) podpisuje i notaryzuje aplikacje macOS i iOS z Linuksa bez komputera Apple: podpis binarek Mach-O, pakietów .app, .dmg i .pkg, binarki uniwersalne, certyfikaty testowe i CSR, kontrola i porównanie podpisów, wysyłka do notaryzacji i zszycie biletu. Używaj zawsze, gdy trzeba podpisać lub sprawdzić podpis kodu Apple, przygotować CSR dla Apple Developer, zbadać cudzą aplikację .app, pkg lub dmg, albo gdy pada code signing, notarization, hardened runtime, Developer ID. Android podpisuje apksigner, listę iPhone'ów daje idevice_id."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0944
  program: rcodesign
  dziedzina: mobilne
  plik: SKILL.md
  wersja-programu: "0.29.0"
---

# rcodesign

`rcodesign` zastępuje na Linuksie `codesign`, `notarytool` i `stapler`. Samo podpisanie to kilka sekund
pracy; trudność leży w wiedzy, jaki certyfikat i jakie flagi akceptuje Apple, oraz w tym, że wynik
`rcodesign verify` nie jest dowodem zgodności ze standardem Apple. Ten plik podaje te decyzje.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `rcodesign` 0.29.0 → `/danaco-nexus/danaco-programs/bin/rcodesign` |
| znacznik czasu | `sign` łączy się z serwerem czasu Apple (domyślny `--timestamp-url`), więc wymaga sieci |
| pliki wejściowe | binarki Mach-O, pakiety `.app`, `.dmg`, `.pkg`; `.ipa` i `.zip` najpierw `unzip` |
| Mach-O bez Maca | `clang --target=arm64-apple-macos11` i `ld64.lld` (patrz `scripts/probny-macho.sh`) |
| certyfikat Apple i konto | brak; notaryzacja wymaga klucza App Store Connect klienta |

## Jaki certyfikat do jakiego celu

| Cel dystrybucji | Certyfikat | Warunki podpisu |
|---|---|---|
| macOS poza App Store (strona, DMG, PKG) | Developer ID Application (.app, .dmg), Developer ID Installer (.pkg) | hardened runtime (`runtime`), znacznik czasu Apple, wszystkie zagnieżdżone binarki podpisane, bez `get-task-allow`; potem notaryzacja |
| App Store | Apple Distribution + profil | uprawnienia zgodne z profilem; bez notaryzacji |
| testy na własnych urządzeniach | Apple Development + profil | `get-task-allow` dozwolone |
| lokalnie | podpis ad-hoc | binarki arm64 muszą mieć co najmniej ad-hoc, inaczej macOS ich nie uruchomi |

Gatekeeper przepuszcza pobraną aplikację bez ostrzeżeń tylko z Developer ID i notaryzacją. Certyfikat
samopodpisany (`Signed by Apple?: false`) sprawdza łańcuch poleceń, ale nie spełnia wymagań Apple.

## Kolejność pracy

1. `analyze-certificate` na certyfikacie: profil (`DeveloperIdApplication`), Team ID i data ważności muszą pasować do celu.
2. `sign` z `--code-signature-flags runtime` na kopii artefaktu (podpis zastępuje istniejący w miejscu).
3. `print-signature-info` oraz `scripts/sprawdz-bundle.sh` dla pakietów `.app`.
4. Notaryzacja (`references/notaryzacja.md`) tylko z kluczem klienta; bez niego raportuj „podpisano, notaryzacja wymaga klucza”.

## Przepisy

### Wersja

```bash przepis
rcodesign --version
# oczekiwane: apple-codesign 0.29.0
```

### Podpis binarki certyfikatem testowym i kontrola

```bash przepis
bash "$SKILL_DIR/scripts/probny-macho.sh" aplikacja arm64
rcodesign generate-self-signed-certificate --person-name "Danaco Test" --algorithm ecdsa \
  --team-id DANACO01 --profile developer-id-application --pem-filename cert > /dev/null 2>&1
rcodesign analyze-certificate --pem-source cert.crt | grep -E 'Team ID|Guessed Certificate Profile'
rcodesign sign --pem-source cert.crt --pem-source cert.key --code-signature-flags runtime \
  --binary-identifier pl.danaco.czesc aplikacja > /dev/null 2>&1
rcodesign verify aplikacja 2>&1 | grep -o 'no problems detected'
rcodesign print-signature-info aplikacja | grep -E 'identifier: pl.danaco.czesc|CodeSignatureFlags\(RUNTIME\)'
# oczekiwane: Team ID:                     DANACO01
# oczekiwane: DeveloperIdApplication
# oczekiwane: no problems detected
# oczekiwane: identifier: pl.danaco.czesc
# oczekiwane: CodeSignatureFlags(RUNTIME)
```

### Pakiet .app z kontrolą Info.plist

```bash przepis
bash "$SKILL_DIR/scripts/probny-macho.sh" aplikacja arm64
rcodesign generate-self-signed-certificate --person-name "Danaco Test" --algorithm ecdsa \
  --team-id DANACO01 --profile developer-id-application --pem-filename cert > /dev/null 2>&1
mkdir -p Apka.app/Contents/MacOS
cp aplikacja Apka.app/Contents/MacOS/Apka
cat > Apka.app/Contents/Info.plist <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleExecutable</key><string>Apka</string>
<key>CFBundleIdentifier</key><string>pl.danaco.apka</string>
<key>CFBundleName</key><string>Apka</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleVersion</key><string>1</string>
</dict></plist>
EOF
rcodesign sign --pem-source cert.crt --pem-source cert.key --code-signature-flags runtime Apka.app > /dev/null 2>&1
bash "$SKILL_DIR/scripts/sprawdz-bundle.sh" Apka.app | grep -E '^OK'
printf '<!-- zmiana -->' >> Apka.app/Contents/Info.plist
bash "$SKILL_DIR/scripts/sprawdz-bundle.sh" Apka.app | grep -o 'Info.plist zmieniony po podpisaniu' || true
# oczekiwane: OK    Info.plist zgodny z podpisem
# oczekiwane: Info.plist zmieniony po podpisaniu
```

`rcodesign verify` przyjmuje tylko Mach-O i nie widzi zmiany `Info.plist`; dlatego pakiety kontroluje skrypt paczki.

### Binarka uniwersalna arm64 i x86_64

```bash przepis
bash "$SKILL_DIR/scripts/probny-macho.sh" a-arm64 arm64
bash "$SKILL_DIR/scripts/probny-macho.sh" a-amd64 x86_64
rcodesign macho-universal-create -o uni a-arm64 a-amd64 > /dev/null 2>&1
file uni | grep -o 'universal binary with 2 architectures'
# oczekiwane: universal binary with 2 architectures
```

### Notaryzacja odrzuca niewłaściwy certyfikat jeszcze przed wysłaniem

```bash przepis
bash "$SKILL_DIR/scripts/probny-macho.sh" aplikacja arm64
rcodesign generate-self-signed-certificate --person-name "Danaco Test" --algorithm ecdsa \
  --team-id DANACO01 --profile developer-id-application --pem-filename cert > /dev/null 2>&1
rcodesign sign --for-notarization aplikacja 2>&1 | head -1 || true
rcodesign sign --for-notarization --pem-source cert.crt --pem-source cert.key aplikacja 2>&1 | grep -o 'issued by Apple' | head -1 || true
# oczekiwane: --for-notarization requires use of a Developer ID signing certificate
# oczekiwane: issued by Apple
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `verify` OK, a Apple odrzuca | `verify` jest uproszczony (program sam to ostrzega) | traktuj brak OK jako sygnał błędu, nie OK jako dowód |
| `verify command only works on Mach-O binaries` | podano pakiet | `scripts/sprawdz-bundle.sh` |
| zmiana `Info.plist` niewykryta | `verify` nie sprawdza slotu Info | `scripts/sprawdz-bundle.sh` |
| `Invalid magic number`, `not of a recognized type` | plik to nie Mach-O (np. `.ipa`) | `file plik`, rozpakuj |
| notaryzacja: brak hardened runtime | podpis bez `runtime` | `--code-signature-flags runtime` lub `--for-notarization` |
| notaryzacja: brak znacznika czasu | `--timestamp-url none` albo brak sieci | domyślny serwer Apple |
| aplikacja arm64 „uszkodzona” na Macu | brak jakiegokolwiek podpisu | co najmniej ad-hoc: `rcodesign sign plik` |
| `keychain-*` nie działa | polecenia dla macOS | certyfikaty jako PEM lub P12 |
| hasło P12 widoczne w procesach | `--p12-password` w wierszu | `--p12-password-file` z prawami 0600 |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/certyfikaty-i-profile.md` | CSR, PEM i P12, profile certyfikatów, uprawnienia (entitlements), tożsamość podpisu |
| `references/bundle-i-audyt.md` | podpis pakietów, aplikacji Electron i Tauri, audyt cudzej aplikacji, struktura podpisu |
| `references/notaryzacja.md` | `--for-notarization`, klucz App Store Connect, wysyłka, zszycie biletu, log odrzucenia |
| `scripts/sprawdz-bundle.sh` | kontrola pakietu `.app`: każdy Mach-O, `Info.plist`, `CodeResources`, flagi, Team ID |
| `scripts/probny-macho.sh` | próbny Mach-O z clang i lld bez komputera Apple (arm64 lub x86_64) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rcodesign` · danaco-id-0944 · plik `SKILL.md`
