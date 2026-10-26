---
skill: capacitor
danaco-id: danaco-id-1248
program: capacitor
plik: references/diagnoza.md
temat: "Objaw, przyczyna, naprawa: sync, Gradle, manifest, wtyczki, wygląd, instalacja"
---

# Diagnoza: objaw, przyczyna, naprawa

## Kiedy czytać ten plik

Gdy budowa pada, aplikacja pokazuje coś innego niż strona, wtyczka „nie istnieje” albo instalacja odmawia. Najpierw
ustal **warstwę**: strona (przeglądarka pokazuje to samo?), kopiowanie (`assets/public` ma zmianę?), natywna powłoka
(logcat), budowa (Gradle). Dopiero potem szukaj w tabeli.

## Strona i kopiowanie

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| w aplikacji stara wersja strony | brak builda strony albo `sync` | build strony, `capacitor sync android`, `grep -c` zmiany w `android/app/src/main/assets/public/index.html` |
| `Could not find the web assets directory` | `webDir` nie istnieje | zbuduj stronę albo popraw `webDir` |
| biały ekran, w konsoli `Failed to load module script`, 404 | ścieżki absolutne od innej bazy lub `base` Vite | `base: './'` w `vite.config`, router z historią hash |
| biały ekran, `net::ERR_CLEARTEXT_NOT_PERMITTED` | zapytania `http://` z `https://localhost` | `https` w API; `server.cleartext` tylko do testów w sieci lokalnej |
| `Capacitor.Plugins.Camera` jest `undefined` | wtyczka nie zainstalowana lub brak `sync`, albo kod działa w przeglądarce | `npm i @capacitor/camera`, `sync`; w przeglądarce sprawdzaj `isNativePlatform()` |
| `"Camera" plugin is not implemented on android` | wersja wtyczki spoza głównej 8 albo `sync` nie dopisał jej | `capacitor ls android`, wersje, `sync` |
| `fetch` do własnego API: błąd CORS | w WebView źródło to `https://localhost` | CORS na serwerze dopuszcza `https://localhost`; albo `CapacitorHttp` w konfiguracji |
| `localStorage` pusty po aktualizacji aplikacji | zmiana `appId` albo `androidScheme` | te pola zachowaj; dane krytyczne trzymaj też poza WebView |

## Budowa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `SDK location not found` | własny `./gradlew` bez `ANDROID_HOME` | `scripts/buduj.sh` albo `ANDROID_HOME=/danaco-nexus/danaco-programs/code/android/sdk` |
| `Unsupported class file major version` | zła wersja Javy | `JAVA_HOME=/danaco-nexus/danaco-programs/code/java/jdk-21` |
| pierwsza budowa trwa kilka minut | pobieranie zależności Gradle na koncie | normalne; kolejne 30–60 s; puść w tle |
| `Manifest merger failed … tools` | brak `xmlns:tools` w `<manifest>` | dopisz przestrzeń nazw (`wtyczki-i-uprawnienia.md`) |
| `Manifest merger failed … Attribute application@… also present` | dwie wtyczki nadpisują ten sam atrybut | `tools:replace="android:..."` w `<application>` |
| `Keystore was tampered with, or password was incorrect` | złe hasło lub alias | sprawdź `KS_HASLO` i `KS_ALIAS`; `keytool -list -keystore plik` |
| `signingConfig` pusty, wydanie niepodpisane | `KS_PLIK` nie ustawiony w środowisku budowy | eksport zmiennych przed `gradlew`; `kontrola-apk.sh` pokaże brak podpisu |
| `duplicate class` po dodaniu wtyczki | dwie wersje tej samej biblioteki AndroidX | wyrównaj wersje w `variables.gradle` |
| `capacitor-assets` zakończył z 0, a ikon brak | brak plików `icon-foreground.png` itd. w `assets/` | `ikony-z-znaku.mjs`; policz pliki w `res/` |
| po budowie działa proces `java` Gradle | demon | buduj z `--no-daemon`; inaczej zatrzymaj po PID (`./gradlew --stop` zatrzymuje demony tej wersji) |

## Wygląd

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| tekst pod paskiem stanu | `viewport-fit=cover` bez odstępów | `env()` i `--safe-area-inset-*` (`wyglad-w-aplikacji.md`) |
| czarny lub biały pas pod paskiem stanu | brak `cover`, tło okna inne niż strony | `viewport-fit=cover` i tło strony; `backgroundColor` w konfiguracji |
| ikony pasków niewidoczne (jasne na jasnym) | styl `DEFAULT` nie zgadza się z własnym motywem | `SystemBars.setStyle({ style: 'DARK' })` dla ciemnego tła |
| przycisk dolny nie reaguje | pod paskiem gestów | dolny odstęp `var(--dol)` w pasku |
| biały błysk przy starcie w trybie ciemnym | WebView przed rysunkiem ma kolor z konfiguracji | `backgroundColor` zbliżony; nie skracaj ekranu startowego |
| powiększanie dwoma palcami psuje układ | brak ograniczeń widoku | układ odporny na powiększenie; nie wyłączaj `user-scalable` |
| czcionka inna niż w przeglądarce | czcionka z sieci | plik czcionki w pakiecie |

## Instalacja i uruchomienie

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `INSTALL_FAILED_UPDATE_INCOMPATIBLE` | inny klucz niż zainstalowana wersja | odinstaluj albo podpisz tym samym kluczem |
| `INSTALL_FAILED_VERSION_DOWNGRADE` | niższy `versionCode` | zwiększ w `build.gradle` |
| `INSTALL_PARSE_FAILED_NO_CERTIFICATES` | APK niepodpisany | podpis (`release` z kluczem) |
| powiadomienie nie przychodzi | brak zgody `POST_NOTIFICATIONS` albo tryb oszczędzania | `requestPermissions()` po akcji; `allowWhileIdle: true` |
| `adb devices` pusta lista | serwer nie ma telefonu | `android-emulator` albo podgląd web; zapisz w raporcie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `capacitor` · danaco-id-1248 · plik `references/diagnoza.md`
