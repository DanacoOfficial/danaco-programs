---
name: capacitor
description: "Pakuje gotową aplikację web (HTML i JS, zbudowany Vite, Astro, React, Vue, Svelte) jako natywną aplikację Android Capacitor 8: capacitor.config.json, projekt android/ dla Gradle, kopiowanie zbudowanej strony do aplikacji, wtyczki natywne, budowa APK i AAB, podpis wydania. Używaj zawsze, gdy zadanie brzmi: zrób z tej strony albo PWA aplikację na Androida, opakuj aplikację web w APK, dodaj platformę android, zsynchronizuj zmiany strony z aplikacją, zbuduj APK z projektu Ionic lub Capacitor, także gdy użytkownik nie wymienia Capacitora."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1248
  program: capacitor
  dziedzina: mobilne
  plik: SKILL.md
  wersja-programu: "8.5.3"
---

# capacitor — aplikacja web jako aplikacja Android

Capacitor to cienka natywna powłoka (WebView) wokół zbudowanej strony: katalog `webDir` (np. `dist/`)
trafia do `android/app/src/main/assets/public`, a projekt `android/` buduje się zwykłym Gradle.
Polecenie `capacitor` to CLI `cap` 8.5.3; ten sam numer muszą mieć `@capacitor/core` i
`@capacitor/android` w projekcie, inaczej `cap sync` i `cap doctor` zgłaszają niezgodność.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `capacitor` → `/danaco-nexus/danaco-programs/bin/capacitor` (w dokumentacji Ionic: `npx cap`) |
| instalacja | `/danaco-nexus/danaco-programs/kod/capacitor/program` (`@capacitor/cli`, `core`, `android` 8.5.3) |
| Android | `ANDROID_HOME=/danaco-nexus/danaco-programs/kod/android/sdk` (build-tools 35 i 36), JDK 21 — nakładka ustawia je sama |
| Gradle | wrapper projektu (8.14.3) z pamięci konta `GRADLE_USER_HOME`; pierwsza budowa APK ok. 2 min, kolejne ok. 35 s |
| iOS | brak (wymaga macOS i Xcode) — aplikację iOS z Linuksa buduje `eas` w chmurze Expo |

## Kiedy capacitor, a kiedy inny program

- **capacitor** — masz działającą aplikację web i chcesz ją wydać jako aplikację Android z dostępem
  do API urządzenia (aparat, powiadomienia, pliki) przez wtyczki.
- **bubblewrap** — strona jest już PWA na publicznym HTTPS i wystarczy Trusted Web Activity w Google Play
  (aplikacja ładuje stronę z sieci, bez kopii plików).
- **expo-nowy** i **eas** — nowa aplikacja pisana od razu w React Native albo potrzebny iOS.
- **flutter** — nowa aplikacja z własnym interfejsem natywnym, bez WebView.
- **capacitor-assets** — ikony i ekrany startowe do projektu Capacitor (osobny program).

## Przebieg pracy

1. Zbuduj stronę do katalogu (`npm run build` → `dist/`). Capacitor nie buduje strony, kopiuje gotowe pliki.
2. `capacitor init "<Nazwa>" <app.id> --web-dir dist` — identyfikator w zapisie odwrotnej domeny
   (`pl.firma.aplikacja`); zmiana po wydaniu w Google Play oznacza nową aplikację.
3. `npm install @capacitor/core@8.5.3 @capacitor/android@8.5.3` w projekcie — wersje równe CLI.
4. `capacitor add android` — tworzy `android/` z szablonu paczki `@capacitor/android`.
5. Po każdej zmianie strony: build strony, potem `capacitor sync android` (copy + update wtyczek).
6. APK: `$SKILL_DIR/scripts/cap-apk.sh <projekt> debug` (wydanie: `release` albo `capacitor build`).

## Przepisy

### Konfiguracja, platforma Android i synchronizacja

```bash przepis
# limit: 300
mkdir www && echo '<!doctype html><title>Sklep</title><h1>Witaj</h1>' > www/index.html
echo '{"name":"sklep","version":"1.0.0","private":true}' > package.json
capacitor init "Sklep Kawowy" pl.danaco.sklep --web-dir www >/dev/null
npm install --prefer-offline --no-audit --no-fund @capacitor/core@8.5.3 @capacitor/android@8.5.3 >/dev/null 2>&1
capacitor add android 2>&1 | grep -o 'android platform added'
echo '<p>wersja 2</p>' >> www/index.html
capacitor sync android >/dev/null 2>&1
grep -c 'wersja 2' android/app/src/main/assets/public/index.html
grep -o '"appId": "[^"]*"' capacitor.config.json
# oczekiwane: android platform added
# oczekiwane: 1
# oczekiwane: "appId": "pl.danaco.sklep"
```

`sync` = `copy` (pliki strony) + `update` (wtyczki natywne z `package.json`). Sama zmiana HTML wymaga
tylko `copy`, nowa wtyczka npm — `sync`.

### Kontrola zgodności wersji (`doctor`)

```bash przepis
# limit: 300
mkdir www && echo '<h1>A</h1>' > www/index.html
echo '{"name":"a","version":"1.0.0","private":true}' > package.json
capacitor init "A" pl.danaco.a --web-dir www >/dev/null
npm install --prefer-offline --no-audit --no-fund @capacitor/core@8.5.3 @capacitor/android@8.5.3 >/dev/null 2>&1
capacitor add android >/dev/null 2>&1
capacitor doctor android 2>&1 | grep -E '@capacitor/(core|android): 8' | sort -u
# oczekiwane: @capacitor/android: 8.5.3
# oczekiwane: @capacitor/core: 8.5.3
```

`doctor` porównuje wersje zainstalowane z najnowszymi; `@capacitor/cli: not installed` w projekcie
jest tu normalne, bo CLI daje nakładka serwera.

### Identyfikator aplikacji — walidacja przed `init`

```bash przepis
mkdir www && echo '<h1>B</h1>' > www/index.html
if capacitor init "B" "zly-identyfikator" --web-dir www > wynik.txt 2>&1; then echo przyjeto; else echo "odrzucono, kod $?"; fi
grep -o 'Invalid App ID "[^"]*"' wynik.txt
# oczekiwane: odrzucono, kod 1
# oczekiwane: Invalid App ID "zly-identyfikator"
```

Identyfikator bez kropki, z myślnikiem albo z członem zaczynającym się cyfrą zostaje odrzucony; flaga
`--skip-appid-validation` istnieje, ale Gradle i Google Play i tak go nie przyjmą.

### Budowa APK debug

```bash przepis
# limit: 600
mkdir www && echo '<!doctype html><h1>APK</h1>' > www/index.html
echo '{"name":"apk","version":"1.0.0","private":true}' > package.json
capacitor init "Apk" pl.danaco.apk --web-dir www >/dev/null
npm install --prefer-offline --no-audit --no-fund @capacitor/core@8.5.3 @capacitor/android@8.5.3 >/dev/null 2>&1
capacitor add android >/dev/null 2>&1
"$SKILL_DIR/scripts/cap-apk.sh" . debug 2>/dev/null | tail -1
unzip -l android/app/build/outputs/apk/debug/app-debug.apk | grep -c 'assets/public/index.html'
# oczekiwane: app/build/outputs/apk/debug/app-debug.apk
# oczekiwane: 1
```

## Wydanie (APK albo AAB podpisane)

```bash
capacitor build android --androidreleasetype AAB --keystorepath wydanie.jks \
  --keystorepass "$HASLO_KS" --keystorealias wydanie --keystorealiaspass "$HASLO_KS"
```

Klucz wydania twórz `keytool -genkeypair -v -keystore wydanie.jks -alias wydanie -keyalg RSA -keysize 2048 -validity 10000`
i przechowuj poza repozytorium projektu — utrata klucza blokuje aktualizacje w Google Play (chyba że
aplikacja korzysta z Play App Signing). Hasła podawaj zmiennymi, nie wpisuj ich do skryptów.
Uruchomienie na urządzeniu: `capacitor run android --target <id>` (lista: `--list`) wymaga urządzenia
w `adb devices` albo emulatora (`android-emulator`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| w aplikacji stara wersja strony | zmieniono kod, nie zbudowano strony albo pominięto `sync` | build strony, potem `capacitor sync android` |
| `could not find the web assets directory` | `webDir` nie istnieje | zbuduj stronę albo popraw `webDir` w `capacitor.config.json` |
| Gradle: `SDK location not found` przy własnym `./gradlew` | brak `ANDROID_HOME` poza nakładką | `scripts/cap-apk.sh` albo ustaw zmienne jak w tabeli |
| ostrzeżenie `SDK XML version 4` | starsze narzędzia wiersza poleceń SDK | nieszkodliwe, budowa przechodzi |
| biały ekran, w logu `net::ERR_CLEARTEXT` | zapytania `http://` z aplikacji | HTTPS; `server.cleartext: true` w konfiguracji tylko do testów |
| routing SPA zwraca 404 po odświeżeniu | ścieżki absolutne od innej bazy | `base: './'` w Vite albo router z historią hash |

## Pliki paczki

- `scripts/cap-apk.sh` — buduje APK debug albo release z `android/` projektu ze zmiennymi serwera
  i limitem wątków; używaj zamiast ręcznego `./gradlew`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `capacitor` · danaco-id-1248 · plik `SKILL.md`
