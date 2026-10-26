---
skill: dotnet-maui
danaco-id: danaco-id-0937
program: dotnet-maui
plik: references/podpis-i-pakiety.md
temat: "Podpis własnym kluczem, format APK lub AAB, weryfikacja podpisu i przygotowanie do sklepu"
---
# Podpis i pakiety Androida

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy pakiet ma trafić poza własny telefon: do klienta, do testów wewnętrznych lub do
Google Play.

## Co powstaje domyślnie

`dotnet-maui build … -c Release` zapisuje w `bin/Release/net10.0-android/` pliki `*.apk`,
`*-Signed.apk`, `*-Signed.aab` i `*.aab`. Bez właściwości podpisu przyrostek `-Signed` oznacza podpis
kluczem debug, którego sklep nie przyjmie.

## Własny klucz

Klucz tworzysz `keytool` (hasło ze zmiennej, magazyn poza repozytorium):

```bash
keytool -genkeypair -keystore klucz.keystore -alias klucz -keyalg RSA -keysize 2048 -validity 10000 \
  -storepass:env HASLO -keypass:env HASLO -dname "CN=Firma, O=Firma, C=PL"
```

Budowa z podpisem (sprawdzone 10.10.2026, 75 s):

```bash
dotnet-maui build App -f net10.0-android -c Release -nologo -v q \
  -p:AndroidKeyStore=true -p:AndroidSigningKeyStore=$PWD/klucz.keystore \
  -p:AndroidSigningKeyAlias=klucz -p:AndroidSigningKeyPass=env:HASLO -p:AndroidSigningStorePass=env:HASLO
```

Przedrostek `env:` w wartości hasła każe SDK odczytać zmienną środowiskową, więc hasło nie trafia do
historii poleceń ani do listy procesów. Google Play wymaga ważności klucza co najmniej 25 lat.

## APK czy AAB

| Cel | Format | Właściwość |
|---|---|---|
| instalacja na urządzeniu, przekazanie klientowi do testów | APK | `-p:AndroidPackageFormat=apk` |
| wysyłka do Google Play | AAB | `-p:AndroidPackageFormat=aab` |

Szablon w trybie Release domyślnie wypuszcza oba pliki z przyrostkiem `-Signed`; sklep przyjmuje AAB.
Rozmiar nowego szablonu: APK 29 MB, AAB 28,5 MB.

## Weryfikacja

```bash
BT=/danaco-nexus/danaco-programs/code/android/sdk/build-tools/36.0.0
$BT/apksigner verify --print-certs pl.firma.aplikacja-Signed.apk
$BT/aapt2 dump badging pl.firma.aplikacja-Signed.apk | grep '^package'
```

`scripts/buduj-android.sh` robi to automatycznie i drukuje pakiet, wersję, nazwę i skrót certyfikatu.
Skrót SHA-256 certyfikatu służy też do łączenia z domeną (`assetlinks.json`) i do rejestracji
klucza w usługach logowania.

## Sklep

AAB wysyłasz w Play Console albo `fastlane supply`. `ApplicationVersion` musi być większe od wersji
wysłanej wcześniej; `ApplicationId` nie może się zmienić po pierwszej publikacji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dotnet-maui` · danaco-id-0937 · plik `references/podpis-i-pakiety.md`
