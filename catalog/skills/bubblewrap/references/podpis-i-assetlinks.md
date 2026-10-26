---
skill: bubblewrap
danaco-id: danaco-id-0933
program: bubblewrap
plik: references/podpis-i-assetlinks.md
temat: "Klucz podpisu aplikacji, Play App Signing, odciski SHA-256 i publikacja assetlinks.json"
---
# Podpis i Digital Asset Links

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy tworzysz klucz podpisu, gdy w aplikacji widać pasek adresu albo gdy
przygotowujesz plik `assetlinks.json` na domenę klienta.

## Klucz podpisu aplikacji

```bash
export HASLO=$(head -c 12 /dev/urandom | od -An -tx1 | tr -d ' \n')
keytool -genkeypair -keystore klucz.keystore -alias klucz -keyalg RSA -keysize 2048 \
  -validity 10000 -storepass:env HASLO -keypass:env HASLO -dname "CN=Firma, O=Firma, C=PL"
```

Hasło zapisz w pliku o prawach 0600 poza repozytorium. Google Play wymaga ważności klucza co najmniej
25 lat (`-validity 10000` to ok. 27 lat). Utrata magazynu kluczy bez Play App Signing uniemożliwia
aktualizację aplikacji.

## Dwa klucze, dwa odciski

Przy Play App Signing Google podpisuje aplikację instalowaną z Play własnym kluczem. W
`assetlinks.json` muszą być odciski obu: klucza przesyłania (Twój magazyn) i klucza podpisywania z
Play Console (Konfiguracja, Integralność aplikacji). Brak drugiego odcisku to najczęstsza przyczyna
paska adresu w aplikacji ze sklepu, mimo że wersja instalowana lokalnie działa poprawnie.

## Odcisk z APK

```bash
$SDK/build-tools/36.0.0/apksigner verify --print-certs app-release-signed.apk | grep SHA-256
```

`apksigner` zwraca skrót bez dwukropków; do `bubblewrap fingerprint add` podaj ciąg par szesnastkowych
oddzielonych dwukropkami (`scripts/kontrola-apk.sh` drukuje oba zapisy).

## Generowanie i publikacja

```bash
bubblewrap fingerprint add AA:BB:… < /dev/null
bubblewrap fingerprint generateAssetLinks --output=assetlinks.json < /dev/null
bubblewrap update --skipVersionUpgrade < /dev/null
```

Plik publikujesz pod `https://DOMENA/.well-known/assetlinks.json`: kod 200, `content-type:
application/json`, bez przekierowań. Kontrola: `curl -sI https://DOMENA/.well-known/assetlinks.json`
oraz test na telefonie (brak paska adresu po instalacji ze sklepu).

## Zawartość pliku

```json
[{"relation": ["delegate_permission/common.handle_all_urls"],
  "target": {"namespace": "android_app", "package_name": "pl.firma.aplikacja",
             "sha256_cert_fingerprints": ["AA:BB:…", "CC:DD:…"]}}]
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bubblewrap` · danaco-id-0933 · plik `references/podpis-i-assetlinks.md`
