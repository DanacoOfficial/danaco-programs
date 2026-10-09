---
name: flutter
description: "Flutter 3.47.5 (Dart 3.13.4) – aplikacje web i Android z jednego kodu Dart: tworzenie projektu, bramka jakości (flutter analyze z lintami, dart fix, testy widżetów, testy golden, pokrycie lcov), budowa web (JavaScript lub Wasm, --base-href) z oceną realnego rozmiaru pobierania, diagnoza flutter doctor. Sięgaj po ten skill przy „zbuduj wersję web aplikacji Flutter”, „sprawdź jakość kodu Dart”, „uruchom testy Fluttera”, „ile waży aplikacja web”, „dlaczego flutter build apk nie działa”, „podpisz wydanie Androida”. Stan 02.10.2026: build web, analiza, testy i flutter build apk/appbundle --release działają (NDK 28.2 zainstalowany, GRADLE_USER_HOME na konto); skill zawiera przepis podpisu kluczem przesyłania (key.properties, signingConfigs) z kontrolą apksigner."
---

# flutter — aplikacje web i Android z jednego kodu Dart

## 1. Kiedy Flutter, a kiedy nie

Flutter rysuje cały interfejs własnym silnikiem (CanvasKit/Skia, Impeller), więc wygląda tak samo na
każdej platformie. Ceną jest start i waga: przeglądarka pobiera silnik graficzny, a treść nie jest
zwykłym HTML (słabe SEO, czytniki ekranu tylko przez warstwę semantyczną).

| Potrzeba | Wybór |
|---|---|
| jedna aplikacja interaktywna na Android + web (panel klienta, aplikacja terenowa) | **Flutter** |
| strona treściowa, marketingowa, sklep (SEO, szybki pierwszy ekran) | szablony web Danaco, `vite`, `hugo` |
| aplikacja desktopowa Danaco | `tauri` (model wdrożenia Danaco) |
| sprawdzenie gotowego APK | skill `sdk` (`aapt2`, `apksigner`), `dekompilacja-android` |

## 2. Uruchamianie na serwerze

- `flutter` i `dart` w `/danaco-nexus/danaco-programs/bin` → SDK `/danaco-nexus/danaco-programs/kod/flutter` (stable 3.47.5,
  Dart 3.13.4, DevTools 2.60.0). Android SDK `/danaco-nexus/danaco-programs/kod/android/sdk` (build-tools 35/36,
  platforma android-36), JDK 21 Temurin (`JAVA_HOME`).
- Zmienne pamięci podręcznej (`PUB_CACHE=/danaco-nexus/danaco-cache/pub`, `GRADLE_USER_HOME=/danaco-nexus/danaco-cache/konta/<konto>/gradle`,
  `GRADLE_RO_DEP_CACHE=/danaco-nexus/danaco-cache/gradle/caches`, `ANDROID_HOME`) ustawiają `pam_env.conf`
  i `/etc/profile.d/51-danaco-cache.sh`; nakładka `flutter` wczytuje dodatkowo `bin/.zapis-konta.sh`,
  więc Gradle trafia na konto także w starej sesji (szczegóły: sekcja 5.2).
- **SDK jest tylko do odczytu** (`root:root`, bez zapisu grupy i ACL — zasada właściciela 02.10.2026:
  `/danaco-nexus/danaco-programs` to szafka z narzędziami jak `/usr`). Nie kopiuj SDK do projektu i nie zmieniaj praw.
  Dwa miejsca, w których Flutter musi pisać we własnym SDK, dostają **warstwę zapisu konta** w nakładce
  `bin/flutter` (`bin/.warstwa-zapisu.sh`, bwrap na czas polecenia): blokada `bin/cache/lockfile`
  (podpięty plik) i katalog wtyczki Gradle `packages/flutter_tools/gradle` (overlay: źródła z SDK, nowe
  `.gradle/`, `build/`, `.kotlin/` w `/danaco-nexus/danaco-cache/konta/<konto>/warstwy/flutter`). Wołaj zawsze `flutter`
  z `bin`, nie `kod/flutter/bin/flutter` wprost. `dart` warstwy nie potrzebuje.
- `flutter doctor` (sprawdzone 01.10.2026): Android toolchain ✓, Linux toolchain ✓ (`clang++` jest),
  Chrome ✓ tylko z `CHROME_EXECUTABLE=/danaco-nexus/danaco-programs/bin/chrome`. Ostrzeżenie `[!] Flutter … flutter
  on your path resolves to /danaco-nexus/danaco-programs/bin/flutter` wynika z dowiązań w `bin` – nieszkodliwe.
- Projekty i próby twórz w katalogu projektu lub `$TMPDIR`, nie w `~` ani w SDK.
- Ciężkie operacje (`build web`, `build apk`, testy dużego projektu): `nice -n 19 ionice -c3 timeout …`,
  jedna naraz.

## 3. Bramka jakości kodu (zawsze przed budowaniem)

### 3.1 Analiza statyczna

```bash
flutter analyze                      # kod 1, gdy jest jakakolwiek uwaga (także info)
flutter analyze --no-fatal-infos     # kod 1 tylko przy ostrzeżeniach i błędach
dart fix --dry-run && dart fix --apply
dart format --output=none --set-exit-if-changed .   # bramka formatowania
```
Sprawdzone 01.10.2026 na pliku z nieużywanym importem i `print`: `warning • Unused import` i
`info • Don't invoke 'print' in production code`, kod 1; `--no-fatal-infos` nadal 1 (jest
ostrzeżenie), `--no-fatal-infos --no-fatal-warnings` → 0; `dart fix --apply` usunął import, został
`avoid_print`. Nowy projekt ma `analysis_options.yaml` z `package:flutter_lints/flutter.yaml`.

Jak oceniać: **błędy (`error`) i ostrzeżenia (`warning`) = 0** to warunek oddania kodu. Uwagi
`info` (styl) poprawiaj albo wyłączaj świadomie w `analysis_options.yaml` (`linter: rules:
avoid_print: false`), nie masowo.

### 3.2 Testy

```bash
flutter test                         # wszystkie testy z test/
flutter test --coverage              # + coverage/lcov.info
awk -F: '/^LF/{lf+=$2}/^LH/{lh+=$2}END{printf "pokrycie linii: %.1f%%\n",100*lh/lf}' coverage/lcov.info
```
Rodzaje testów i co sprawdzają:

| Test | Do czego | Uwaga |
|---|---|---|
| jednostkowy (`test()`) | logika bez UI: wyliczenia, walidacja, formatowanie kwot | najszybszy, najwięcej |
| widżetu (`testWidgets`) | zachowanie ekranu: klik → zmiana stanu | `tester.pump()` po akcji |
| golden (`matchesGoldenFile`) | wygląd ekranu piksel w piksel | pierwszy raz `--update-goldens`; w testach tekst rysuje czcionka zastępcza (prostokąty) – golden pilnuje układu, nie krojów |
| integracyjny (`integration_test/`) | pełna aplikacja na urządzeniu lub w Chrome | wymaga urządzenia/emulatora – na serwerze bez KVM niedostępne |

Sprawdzone 01.10.2026: test widżetu (licznik 0 → 1) i golden – pierwszy przebieg golden kończy się
błędem (brak wzorca), po `flutter test --update-goldens` powstaje `test/golden/start.png`, kolejne
przebiegi `All tests passed!`; `--coverage` 7 s, **pokrycie linii 92,3% (24/26)** dla szablonu.
Próg dla kodu klienta: logika biznesowa ≥ 80% linii, każdy ekran co najmniej jeden test widżetu.

## 4. Budowa web

```bash
nice -n 19 ionice -c3 timeout 600 flutter build web --release --base-href /aplikacja/
nice -n 19 ionice -c3 timeout 600 flutter build web --wasm
```
Sprawdzone 01.10.2026 (szablon aplikacji): JS 18,7 s, Wasm 20,4 s; `build/web` 40–41 MB, w tym
`canvaskit/` 37 MB.

**40 MB na dysku to nie jest to, co pobiera użytkownik.** Katalog zawiera kilka wariantów silnika
(`canvaskit.wasm`, wersja dla Chromium, `skwasm`, `skwasm_heavy`, `wimp`) i pliki symboli; przeglądarka
pobiera jeden. Zmierzone po gzip -9:

| Plik | Surowy | gzip |
|---|---|---|
| `main.dart.js` (build JS) | 1,9 MB | 0,56 MB |
| `canvaskit/canvaskit.wasm` | 7,3 MB | 2,9 MB |
| `canvaskit/chromium/canvaskit.wasm` | 5,4 MB | 2,1 MB |
| `main.dart.wasm` (build Wasm) | 1,5 MB | 0,56 MB |
| `canvaskit/skwasm.wasm` | 3,6 MB | 1,5 MB |

Realnie: ok. **2,1–3,5 MB transferu** przy pierwszym wejściu (potem z pamięci podręcznej przeglądarki).
Serwer WWW musi kompresować `.wasm` i `.js` (gzip/brotli) – bez tego pierwsze wejście jest 2–3×
cięższe. `--base-href /ścieżka/` jest obowiązkowe, gdy aplikacja nie stoi w katalogu głównym domeny
(sprawdzone: `<base href="/aplikacja/"` w `index.html`); bez tego – białe okno i błędy 404 zasobów.
Wasm (`--wasm`) działa w przeglądarkach z WasmGC (aktualne Chrome, Firefox, Safari); dla starszych
`flutter_bootstrap.js` sam wybiera wersję JS.

Kontrola po budowie: `index.html` i `main.dart.js` (lub `.wasm`) mają niezerowy rozmiar, podgląd
w przeglądarce bez ekranu (skill `chrome-for-testing` / `playwright`) z serwera lokalnego na porcie
z przydzielonego zakresu – sama udana kompilacja nie dowodzi, że ekran się rysuje.

## 5. Android: budowa APK/AAB i podpis wydania

### 5.1 Stan na serwerze (SDK tylko do odczytu, warstwa zapisu w nakładce — 02.10.2026)

Sprawdzone 02.10.2026, szablon `flutter create --platforms android`, `flutter build apk --release`:
konto `admin` (z kluczem przesyłania, przepis niżej) **67 s**, `app-release.apk` 44,1 MB; konto
`agent` **29 s** (zależności już w pamięci konta), też 44,1 MB. Budowa przechodzi, bo usunięto trzy
przeszkody, które do 01.10.2026 ją blokowały:

| Przeszkoda (objaw do 01.10) | Poprawka (02.10) | Skutek dla Ciebie |
|---|---|---|
| `The settings are not yet available for build.` / `projectDirectory … can't be written to` — projekt dołącza `includeBuild("$flutterSdkPath/packages/flutter_tools/gradle")`, a Gradle wymaga zapisywalnego katalogu i zakłada w nim `.gradle/`, `build/`, `.kotlin/` | warstwa zapisu w nakładce `bin/flutter`: overlay tego katalogu (źródła z SDK tylko do odczytu, warstwa górna w `/danaco-nexus/danaco-cache/konta/<konto>/warstwy/flutter`); SDK `root:root` bez zapisu (zapis grupowy P1 wycofany 02.10.2026) | działa na każdym koncie bez grupy; demony Gradle i Kotlina kończą się z poleceniem (osobny rejestr na warstwę) |
| `Failed to install the following SDK components: ndk;28.2.13676358 … SDK directory is not writable` | P2: NDK `28.2.13676358` (r28c) zainstalowany w SDK | `flutter.ndkVersion` jest spełnione; nie zmieniaj `ndkVersion` w projekcie bez potrzeby |
| `java.io.IOException: Permission denied` na `/danaco-nexus/danaco-cache/gradle/daemon/<wersja>` (Gradle zakłada go z prawami 0700) | P3: `GRADLE_USER_HOME` na konto | patrz 5.2 |

Sprawdzenie NDK: `sdkmanager --list_installed` (nakładka daje Android CLI katalog cieniowy konta, SDK się
nie zmienia) albo `cat /danaco-nexus/danaco-programs/kod/android/sdk/ndk/*/source.properties` (`Pkg.Revision = 28.2.13676358`).

Próby 02.10.2026 po przejściu na „tylko do odczytu” (`flutter build apk --release` i `appbundle --release`,
konta `agent`, `danaco-nexus` i odtworzona piaskownica Nexusa): budowy przechodzą, **0 zmian w
`/danaco-nexus/danaco-programs`** po każdej (zasada i mechanizmy: `/danaco-nexus/danaco-programs/README.md`, rozdz. „Zapis przy pracy”).

W piaskownicy Nexusa (`run_program`, terminal modułu Kod) zagnieżdżony `bwrap` jest zabroniony (AppArmor
`unpriv_bwrap`), więc nakładka nie założy tam warstwy sama: oba punkty podpina Nexus przy starcie
piaskownicy (dziś kopia katalogu wtyczki, docelowo overlay — raport, rozdz. 6). Gdy punktów nie ma, na
stderr pojawia się `warstwa zapisu (flutter): bwrap niedostepny … tylko do odczytu: …`.

### 5.2 Skąd Gradle czyta, dokąd pisze

| Co | Gdzie | Zapis |
|---|---|---|
| `GRADLE_USER_HOME` (demony, rozpakowane dystrybucje `wrapper/dists`, transformacje `caches/<wersja>`) | `/danaco-nexus/danaco-cache/konta/<konto>/gradle` — ustawia `pam_env.conf`, `51-danaco-cache.sh` i pomocnik nakładek `bin/.zapis-konta.sh` (zastępuje także starą wartość wspólną `/danaco-nexus/danaco-cache/gradle` z `/etc/environment`) | tak, prywatnie dla konta |
| zależności Maven/Google (`modules-2`) | `GRADLE_RO_DEP_CACHE=/danaco-nexus/danaco-cache/gradle/caches` — wspólna pamięć **tylko do odczytu** | nie; brakujący artefakt Gradle pobiera do pamięci konta |
| wtyczka Fluttera (included build) | `kod/flutter/packages/flutter_tools/gradle` (źródła, tylko do odczytu) + `.gradle`, `build`, `.kotlin` w warstwie `/danaco-nexus/danaco-cache/konta/<konto>/warstwy/flutter` | tak, w warstwie konta (SDK bez zmian) |
| wyniki | `build/app/outputs/…` w projekcie | tak |

Zmierzone 02.10.2026 po pierwszej budowie na koncie `admin`: `modules-2` w pamięci konta 28 KB
(wszystkie zależności przyszły ze wspólnej pamięci), ale `wrapper/` 768 MB (dystrybucja Gradle 9.3.1
z wrappera projektu) i `caches/9.3.1` 1,1 GB — razem **1,9 GB jednorazowo na konto**. Kolejne budowy
tego samego konta nie pobierają nic. Starej sesji bez nowej zmiennej (serwer aplikacji Claude sprzed
02.10.2026) nie trzeba nic ustawiać ręcznie: nakładki `flutter`/`gradle` wczytują pomocnik i same
przestawiają `GRADLE_USER_HOME` z `/danaco-nexus/danaco-cache/gradle` na katalog konta. Nie ustawiaj
`GRADLE_USER_HOME=/danaco-nexus/danaco-cache/gradle` — drugie konto znowu dostanie `Permission denied`.

### 5.3 Przepis: wydanie podpisane kluczem przesyłania (upload key)

Szablon `flutter create` podpisuje wydanie **kluczem debug** (`signingConfigs.getByName("debug")`).
Taki APK/AAB Google Play odrzuci, a APK spoza sklepu nie da się później zaktualizować innym kluczem.
Model Google Play App Signing: Google trzyma **klucz aplikacji** (app signing key) i nim podpisuje
to, co trafia na telefony; Ty podpisujesz AAB **kluczem przesyłania** (upload key). Utratę klucza
przesyłania naprawia reset przez Konsolę Play; utraty klucza aplikacji przy dystrybucji poza sklepem
nie naprawi nic — tam klucz wydania jest jedynym i trzeba go zabezpieczyć jak hasło główne.

1. Klucz (raz na aplikację, poza repozytorium; hasło nie trafia na ekran ani do historii powłoki):
   ```bash
   umask 077; mkdir -p <katalog-sekretów-projektu>
   H=$(head -c 18 /dev/urandom | base64 | tr -d '/+='); export H
   keytool -genkeypair -keystore <katalog-sekretów-projektu>/upload.jks -storetype PKCS12 \
     -alias upload -keyalg RSA -keysize 4096 -validity 10000 \
     -dname "CN=<Firma>, O=<Firma>, C=PL" -storepass:env H -keypass:env H
   printf 'storePassword=%s\nkeyPassword=%s\nkeyAlias=upload\nstoreFile=%s\n' "$H" "$H" \
     "<katalog-sekretów-projektu>/upload.jks" > android/key.properties; unset H
   ```
   `keytool` z `/danaco-nexus/danaco-programs/kod/java/jdk-21/bin`. Hasło przekaż właścicielowi klucza bezpiecznym
   kanałem (magazyn haseł), nie w czacie ani w pliku projektu. `key.properties`, `*.jks` i
   `*.keystore` są już w `android/.gitignore` szablonu — sprawdź, że tak zostało.
2. `android/app/build.gradle.kts` — wczytanie `key.properties` i podpis wydania:
   ```kotlin
   import java.util.Properties
   import java.io.FileInputStream
   // nad blokiem android { … }
   val keystoreProperties = Properties()
   val keystorePropertiesFile = rootProject.file("key.properties")
   if (keystorePropertiesFile.exists()) {
       keystoreProperties.load(FileInputStream(keystorePropertiesFile))
   }
   // w android { … }
   signingConfigs {
       create("release") {
           keyAlias = keystoreProperties["keyAlias"] as String?
           keyPassword = keystoreProperties["keyPassword"] as String?
           storeFile = keystoreProperties["storeFile"]?.let { file(it) }
           storePassword = keystoreProperties["storePassword"] as String?
       }
   }
   buildTypes { release { signingConfig = signingConfigs.getByName("release") } }
   ```
   W CI zamiast pliku: te same cztery wartości ze zmiennych środowiska (`System.getenv("…")`), plik
   klucza z sekretu zadania; nigdy w repozytorium.
3. Budowa: `nice -n 19 ionice -c3 timeout 1800 flutter build appbundle --release` (do Play) albo
   `flutter build apk --release --split-per-abi` (poza sklepem). Numer wersji: `--build-name 1.2.0
   --build-number 12` lub `version:` w `pubspec.yaml`; numer musi rosnąć z każdym wydaniem w sklepie.
4. Kontrola podpisu (bramka, zanim plik wyjdzie do klienta):
   ```bash
   AS=$(ls -d /danaco-nexus/danaco-programs/kod/android/sdk/build-tools/*/ | tail -1)apksigner
   $AS verify --print-certs --verbose build/app/outputs/flutter-apk/app-release.apk \
     | grep -E 'Verified using v2|Signer #1 certificate (DN|SHA-256)'
   ```
   Sprawdzone 02.10.2026: `Verified using v2 scheme … true`, `Signer #1 certificate DN: CN=Proba
   Danaco, O=Danaco, C=PL`. **`CN=Android Debug` w tym miejscu = wydanie podpisane kluczem debug —
   nie oddawaj.** Skrót SHA-256 certyfikatu porównaj z odciskiem klucza przesyłania zapisanym
   w Konsoli Play (Integralność aplikacji). AAB sprawdzaj `jarsigner -verify` albo po
   `bundletool build-apks` (skill `sdk`).

## 6. Przepisy

### Przepis 1. Nowy projekt tylko z potrzebnymi platformami
```bash
flutter create --platforms=web,android --org pl.danaco nazwa_aplikacji
```
Sprawdzone: 0,44 s. `--org` ustala identyfikator pakietu (`pl.danaco.nazwa_aplikacji`) – zmiana po
publikacji w sklepie jest niemożliwa, ustal go od razu. Dodanie platformy do istniejącego projektu:
`flutter create --platforms=web .` (nie nadpisuje `lib/`).

### Przepis 2. Pełna bramka przed oddaniem
```bash
dart format --output=none --set-exit-if-changed . \
 && flutter analyze --no-fatal-infos \
 && flutter test --coverage \
 && nice -n 19 timeout 600 flutter build web --release --base-href /aplikacja/
```

### Przepis 3. Tryb deweloperski w przeglądarce
```bash
CHROME_EXECUTABLE=/danaco-nexus/danaco-programs/bin/chrome flutter run -d web-server --web-port 13010 --web-hostname 127.0.0.1
```
Sprawdzone 01.10.2026: po ok. 20 s nasłuch `127.0.0.1:13010`, `curl` zwraca `index.html` aplikacji.
Opcje `--web-port` i `--web-hostname` działają, choć `flutter run --help` ich nie pokazuje.
`web-server` nie potrzebuje okna; port z zakresu przydzielonego zadaniu. Po pracy zatrzymaj proces
(`q` w konsoli albo `kill` po PID z `ss -ltnp`).

### Przepis 4. Sprzątanie
```bash
flutter clean            # usuwa build/ i .dart_tool/
```
Pliki projektu i wyniki prób usuwaj zwykłym `rm` (przenosi do kosza `/danaco-nexus/danaco-trash`, opróżnianego
codziennie). Nie używaj `/usr/bin/rm` ani `/bin/rm` do omijania kosza.

## 7. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `flutter analyze` kończy się kodem 1 przy samych uwagach `info` | domyślnie każda uwaga jest fatalna | `--no-fatal-infos` w bramce, info poprawiaj osobno |
| golden test pada przy pierwszym uruchomieniu | brak pliku wzorca | `flutter test --update-goldens`, wzorzec do repozytorium |
| golden pada po zmianie maszyny | inne renderowanie czcionek/GPU | wzorce generuj w jednym środowisku (CI) |
| biała strona po wdrożeniu web | brak `--base-href` przy podkatalogu | `--base-href /ścieżka/` |
| aplikacja web ładuje się długo | brak kompresji `.wasm`/`.js` na serwerze WWW | gzip/brotli, nagłówki cache |
| `Cannot find Chrome executable at google-chrome` | inna nazwa przeglądarki | `CHROME_EXECUTABLE=/danaco-nexus/danaco-programs/bin/chrome` |
| `The settings are not yet available for build` / `can't be written to` | `flutter` wywołany z pominięciem nakładki (`kod/flutter/bin/flutter`) albo piaskownica bez punktów warstwy | wołaj `flutter` z `bin` (sekcja 2); w piaskownicy punkty podpina Nexus (5.1) |
| `Could not find implementation class 'com.flutter.gradle.…PluginLoaderPlugin'` | demon Gradle/Kotlina spoza warstwy zbudował wtyczkę w innej warstwie | nakładka oddziela demony na warstwę; po budowie spoza nakładki zatrzymaj demony (`gradle --stop`) |
| `Value too large for defined data type` | zapis do istniejącego pliku SDK pod overlayem bez roota | zgłoś administratorowi (punkt warstwy do dopisania w nakładce) |
| `Failed to install … ndk;28.2.13676358` | projekt wymaga innego NDK niż zainstalowany | `ndkVersion = flutter.ndkVersion` w `app/build.gradle.kts`; inny NDK instaluje administrator |
| `Gradle does not have execution permission` / `IOException: Permission denied` w `…/daemon/` | `GRADLE_USER_HOME` wskazuje wspólny `/danaco-nexus/danaco-cache/gradle` | usuń własne `export GRADLE_USER_HOME=…`; sekcja 5.2 |
| `Signer #1 certificate DN: CN=Android Debug` | wydanie podpisane kluczem debug z szablonu | przepis 5.3 |
| `Keystore file … not found for signing config 'release'` | zła ścieżka `storeFile` w `key.properties` | ścieżka bezwzględna do `upload.jks` |
| `sdkmanager --list_installed`: `AccessDeniedException … .sdk/…` / `.sdk/lock: Read-only file system` | Android CLI wywołany z pominięciem nakładki `bin/sdkmanager` | wołaj `sdkmanager` z `bin` (katalog cieniowy konta) |

## 8. Łączenie z innymi programami

- `sdk` (adb, aapt2, apksigner) – kontrola i podpis APK; `android-emulator` – bez KVM nie uruchomi
  urządzenia testowego.
- `chrome-for-testing`, `playwright` – zrzuty ekranu i testy zbudowanej wersji web.
- `caddy` – serwowanie `build/web` z kompresją.
- `fastlane` – automatyzacja wydań do sklepów (`supply` wysyła AAB podpisany kluczem przesyłania).
- `dekompilacja-android` – kontrola zawartości zbudowanego APK (manifest, uprawnienia, zaciemnienie R8).

## 9. Licencja

Flutter i Dart – BSD-3-Clause. Pakiety z `pub.dev` mają własne licencje: sprawdzaj przy dodawaniu
(`flutter pub deps`, plik `LICENSE` pakietu w `PUB_CACHE`).
