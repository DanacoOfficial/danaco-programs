---
skill: flutter
danaco-id: danaco-id-0940
program: flutter
plik: references/android-wydanie.md
temat: "Budowa APK i AAB na serwerze, pamięć Gradle, podpis wydania kluczem przesyłania"
---

# Flutter na Androida: budowa i podpis wydania

Kiedy czytać ten plik: gdy budujesz `flutter build apk` albo `appbundle`, gdy budowa Androida pada
na błędzie Gradle, NDK albo uprawnień, i zawsze przed oddaniem wydania do Google Play lub klientowi
(podpis kluczem przesyłania zamiast klucza debug).

## Jak SDK tylko do odczytu buduje Androida

SDK Fluttera w `/danaco-nexus/danaco-programs/code/flutter` należy do `root:root` i nie przyjmuje zapisu.
Flutter musi jednak pisać w dwóch miejscach SDK, więc nakładka `bin/flutter` zakłada na czas polecenia
warstwę zapisu konta (bwrap):

| Miejsce w SDK | Mechanizm | Gdzie lądują zapisy |
|---|---|---|
| `bin/cache/lockfile` | podpięty plik | `$DANACO_KONTO/warstwy/flutter` |
| `packages/flutter_tools/gradle` (wtyczka Gradle, included build) | overlay: źródła z SDK, nowe `.gradle/`, `build/`, `.kotlin/` | `$DANACO_KONTO/warstwy/flutter` |

Dlatego wołaj zawsze `flutter` z `bin`, nie `kod/flutter/bin/flutter` wprost — inaczej Gradle zgłasza
`The settings are not yet available for build` albo `projectDirectory … can't be written to`.
W piaskownicy Nexusa zagnieżdżony bwrap jest zabroniony (AppArmor); punkty warstwy podpina wtedy Nexus,
a bez nich na stderr pojawia się `warstwa zapisu (flutter): bwrap niedostepny …`.

## Pamięć Gradle

| Co | Gdzie | Zapis |
|---|---|---|
| `GRADLE_USER_HOME` (demony, dystrybucje wrappera, transformacje) | `/danaco-nexus/danaco-cache/accounts/<konto>/gradle` | tak, prywatnie dla konta |
| zależności Maven i Google (`modules-2`) | `GRADLE_RO_DEP_CACHE=/danaco-nexus/danaco-cache/packages/gradle/caches` | nie; brakujące artefakty trafiają do pamięci konta |
| wyniki | `build/app/outputs/…` w projekcie | tak |

Pierwsza budowa na nowym koncie zajmuje około 1,9 GB (dystrybucja Gradle i transformacje), kolejne
nic nie pobierają. Nie ustawiaj `GRADLE_USER_HOME=/danaco-nexus/danaco-cache/packages/gradle`: Gradle zakłada
tam katalog demonów z prawami 0700 i drugie konto dostaje `Permission denied`.

NDK `28.2.13676358` jest zainstalowany i spełnia `flutter.ndkVersion`; nie zmieniaj `ndkVersion`
w `android/app/build.gradle.kts` bez potrzeby. Stan SDK: `sdkmanager --list_installed` (skill `adb`).

Zmierzone 02.10.2026: `flutter build apk --release` szablonu — 67 s przy pierwszej budowie konta,
29 s przy kolejnej, `app-release.apk` 44,1 MB (trzy architektury). Do sklepu buduj AAB, poza sklepem
`--split-per-abi` (osobne, mniejsze APK na architekturę).

## Który format wydania wybrać

Do Google Play wysyłaj zawsze pakiet AAB: sklep sam przygotowuje z niego pliki dla konkretnego
telefonu (jedna architektura, jedna gęstość ekranu), więc użytkownik pobiera mniej. Plik APK
przydaje się poza sklepem: instalacja u klienta, testy na telefonie, dystrybucja wewnątrz firmy.
Wtedy buduj osobne pliki dla architektur (`--split-per-abi`), bo jeden wspólny plik waży prawie
trzy razy więcej. Każde wydanie, które trafia do ludzi, musi mieć rosnący numer kompilacji
i podpis tym samym kluczem co poprzednie — inaczej telefon odmówi aktualizacji.

## Podpis wydania kluczem przesyłania

Szablon `flutter create` podpisuje wydanie kluczem debug (`signingConfigs.getByName("debug")`). Taki
plik Google Play odrzuci, a APK spoza sklepu nie da się potem zaktualizować innym kluczem.

Model Google Play App Signing: Google trzyma klucz aplikacji i nim podpisuje pliki na telefony; Ty
podpisujesz AAB kluczem przesyłania. Utratę klucza przesyłania naprawia reset w Konsoli Play; utraty
klucza wydania przy dystrybucji poza sklepem nie naprawi nic.

1. Klucz (raz na aplikację, poza repozytorium, hasło nie trafia na ekran ani do historii):

   ```bash
   umask 077; mkdir -p <katalog-sekretów-projektu>
   H=$(head -c 18 /dev/urandom | base64 | tr -d '/+='); export H
   keytool -genkeypair -keystore <katalog-sekretów-projektu>/upload.jks -storetype PKCS12 \
     -alias upload -keyalg RSA -keysize 4096 -validity 10000 \
     -dname "CN=<Firma>, O=<Firma>, C=PL" -storepass:env H -keypass:env H
   printf 'storePassword=%s\nkeyPassword=%s\nkeyAlias=upload\nstoreFile=%s\n' "$H" "$H" \
     "<katalog-sekretów-projektu>/upload.jks" > android/key.properties; unset H
   ```

   Hasło przekaż właścicielowi klucza przez magazyn haseł, nie w czacie. `key.properties`, `*.jks`
   i `*.keystore` są w `android/.gitignore` szablonu — sprawdź, że tak zostało.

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

   W CI te same cztery wartości czytaj ze zmiennych środowiska (`System.getenv("…")`), plik klucza
   z sekretu zadania.

3. Budowa: `nice -n 10 timeout 1800 flutter build appbundle --release` (Google Play) albo
   `flutter build apk --release --split-per-abi`. Numer wersji: `--build-name 1.2.0 --build-number 12`
   albo `version:` w `pubspec.yaml`; numer musi rosnąć z każdym wydaniem w sklepie.

4. Kontrola podpisu, zanim plik wyjdzie do klienta:

   ```bash
   apksigner verify --print-certs --verbose build/app/outputs/flutter-apk/app-release.apk \
     | grep -E 'Verified using v2|Signer #1 certificate (DN|SHA-256)'
   ```

   `CN=Android Debug` w tym miejscu oznacza wydanie podpisane kluczem debug — nie oddawaj go.
   Skrót SHA-256 porównaj z odciskiem klucza przesyłania w Konsoli Play (Integralność aplikacji).

## Przechowywanie klucza

Plik klucza i hasło trzymaj w dwóch niezależnych miejscach wskazanych przez właściciela aplikacji,
z prawami tylko dla właściciela pliku. Zapisz też odcisk certyfikatu: przyda się w Firebase,
logowaniu przez Google i pliku `assetlinks.json` dla łączy aplikacji. Gdy klucz wycieknie, zgłoś
reset klucza przesyłania w Konsoli Play i wymień plik u wszystkich, którzy budują wydania.

## Błędy budowy Androida

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `The settings are not yet available for build` / `can't be written to` | `flutter` z pominięciem nakładki albo piaskownica bez punktów warstwy | wołaj `flutter` z `bin` |
| `Could not find implementation class 'com.flutter.gradle.…PluginLoaderPlugin'` | demon Gradle spoza warstwy | nakładka oddziela demony; po budowie spoza nakładki `gradle --stop` |
| `Failed to install … ndk;<wersja>` | projekt wymaga innego NDK | `ndkVersion = flutter.ndkVersion`; inny NDK instaluje administrator |
| `Permission denied` w `…/daemon/` | `GRADLE_USER_HOME` na wspólnym katalogu | usuń własne `export GRADLE_USER_HOME=…` |
| `Keystore file … not found for signing config 'release'` | zła ścieżka `storeFile` | ścieżka bezwzględna do `upload.jks` |
| `Signer #1 certificate DN: CN=Android Debug` | wydanie z kluczem debug | krok 2 tego pliku |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flutter` · danaco-id-0940 · plik `references/android-wydanie.md`
