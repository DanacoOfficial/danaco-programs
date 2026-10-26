---
skill: capacitor
danaco-id: danaco-id-1248
program: capacitor
plik: references/wtyczki-i-uprawnienia.md
temat: "Wtyczki oficjalne Capacitor 8 i uprawnienia w AndroidManifest: minimum uprawnień, zgody w czasie pracy, sprawdzanie scalonego manifestu"
---

# Wtyczki i uprawnienia

## Kiedy czytać ten plik

Gdy aplikacja ma dotknąć urządzenia: zdjęcie, plik, powiadomienie, kolor pasków, przycisk wstecz. Model dodaje
wtyczkę i `<uses-permission>` „na zapas”; sklep i użytkownik widzą każde uprawnienie, a każde zbędne obniża
zaufanie i wydłuża recenzję. Zasada: **zadeklaruj najmniej, sprawdź to, co dociągnęły wtyczki, poproś o zgodę
dopiero przy użyciu, nie przy starcie**.

## Wtyczki oficjalne (wersje z 11.10.2026, wszystkie główna 8)

| Potrzeba | Pakiet | Uprawnienia, które wnosi do manifestu | Uwaga |
|---|---|---|---|
| zdjęcie z aparatu lub galerii | `@capacitor/camera` 8.2 | **żadne** (aparat przez intencję systemową; `queries` dla `IMAGE_CAPTURE`, `PICK`, `GET_CONTENT`) | `CAMERA` dodajesz tylko, gdy aplikacja sama otwiera aparat; `saveToGallery: true` wymaga `READ_EXTERNAL_STORAGE` (maxSdk 32) i `WRITE_EXTERNAL_STORAGE` (maxSdk 29) |
| pliki aplikacji | `@capacitor/filesystem` 8.1 | brak dla `Directory.Data`, `Cache`, `Documents` w zakresie aplikacji | wybór pliku przez użytkownika to osobny mechanizm (`<input type=file>` działa w WebView) |
| powiadomienia lokalne | `@capacitor/local-notifications` 8.3 | `POST_NOTIFICATIONS`, `RECEIVE_BOOT_COMPLETED`, `WAKE_LOCK`, **`SCHEDULE_EXACT_ALARM`** | ostatnie wymaga uzasadnienia w sklepie; dla przypomnień „za 10 minut” wystarczy alarm niedokładny, więc usuń je z manifestu |
| ekran startowy | `@capacitor/splash-screen` 8.0 | brak | na Androidzie 12+ rysuje go system; wtyczka decyduje, kiedy go schować |
| przycisk wstecz, cykl życia | `@capacitor/app` 8.1 | brak | `backButton`, `appStateChange`, `appUrlOpen`, `exitApp()` |
| paski systemowe | **wbudowane w rdzeń** (`SystemBars`) | brak | od 8 zastępuje `@capacitor/status-bar` na Androidzie |

`@capacitor/status-bar` na Androidzie 16 (targetSdk 36) nie działa dla `overlaysWebView` i `backgroundColor` —
system wymusza rysowanie pod paskami. Nie instaluj go dla samego Androida; styl ikon pasków ustawia `SystemBars`.

## Zasada minimum

1. Zainstaluj wtyczkę i uruchom `capacitor sync android`.
2. Zbuduj APK i wypisz uprawnienia **z pakietu**, nie z własnego manifestu: `scripts/kontrola-apk.sh app.apk`
   (lista wobec listy dozwolonych) albo `aapt2 dump permissions app.apk`.
3. Każde uprawnienie spoza listy: usuń, jeśli funkcja działa bez niego, albo opisz powód.

Usuwanie uprawnienia dociągniętego przez wtyczkę — w manifeście aplikacji, z przestrzenią `tools`:

```xml
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:tools="http://schemas.android.com/tools">
    <uses-permission android:name="android.permission.SCHEDULE_EXACT_ALARM" tools:node="remove" />
```

Pominięcie `xmlns:tools` kończy się błędem scalania manifestu. `scripts/szkielet-aplikacji.sh` robi to od razu.

## Zgody w czasie pracy

Uprawnienie w manifeście to dopiero zgłoszenie; użytkownik zgadza się w oknie systemu. Wzorzec obsługi:

| Krok | Zasada |
|---|---|
| kiedy prosić | przy pierwszym użyciu funkcji, po kliknięciu użytkownika („Przypomnij”), nigdy w `DOMContentLoaded` |
| `checkPermissions()` przed `requestPermissions()` | nie pytaj, gdy zgoda jest; odmowa na stałe nie pokaże okna drugi raz |
| odmowa | komunikat mówi, co użytkownik traci i gdzie to włączyć („Włącz powiadomienia w ustawieniach telefonu”); aplikacja nie blokuje się |
| `POST_NOTIFICATIONS` | od Androida 13 prosi się o nie w czasie pracy; bez zgody `schedule()` kończy się bez powiadomienia i bez błędu — sprawdź `display === "granted"` |
| wtyczka niedostępna w przeglądarce | `Capacitor.isNativePlatform()` albo `window.Capacitor?.Plugins`; w przeglądarce pokaż komunikat zamiast wyjątku, żeby podgląd web działał |

## Bez bundlera i z bundlerem

W projekcie Vite importujesz wtyczki: `import { Camera } from '@capacitor/camera'`. Strona statyczna bez budowania
nie może importować pakietów npm, ale wtyczki zarejestrowane natywnie są dostępne jako `window.Capacitor.Plugins.Camera`
— tak robi strona wzorcowa w `assets/szablon-aplikacji/www/aplikacja.js`. Wersja z `Plugins.*` nie ma podpowiedzi typów
i nie przechodzi tree-shakingu; do projektu z budowaniem użyj importów.

## Powiadomienia lokalne: pułapki Androida

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| powiadomienie bez ikony lub z szarym kwadratem | brak małej ikony monochromatycznej | `res/drawable/ic_stat_icon.xml` (biały wektor) i `plugins.LocalNotifications.smallIcon` |
| nie przychodzi po restarcie telefonu | brak `RECEIVE_BOOT_COMPLETED` | wtyczka dodaje; nie usuwaj |
| przychodzi z opóźnieniem do kilkunastu minut | alarm niedokładny w trybie oszczędzania | `allowWhileIdle: true`; dokładność co do minuty wymaga `SCHEDULE_EXACT_ALARM` i zgody w sklepie |
| `id` nadpisuje poprzednie | to samo `id` | unikalne `id` na powiadomienie (liczba całkowita 32-bitowa) |

## Pliki i zdjęcia

Zdjęcie z `Camera.getPhoto({ resultType: 'uri' })` daje `webPath` (adres `https://localhost/_capacitor_file_/...`)
do wstawienia w `<img>` oraz `path` do dalszej obróbki. `resultType: 'base64'` zwiększa pamięć o ok. 33% i
zapycha WebView — używaj tylko dla małych obrazów. Zapis do `Directory.Data` ląduje w pamięci aplikacji
(`/data/data/<appId>/files`), której użytkownik nie widzi; plik do wysłania gdzieś indziej wymaga wtyczki udostępniania
(`@capacitor/share`) albo wyboru miejsca przez system.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `capacitor` · danaco-id-1248 · plik `references/wtyczki-i-uprawnienia.md`
