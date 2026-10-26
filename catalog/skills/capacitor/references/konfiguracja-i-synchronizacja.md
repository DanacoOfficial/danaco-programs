---
skill: capacitor
danaco-id: danaco-id-1248
program: capacitor
plik: references/konfiguracja-i-synchronizacja.md
temat: "capacitor.config, appId, webDir, serwer dev, cap add android, cap sync, wersje"
---

# Konfiguracja i synchronizacja

## Kiedy czytać ten plik

Przy zakładaniu projektu, zmianie `appId` lub `webDir`, pracy z serwerem deweloperskim i za każdym razem, gdy
w aplikacji widać starą wersję strony. Szkielet projektu robi `scripts/szkielet-aplikacji.sh`; ten plik tłumaczy,
co w nim jest i dlaczego.

## `capacitor.config.json`

Używaj wersji `json`, nie `.ts`: `.ts` wymaga pakietu `typescript` w projekcie, a CLI z tego serwera czyta
`json` bez niczego dodatkowego.

```json
{
  "appId": "pl.danaco.dziennik",
  "appName": "Dziennik wizyt",
  "webDir": "www",
  "backgroundColor": "#f4efe6",
  "plugins": {
    "SystemBars": { "insetsHandling": "css", "style": "DEFAULT", "initialViewportFitValueHint": "cover" },
    "SplashScreen": { "launchShowDuration": 0 },
    "LocalNotifications": { "smallIcon": "ic_stat_icon", "iconColor": "#c2410c" }
  }
}
```

| Pole | Decyzja i powód |
|---|---|
| `appId` | odwrócona domena, małe litery, bez myślników i bez członu zaczynającego się cyfrą; staje się `applicationId` w Google Play i **nie zmienia się po publikacji** (zmiana = nowa aplikacja bez recenzji i instalacji poprzedniej). `capacitor init` odrzuca zły zapis |
| `appName` | nazwa pod ikoną; do ok. 12 znaków czytelna, dłuższa jest ucinana przez launcher |
| `webDir` | katalog **zbudowanej** strony (`dist` dla Vite, `www` dla statycznej). Musi mieć `index.html` w korzeniu |
| `backgroundColor` | kolor WebView przed pierwszym rysunkiem strony; ustaw na tło strony w trybie jasnym, żeby uniknąć białego błysku |
| `server.androidScheme` | domyślnie `https`; aplikacja działa pod `https://localhost`, więc `fetch` do `http://` jest blokowany jako treść mieszana. Nie zmieniaj na `http` |
| `server.url` | **tylko do pracy z serwerem dev**; w wydaniu aplikacja ładowałaby stronę z sieci zamiast z pakietu. `kontrola-projektu.py --wydanie` zgłasza błąd |
| `server.cleartext` | tylko z `server.url` na `http://` w sieci lokalnej; w wydaniu zakazane |
| `android.webContentsDebuggingEnabled` | domyślnie włączone tylko w debug; nie włączaj na stałe |
| `plugins.SystemBars` | wbudowany w rdzeń od Capacitora 8: styl ikon pasków i obsługa obszarów bezpiecznych (`wyglad-w-aplikacji.md`) |

## Platforma Android

`capacitor add android` rozpakowuje szablon do `android/` (Gradle 8.14.3, `compileSdk` i `targetSdk` 36, `minSdk` 24,
AndroidX, `androidx.core:core-splashscreen`). Zmiany w `android/` są częścią projektu i trafiają do repozytorium,
poza `android/app/build`, `android/.gradle`, `android/capacitor-cordova-android-plugins/build`.

Pliki, które zmieniasz ręcznie (reszta jest generowana przez `sync`):

| Plik | Co zmieniasz |
|---|---|
| `android/app/src/main/AndroidManifest.xml` | uprawnienia, `allowBackup`, filtry intencji (`wtyczki-i-uprawnienia.md`) |
| `android/app/build.gradle` | `versionCode`, `versionName`, podpis wydania (`budowa-i-wydanie.md`) |
| `android/variables.gradle` | `minSdkVersion`, `targetSdkVersion` (nie obniżaj `targetSdk` poniżej 35) |
| `android/app/src/main/res/` | ikony, ekran startowy, `ic_stat_icon.xml` dla powiadomień |

Plików `capacitor.settings.gradle`, `capacitor.build.gradle` i `assets/public` nie edytujesz — nadpisze je `sync`.

## `sync`, `copy`, `update` — kiedy które

| Polecenie | Robi | Kiedy |
|---|---|---|
| `capacitor copy android` | kopiuje `webDir` do `android/app/src/main/assets/public` i konfigurację do `assets/capacitor.config.json` | zmiana samej strony |
| `capacitor update android` | aktualizuje wtyczki natywne wg `package.json` | po `npm install` wtyczki |
| `capacitor sync android` | `copy` + `update` | domyślnie po każdej zmianie; kosztuje sekundy |
| `capacitor sync android --inline` | źródłowe mapy wbudowane w pliki | tylko do debugowania na telefonie |

Sztywna kolejność: **build strony → sync → budowa APK**. Pominięcie środkowego kroku daje aplikację ze starą
stroną i nie zgłasza błędu. Po `sync` zawsze sprawdź, czy `android/app/src/main/assets/public/index.html` zawiera
zmianę (`grep -c` na świeżym tekście) — to jedyny dowód, że strona dotarła.

## Wersje

`@capacitor/core` i `@capacitor/android` muszą mieć dokładnie numer CLI (`capacitor --version`, dziś 8.5.3);
wtyczki oficjalne mają własne numery w tej samej głównej wersji 8 (np. kamera 8.2.5, powiadomienia 8.3.1).
Instaluj z `--save-exact`, żeby `^` nie podniosło wersji między budowami. `capacitor doctor android` wypisuje
niezgodności. Przy przejściu z wersji 7 użyj `capacitor migrate`; wersje 6 i starsze migruj kolejno, nie skokiem.

## Praca z serwerem deweloperskim

```bash
vite --host 127.0.0.1 --port 5173 --strictPort &   # zapisz PID: kill "$!" po pracy
capacitor run android -l --host 127.0.0.1 --port 5173 --forwardPorts 5173:5173
```

`-l` ustawia adres serwera dev (nadpisuje `server.url`) na czas uruchomienia, `--host` i `--port` wskazują serwer, a `--forwardPorts` robi `adb reverse`, więc telefon widzi `127.0.0.1` komputera. Wymaga to
telefonu lub emulatora w `adb devices`. Po pracy sprawdź, że w `capacitor.config.json` nie został `server.url`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `capacitor` · danaco-id-1248 · plik `references/konfiguracja-i-synchronizacja.md`
