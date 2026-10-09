---
name: bubblewrap
description: "Bubblewrap CLI 1.25 (Google) – PWA jako aplikacja Android w Trusted Web Activity: projekt Gradle z twa-manifest.json, podpisany APK i pakiet AAB do Google Play, plik Digital Asset Links (assetlinks.json), wszystko bez interakcji (update --skipVersionUpgrade + build z hasłami w zmiennych). Sięgaj po ten skill przy „zrób z tej strony/PWA aplikację na Sklep Play”, „TWA”, „assetlinks.json”, „pasek adresu w aplikacji TWA nie znika”, „nowa wersja aplikacji TWA”. Sprawdzone 01.10.2026: pełny cykl na serwerze w 78 s (kolejne budowy 24 s)."
license: Apache License 2.0 (Bubblewrap CLI, `@bubblewrap/cli`) — bez ograniczeń użycia komercyjnego.
---

# bubblewrap — PWA jako aplikacja Android (Trusted Web Activity)

## 1. Jak działa TWA i kiedy ma sens

Trusted Web Activity otwiera stronę w Chrome na telefonie **na pełnym ekranie, bez paska adresu**,
wewnątrz zwykłej aplikacji ze Sklepu Play. Aplikacja jest cienką skorupą (ok. 0,9 MB APK), cała
treść i logika zostaje na stronie. Warunki, od których zależy wynik:

1. **Strona to działająca PWA na HTTPS**: `manifest.json` (nazwa, `start_url`, `display: standalone`,
   ikony 512 px, w tym maskowalna), service worker z obsługą trybu offline, szybkie ładowanie.
2. **Digital Asset Links**: domena publikuje `https://DOMENA/.well-known/assetlinks.json` z nazwą
   pakietu i odciskiem SHA-256 certyfikatu, którym **podpisana jest aplikacja instalowana z Play**.
   Bez zgodnego pliku TWA działa, ale z paskiem adresu (tryb Custom Tab) – to najczęstsza reklamacja.
3. **Klucz podpisu**: przy Play App Signing Google ponownie podpisuje aplikację **swoim** kluczem.
   W `assetlinks.json` muszą być odciski **obu** kluczy: wydania/przesyłania (Twój keystore) i
   klucza podpisywania aplikacji z Play Console (Konfiguracja → Integralność aplikacji).

| Potrzeba | Wybór |
|---|---|
| klient ma PWA i chce obecności w Sklepie Play | **bubblewrap** |
| natywne API (Bluetooth, NFC, tło, kamera niskopoziomowo) | `flutter` lub natywny Kotlin |
| aplikacja desktopowa z tej samej strony | `tauri` |
| strona nie jest jeszcze PWA | najpierw manifest + service worker w projekcie web |

## 2. Uruchamianie na serwerze

- `bubblewrap` 1.25.0 → `/danaco-nexus/danaco-programs/web/bubblewrap-cli/srodowisko` (pakiet npm
  `@bubblewrap/cli`), z własnym JDK 17 i nakładką Android SDK ustawianymi w nakładce polecenia. Nie
  nadpisuj `JAVA_HOME` globalnym JDK 21 – Gradle tej wersji go odrzuca.
- `bubblewrap doctor` → `Your jdkpath and androidSdkPath are valid.` (0,2 s) – pierwszy krok.
- Skąd czyta, dokąd pisze (nakładka z pomocnikiem `bin/.zapis-konta.sh`, sprawdzone 02.10.2026 `sh -x`
  jako `admin` i `agent`): JDK 17 i SDK z katalogu programu (tylko odczyt); `GRADLE_USER_HOME` →
  `/danaco-nexus/danaco-cache/konta/<konto>/gradle` (prywatny, nie wspólny `/danaco-nexus/danaco-cache/gradle`); konfiguracja
  `HOME=$DANACO_KONTO/bubblewrap/.bubblewrap`, `ANDROID_USER_HOME=$DANACO_KONTO/android`. W piaskownicy
  Nexusa `DANACO_KONTO` wskazuje katalog zadania. Projekt TWA i wyniki — w katalogu bieżącym.
- `build` to Gradle – ciężki proces: `nice -n 19 ionice -c3 timeout 1500`, jeden naraz.
- **Uwaga na `--help` po podkomendzie**: `bubblewrap doctor --help`, `update --help`, `build --help`
  nie pokazują pomocy, tylko **wykonują** operację. Pomoc: samo `bubblewrap --help`, opcje podkomend
  w sekcji 3.

## 3. Podkomendy i opcje, które naprawdę są potrzebne

| Polecenie | Działanie |
|---|---|
| `init --manifest=URL` | kreator interaktywny (wymaga terminala) – **nie jest potrzebny**, patrz przepis 2 |
| `update --skipVersionUpgrade` | generuje/odświeża projekt z `twa-manifest.json` **bez pytań**, zapisuje `manifest-checksum.txt` |
| `update --appVersionName 1.1.0` | podnosi `appVersionCode` o 1 i ustawia nazwę wersji, bez pytań |
| `build --skipPwaValidation` | Gradle → `app-release-signed.apk` + `app-release-bundle.aab`; hasła z `BUBBLEWRAP_KEYSTORE_PASSWORD`, `BUBBLEWRAP_KEY_PASSWORD` |
| `build --skipSigning` | budowa bez podpisu (np. podpis w osobnym kroku CI) |
| `fingerprint add <SHA-256>` | dopisuje odcisk do `twa-manifest.json` i od razu zapisuje `assetlinks.json` |
| `fingerprint generateAssetLinks --output=assetlinks.json` | sam plik Digital Asset Links |
| `validate --url=https://…` | ocena PWA przez **zdalne API PageSpeed** Google (sieć, limity) |
| `install` | `adb install` zbudowanego APK na urządzenie |

`update` za każdym razem **pobiera ikony z `iconUrl`/`maskableIconUrl`** – strona musi być
osiągalna. Sprawdzone: przy wyłączonym serwerze `update --appVersionName 1.1.0` wypisał `Upgraded app
version to versionName: 1.1.0 and versionCode: 2`, po czym `ERROR connect ECONNREFUSED` i kod 1 (wersja
w pliku nie została zapisana); z działającą stroną – `1.1.0`, `versionCode 2` w `app/build.gradle`.

`build` porównuje SHA-1 pliku `twa-manifest.json` z `manifest-checksum.txt`; gdy się różnią
(edycja ręczna, `fingerprint add`), pyta o aktualizację projektu. Dlatego po każdej zmianie manifestu
uruchom `update --skipVersionUpgrade` przed `build`.

## 4. `twa-manifest.json` – pola, które decydują o jakości

Pełny wzór (sprawdzony): `references/twa-manifest-wzor.json`.

| Pole | Znaczenie, decyzja |
|---|---|
| `packageId` | `pl.firma.aplikacja` – po publikacji **nie da się zmienić** |
| `host`, `startUrl`, `fullScopeUrl` | domena PWA i zakres; linki spoza zakresu otworzą się w karcie przeglądarki |
| `name`, `launcherName` | pełna nazwa / nazwa pod ikoną (do ok. 12 znaków, inaczej ucięta) |
| `themeColor`, `navigationColor`, `backgroundColor` (+ `…Dark`) | kolory marki: pasek systemowy, ekran startowy |
| `iconUrl`, `maskableIconUrl` | PNG ≥ 512×512; maskowalna z marginesem bezpieczeństwa (logo w środkowych 80%) |
| `appVersion` | **nazwa wersji** (`1.0.0`). Uwaga: pole nazywa się `appVersion`; `appVersionName` w pliku jest ignorowane przy wczytaniu – sprawdzone: z samym `appVersionName` APK miał `versionName=''` |
| `appVersionCode` | liczba rosnąca przy każdym wydaniu do Play |
| `signingKey.path`, `signingKey.alias` | keystore wydania (bezwzględna ścieżka) |
| `fallbackType` | `customtabs` (zalecane) albo `webview`, gdy na telefonie nie ma przeglądarki obsługującej TWA |
| `minSdkVersion` | 23 = Android 6; niżej nie schodź |
| `enableNotifications` | `true` tylko gdy PWA używa powiadomień (dochodzi uprawnienie) |
| `fingerprints` | odciski SHA-256 do `assetlinks.json` (dopisuje `fingerprint add`) |

## 5. Przepisy

### Przepis 1. Klucz wydania (raz na aplikację, przechowywany jak sekret)
```bash
umask 077; openssl rand -hex 16 > haslo.txt      # hasło w pliku 600, nigdy na ekran
HASLO=$(<haslo.txt)
keytool -genkeypair -keystore klucz-wydania.keystore -alias wydanie -keyalg RSA -keysize 2048 \
  -validity 10000 -storepass "$HASLO" -keypass "$HASLO" -dname "CN=Firma, O=Firma, C=PL"
```
Utrata keystore = brak możliwości aktualizacji aplikacji (chyba że Play App Signing z kluczem
przesyłania). Keystore i hasło trzymaj poza repozytorium.

### Przepis 2. Od manifestu do APK/AAB bez żadnych pytań
```bash
mkdir projekt && cd projekt
cp …/references/twa-manifest-wzor.json twa-manifest.json      # uzupełnij pola z sekcji 4
bubblewrap update --skipVersionUpgrade < /dev/null
export BUBBLEWRAP_KEYSTORE_PASSWORD="$(<../haslo.txt)" BUBBLEWRAP_KEY_PASSWORD="$(<../haslo.txt)"
nice -n 19 ionice -c3 timeout 1500 bubblewrap build --skipPwaValidation < /dev/null
```
Sprawdzone 01.10.2026 (PWA testowa na `127.0.0.1:13020`, klucz testowy): `update` 1,4 s
(`Project updated successfully`, `manifest-checksum.txt` = SHA-1 manifestu), `build` **78,5 s** za
pierwszym razem, **24,1 s** kolejny raz (Gradle w pamięci konta; pomiar 01.10.2026 przy wspólnym `/danaco-nexus/danaco-cache/gradle`, przed zmianą), RSS 0,17 GB;
`app-release-signed.apk` 0,92 MB, `app-release-bundle.aab` 1,04 MB, kod 0.
`< /dev/null` gwarantuje, że ewentualne pytanie zakończy proces zamiast go zawiesić. Nie podawaj
odpowiedzi przez `yes |` – kreator wpada w pętlę przy 100% CPU.

### Przepis 3. Kontrola zbudowanej aplikacji
```bash
BT=/danaco-nexus/danaco-programs/kod/android/sdk/build-tools/36.0.0
$BT/apksigner verify --print-certs app-release-signed.apk | grep -E 'DN|SHA-256'
$BT/aapt2 dump badging app-release-signed.apk | grep -E "^package|targetSdkVersion|application-label"
```
Sprawdzone: `CN=Danaco Test, O=Danaco, C=PL`, odcisk SHA-256, `package: name='pl.danaco.demo.twa'
versionCode='1' versionName='1.0.0'`, `targetSdkVersion:'36'`, `application-label:'Danaco Demo PWA'`.
Kryteria: nazwa pakietu i wersja zgodne z planem wydania, `targetSdkVersion` zgodny z bieżącym
wymogiem Google Play (sprawdź aktualny próg w Play Console), certyfikat właściwego klucza.

### Przepis 4. Digital Asset Links
```bash
bubblewrap fingerprint add 68:65:E8:43:…:CC:DD:C2 < /dev/null         # odcisk z apksigner (z dwukropkami)
bubblewrap fingerprint add AA:BB:…                                    # odcisk klucza Play App Signing
bubblewrap fingerprint generateAssetLinks --output=assetlinks.json
bubblewrap update --skipVersionUpgrade < /dev/null                    # manifest się zmienił
```
Sprawdzone: plik z `"relation": ["delegate_permission/common.handle_all_urls"]`, `package_name` i
`sha256_cert_fingerprints`. Publikacja: `https://DOMENA/.well-known/assetlinks.json`, typ
`application/json`, bez przekierowań. Kontrola po wdrożeniu:
`curl -sI https://DOMENA/.well-known/assetlinks.json` (200, `content-type: application/json`) i
narzędzie Google „Statement List Tester” lub test na telefonie (brak paska adresu).

### Przepis 5. Nowa wersja aplikacji
```bash
bubblewrap update --appVersionName 1.1.0 < /dev/null    # appVersionCode +1
nice -n 19 timeout 1500 bubblewrap build --skipPwaValidation < /dev/null
```
Treść strony aktualizuje się bez nowej wersji APK – nowe wydanie potrzebne tylko przy zmianie
ikony, nazwy, kolorów, zakresu URL, uprawnień albo wymaganego `targetSdkVersion`.

### Przepis 6. Ikony
```bash
magick logo.png -resize 512x512 -background '#1A2B6D' -gravity center -extent 512x512 icon-512.png
magick logo.png -resize 410x410 -background '#1A2B6D' -gravity center -extent 512x512 icon-512-maskable.png
```
Maskowalna: logo w ok. 80% pola (410/512), tło do krawędzi – launcher przytnie ją do koła lub
zaokrąglonego kwadratu.

## 6. Kontrola jakości PWA przed opakowaniem

- `bubblewrap validate --url=…` korzysta z PageSpeed Insights (Google) – sprawdzone 01.10.2026:
  odpowiedź `status 429` (limit zapytań). Traktuj jako opcjonalne.
- `lighthouse` 13.4.1 na serwerze **nie ma już kategorii PWA** (dostępne: accessibility,
  best-practices, performance, seo). Wydajność i dostępność: `lighthouse URL --only-categories=
  performance,accessibility`; cechy PWA sprawdź ręcznie: manifest (`curl …/manifest.json | jq`),
  rejestracja service workera, działanie offline w Chrome (skill `playwright`/`chrome-for-testing`).
- Strona otwiera się szybko na telefonie (LCP < 2,5 s) – TWA nie przyspiesza strony.

## 7. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pasek adresu widoczny w aplikacji | brak lub niezgodny `assetlinks.json` (np. tylko klucz przesyłania, a Play podpisuje swoim) | przepis 4 z oboma odciskami |
| `build` pyta o aktualizację projektu | manifest zmieniony po ostatnim `update` | `update --skipVersionUpgrade` |
| `No checksum file was found…` | projekt nie przeszedł `update` | `update --skipVersionUpgrade` |
| APK ma `versionName=''` | pole `appVersionName` zamiast `appVersion` | `"appVersion": "1.0.0"` |
| proces zawieszony na pytaniu | brak `< /dev/null`, interaktywne wejście | zawsze `< /dev/null` w skryptach |
| `yes \| bubblewrap init` – 100% CPU | odpowiedzi trafiają w pola tekstowe kreatora | nie używaj `init`, przepis 2 |
| `ERROR Error calling the PageSpeed Insights API … 429` | limit zdalnego API | `--skipPwaValidation`, kontrola z sekcji 6 |
| Gradle odrzuca JDK | nadpisany `JAVA_HOME` na JDK 21 | nie zmieniaj zmiennych nakładki |
| Play odrzuca AAB | zbyt niski `targetSdkVersion` lub powtórzony `appVersionCode` | aktualny bubblewrap, `update --appVersionName` |

## 8. Łączenie z innymi programami

- `sdk` – `apksigner`, `aapt2`, `adb install`; `android-emulator` – podgląd APK (bez KVM na tym
  serwerze niedostępny).
- `magick` – ikony; `lighthouse` – wydajność i dostępność strony; `playwright` – test działania offline.
- `fastlane supply` – wysyłka AAB do Google Play (skill `fastlane`).

## 9. Licencja

`@bubblewrap/cli` – Apache-2.0; wygenerowany projekt Android – szablon Google na Apache-2.0. Treść
PWA klienta pozostaje na jego licencji.
