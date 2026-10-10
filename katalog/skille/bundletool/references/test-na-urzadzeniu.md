---
skill: bundletool
danaco-id: danaco-id-0934
program: bundletool
plik: references/test-na-urzadzeniu.md
temat: "Instalacja z AAB na telefonie lub emulatorze: specyfikacja urządzenia, build-apks dla urządzenia, install-apks"
---
# Test na urządzeniu

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy AAB trzeba zainstalować tak, jak zrobi to Google Play: z wariantami dopasowanymi do
konkretnego telefonu. Na tym serwerze nie ma telefonu ani emulatora (`adb devices` zwraca pustą listę), więc
składnia pochodzi z `bundletool help` i nie była wykonana na sprzęcie.

## Kolejność

```bash
adb devices                                                   # niepusta lista jest warunkiem wstępnym
bundletool get-device-spec --output=urzadzenie.json           # specyfikacja podłączonego urządzenia
bundletool build-apks --bundle=app.aab --output=app.apks --overwrite \
  --connected-device --ks=klucz.keystore --ks-key-alias=klucz --ks-pass=file:haslo.txt --key-pass=file:haslo.txt
bundletool install-apks --apks=app.apks                       # instalacja dopasowanych wariantów
```

- `--connected-device` albo `--device-spec=urzadzenie.json` zawęża zestaw do wariantów jednego urządzenia.
- `bundletool extract-apks --apks=app.apks --output-dir=wyniki --device-spec=urzadzenie.json` wyciąga pliki APK dla urządzenia bez instalacji.
- `--local-testing` buduje zestaw do testów lokalnych funkcji instalowanych na żądanie.

## Gdy telefonu nie ma

Zbuduj uniwersalny APK (`scripts/aab-na-apk.sh`) i przekaż go osobie z urządzeniem; instaluje go
`adb install -r app.apk`. Emulator Androida wymaga KVM, którego ten serwer nie udostępnia.

## Błędy instalacji

| Komunikat | Znaczenie |
|---|---|
| `INSTALL_FAILED_UPDATE_INCOMPATIBLE` | inny klucz niż zainstalowana wersja; odinstaluj lub podpisz tym samym kluczem |
| `INSTALL_FAILED_VERSION_DOWNGRADE` | niższy `versionCode` niż zainstalowany |
| `INSTALL_PARSE_FAILED_NO_CERTIFICATES` | zestaw APK niepodpisany (brak `--ks`) |
| `INSTALL_FAILED_NO_MATCHING_ABIS` | brak bibliotek dla architektury urządzenia |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bundletool` · danaco-id-0934 · plik `references/test-na-urzadzeniu.md`
