---
name: capacitor
description: "Prowadzi istniejącą aplikację web (Vite, React, Vue, Svelte, statyczna PWA) do natywnej aplikacji Android w Capacitor 8 tak, by nie wyglądała jak strona w ramce: decyzja Capacitor, expo-nowy, flutter albo bubblewrap, capacitor.config, cap add android i sync, wtyczki oficjalne (kamera, pliki, powiadomienia, ekran startowy, przycisk wstecz) z minimum uprawnień w AndroidManifest, ikony i splash z jednego znaku, obszary bezpieczne i tryb ciemny, podgląd w szerokości telefonu z oceną i arkuszem, budowa APK debug i AAB release z podpisem kluczem próbnym, pomiar czasu i rozmiaru, kontrola aapt2 i apkanalyzer. Używaj zawsze, gdy zadanie brzmi: zrób z tej strony aplikację na Androida, opakuj PWA w APK lub AAB, dodaj platformę android, zsynchronizuj stronę z aplikacją, ikona i ekran startowy, uprawnienia aplikacji, zbuduj i sprawdź APK, także gdy użytkownik nie wymienia Capacitora."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1248
  program: capacitor
  dziedzina: mobilne
  plik: SKILL.md
  wersja-programu: "8.5.3"
---

# capacitor — strona web jako aplikacja Android, która wygląda jak aplikacja

Capacitor to cienka natywna powłoka (WebView): katalog `webDir` trafia do `android/app/src/main/assets/public`,
a projekt `android/` buduje się Gradle. Model Claude robi z tego poprawny plik: `init`, `add android`, `assembleDebug`.
Taka aplikacja się instaluje i zdradza się od razu: ikona domyślna, tekst pod paskiem stanu, biały błysk w trybie
ciemnym, uprawnienia „na zapas” dociągnięte przez wtyczki, podpis kluczem debug i nikt nie widział jej na ekranie.
Ta paczka uczy pętli z pomiarem: **decyzja → koncepcja → szkielet → podgląd w szerokości telefonu obejrzany →
wtyczki z minimum uprawnień → ikony z jednego znaku → budowa z liczbami → kontrola pakietu**.

## Jak myśleć o zadaniu

1. **Najpierw sprawdź, czy Capacitor to właściwa droga** (pięć pytań w `references/wybor-technologii.md`): strona
   już istnieje i ma działać offline z API urządzenia — tak; PWA pod publicznym HTTPS bez potrzeby offline — `bubblewrap`;
   iOS albo interfejs z animacjami 60 fps — `expo-nowy`, `eas`, `flutter`.
2. **Aplikacja to jedna akcja na dzień użytkownika**, nie menu strony. Hook wymaga przeglądu galerii wzorców przed
   pracą wizualną: `wzorce-przegladaj arkusz -k interfejsy-aplikacji` (i `-k ikony-aplikacji` dla znaku), Read na każdy
   arkusz, trzy cechy i trzy banały na piśmie (`references/wyglad-w-aplikacji.md`).
3. **Wygląd na telefonie mierzysz i oglądasz**: `scripts/podglad-telefonu.mjs` robi 6 zrzutów (3 telefony × jasny i
   ciemny) z symulowanymi paskami systemowymi, liczy cele dotyku, kontrast, przepełnienia i treść pod paskami, składa
   arkusz PNG. Arkusz oglądasz Readem; liczba usterek ma być 0.
4. **Uprawnienia to koszt**: zadeklaruj najmniej, a po budowie przeczytaj uprawnienia z pakietu (`kontrola-apk.sh`),
   bo wtyczki dokładają własne (`SCHEDULE_EXACT_ALARM` wymaga uzasadnienia w sklepie).
5. **Sztywna kolejność**: build strony → `capacitor sync android` → budowa. Pominięty `sync` daje starą stronę bez błędu.
6. **Raport z liczbami**: czas i rozmiar każdej budowy, lista uprawnień, co sprawdzono, czego nie (telefonu serwer nie ma).

## Na tym serwerze

| Element | Wartość (sprawdzone 11.10.2026) |
|---|---|
| polecenie | `capacitor` → `/danaco-nexus/danaco-programs/bin/capacitor` (CLI 8.5.3; w dokumentacji Ionic: `npx cap`) |
| wtyczki w pamięci npm | camera 8.2.5, filesystem 8.1.4, local-notifications 8.3.1, splash-screen 8.0.2, app 8.1.2, status-bar 8.0.4 (instalacja bez sieci: `--prefer-offline`) |
| Android | `ANDROID_HOME=/danaco-nexus/danaco-programs/kod/android/sdk` (build-tools 35 i 36, `apkanalyzer`, `aapt2`), JDK 21; `minSdk` 24, `targetSdk` 36 w szablonie |
| Gradle | wrapper projektu 8.14.3; pierwsza budowa na koncie dociąga zależności (3–5 min przy obciążonym serwerze), kolejne 30–60 s |
| iOS | brak (wymaga macOS i Xcode); budowa iOS: `eas` |
| urządzenie i emulator | serwer nie ma telefonu ani KVM; podgląd: Playwright w szerokości telefonu, emulator: `android-emulator` |

Budowa Gradle to ciężka próba: w pracy zleconej przez `ciezka-proba.sh`, inaczej `nice -n 10`, jedna naraz. Skrypt
`buduj.sh` używa `--no-daemon`, więc po budowie nie zostaje proces Gradle; własne `./gradlew` zatrzymuj po PID.

## Przepływ w skrócie

| # | Krok | Plik |
|---|---|---|
| 0 | decyzja o technologii, przegląd wzorców, karta koncepcji | `references/wybor-technologii.md`, `references/wyglad-w-aplikacji.md` |
| 1 | `scripts/szkielet-aplikacji.sh KATALOG appId "Nazwa"` (albo `init`, `npm i`, `add android` ręcznie) | `references/konfiguracja-i-synchronizacja.md` |
| 2 | strona do telefonu: `viewport-fit=cover`, obszary bezpieczne, tryb ciemny, dotyk, wstecz | `references/wyglad-w-aplikacji.md` |
| 3 | `scripts/podglad-telefonu.mjs`, Read na `arkusz.png`, poprawki do 0 usterek | `references/kontrola-wyniku.md` |
| 4 | wtyczki i uprawnienia, zgody przy użyciu | `references/wtyczki-i-uprawnienia.md` |
| 5 | `scripts/ikony-z-znaku.mjs` i `capacitor-assets`, obejrzenie ikony | `references/ikony-i-ekran-startowy.md` |
| 6 | `scripts/kontrola-projektu.py --wydanie` | `references/kontrola-wyniku.md` |
| 7 | `scripts/buduj.sh KATALOG wszystko` (APK debug, AAB i APK release z kluczem próbnym) | `references/budowa-i-wydanie.md` |
| 8 | `scripts/kontrola-apk.sh`, `bundletool validate` | `references/kontrola-wyniku.md` |
| 9 | lista przed oddaniem i raport | `references/bledy-typowe-agenta.md` |

## Przepisy

### Szkielet projektu, kontrola konfiguracji i synchronizacja

```bash przepis
# limit: 300
D=$PWD/proj
$SKILL_DIR/scripts/szkielet-aplikacji.sh "$D" pl.danaco.sklep "Sklep Kawowy" | grep -o 'gotowe: .*Capacitor 8.5.3'
python3 -I $SKILL_DIR/scripts/kontrola-projektu.py "$D" | tail -1
ls "$D"/android/app/src/main/res/mipmap-anydpi-v26
echo '<p>wersja 2</p>' >> "$D/www/index.html"
(cd "$D" && capacitor sync android >/dev/null 2>&1)
grep -c 'wersja 2' "$D/android/app/src/main/assets/public/index.html"
grep -o '"appId": "[^"]*"' "$D/capacitor.config.json"
# oczekiwane: Capacitor 8.5.3
# oczekiwane: wynik: 0 błędów, 0 uwag
# oczekiwane: ic_launcher.xml
# oczekiwane: 1
# oczekiwane: "appId": "pl.danaco.sklep"
```

Szkielet zakłada stronę wzorcową (dziennik wizyt), wtyczki w wersji CLI, ikony i splash jasny/ciemny z jednego
znaku, podpis wydania ze zmiennych środowiskowych i manifest bez `SCHEDULE_EXACT_ALARM` i bez kopii zapasowej.

### Kontrola projektu łapie typowe wady

```bash przepis
mkdir www && echo '<!doctype html><meta name="viewport" content="width=device-width, viewport-fit=cover"><p>x</p><script>fetch("http://api.firma.pl/dane")</script>' > www/index.html
echo '{"name":"zly","version":"1.0.0","private":true,"dependencies":{"@capacitor/core":"8.5.3","@capacitor/android":"8.4.0","@capacitor/camera":"7.0.0"}}' > package.json
echo '{"appId":"Zle-Id","appName":"Zly","webDir":"www","server":{"url":"http://192.168.1.5:5173","cleartext":true}}' > capacitor.config.json
kod=0; python3 -I $SKILL_DIR/scripts/kontrola-projektu.py . --wydanie > w.txt || kod=$?
echo "kod $kod"
grep -o 'appId[^:]*:' w.txt; grep -o 'server.url=' w.txt; grep -o 'inna wersja główna' w.txt; grep -o 'bez env(safe-area-inset' w.txt; grep -o 'adresy http:// w stronie' w.txt
# oczekiwane: kod 1
# oczekiwane: appId 'Zle-Id':
# oczekiwane: server.url=
# oczekiwane: inna wersja główna
# oczekiwane: bez env(safe-area-inset
# oczekiwane: adresy http:// w stronie
```

### Ikony i ekran startowy z jednego znaku

```bash przepis
# limit: 180
node $SKILL_DIR/scripts/ikony-z-znaku.mjs $SKILL_DIR/assets/szablon-aplikacji/ikony/znak.svg assets | tr '\n' ' '
mkdir -p android/app/src/main/res
capacitor-assets generate --android 2>&1 | grep -o 'android: [0-9]* generated' 
test -f android/app/src/main/res/drawable-port-night-xxxhdpi/splash.png && echo "splash nocny jest"
test -f android/app/src/main/res/mipmap-xxxhdpi/ic_launcher.png && echo "ikona pełna jest"
# oczekiwane: icon-foreground.png	1024x1024
# oczekiwane: splash-dark.png	2732x2732
# oczekiwane: splash nocny jest
# oczekiwane: ikona pełna jest
```

### Podgląd w szerokości telefonu z oceną

```bash przepis
# limit: 240
node $SKILL_DIR/scripts/podglad-telefonu.mjs $SKILL_DIR/assets/szablon-aplikacji/www --wyniki podglad | grep -c 'czysto'
test -s podglad/arkusz.png && echo "arkusz jest"
mkdir zla && cp $SKILL_DIR/assets/szablon-aplikacji/www/index.html zla/ && echo 'body{margin:0;color:#aaa;background:#fff}button{height:30px;font-size:10px}' > zla/styl.css
echo "document.body.innerHTML='<p>Szary tekst</p><button>Mały</button>'" > zla/aplikacja.js
kod=0; node $SKILL_DIR/scripts/podglad-telefonu.mjs zla --wyniki podglad-zly > zly.txt || kod=$?
echo "kod $kod"; grep -o -m1 'kontrast [0-9.]* (min 4.5)' zly.txt
# oczekiwane: 6
# oczekiwane: arkusz jest
# oczekiwane: kod 1
# oczekiwane: kontrast
```

### Budowa APK debug i kontrola pakietu

```bash przepis
# limit: 900
$SKILL_DIR/scripts/szkielet-aplikacji.sh "$PWD/proj" pl.danaco.apk "Apk" >/dev/null
$SKILL_DIR/scripts/buduj.sh proj debug | tail -1 | cut -f1,4
$SKILL_DIR/scripts/kontrola-apk.sh proj/android/app/build/outputs/apk/debug/app-debug.apk | grep -E '^strona|^sdk'
# oczekiwane: apk-debug	android/app/build/outputs/apk/debug/app-debug.apk
# oczekiwane: strona:   assets/public/index.html w pakiecie
# oczekiwane: sdk:      minSdk 24, targetSdk 36
```

### Identyfikator aplikacji — walidacja przed `init`

```bash przepis
mkdir www && echo '<h1>B</h1>' > www/index.html
if capacitor init "B" "zly-identyfikator" --web-dir www > wynik.txt 2>&1; then echo przyjeto; else echo "odrzucono, kod $?"; fi
grep -o 'Invalid App ID "[^"]*"' wynik.txt
# oczekiwane: odrzucono, kod 1
# oczekiwane: Invalid App ID "zly-identyfikator"
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| w aplikacji stara wersja strony | brak builda strony albo `sync` | build, `capacitor sync android`, `grep` w `assets/public` |
| tekst pod paskiem stanu albo przyciski pod paskiem gestów | edge-to-edge od Androida 15; `viewport-fit=cover` bez odstępów | `references/wyglad-w-aplikacji.md` |
| `capacitor-assets` kończy z 0, a ikon brak | brak plików wejściowych w `assets/` | `scripts/ikony-z-znaku.mjs`, policz pliki w `res/` |
| w pakiecie `SCHEDULE_EXACT_ALARM` | dociągnięte przez wtyczkę powiadomień | `tools:node="remove"` w manifeście |
| `SDK location not found` przy własnym `./gradlew` | brak zmiennych poza nakładką | `scripts/buduj.sh` |
| `Invalid App ID` | myślnik, brak kropki, człon od cyfry | odwrócona domena małymi literami |
| wydanie podpisane kluczem debug | brak `signingConfig` w `release` | `KS_PLIK`, `KS_HASLO`, `KS_ALIAS`; `kontrola-apk.sh --wydanie` |
| biały ekran, `ERR_CLEARTEXT_NOT_PERMITTED` | `http://` z `https://localhost` | HTTPS w API |

Pełna tabela objawów: `references/diagnoza.md`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/przeplyw-pracy.md` | na początku zadania: kolejność kroków, pętla wariantów, gdzie model kończy za wcześnie |
| `references/wybor-technologii.md` | decyzja Capacitor, expo-nowy, flutter, bubblewrap; zmierzone rozmiary |
| `references/konfiguracja-i-synchronizacja.md` | `capacitor.config.json`, `appId`, `webDir`, serwer dev, `sync`, wersje |
| `references/wtyczki-i-uprawnienia.md` | wtyczki oficjalne, minimum uprawnień, zgody w czasie pracy, powiadomienia |
| `references/wyglad-w-aplikacji.md` | koncepcja ekranu, edge-to-edge, obszary bezpieczne, tryb ciemny, dotyk, wstecz, klawiatura |
| `references/ikony-i-ekran-startowy.md` | znak ikony, strefa bezpieczna, splash jasny i ciemny, ikona powiadomienia |
| `references/budowa-i-wydanie.md` | APK i AAB, podpis, klucz próbny i klucz przesyłania, pomiary czasu i rozmiaru |
| `references/kontrola-wyniku.md` | `aapt2`, `apkanalyzer`, `bundletool`, podgląd Playwright, emulator, progi |
| `references/bledy-typowe-agenta.md` | po pierwszej wersji: 28 błędów i lista przed oddaniem |
| `references/diagnoza.md` | objaw, przyczyna, naprawa |
| `references/przyklad-dziennik-wizyt.md` | pełna pętla na jednej aplikacji: zlecenie, decyzje, wyniki, ocena |
| `scripts/szkielet-aplikacji.sh` | założenie projektu ze strony wzorcowej, wtyczkami, ikonami, manifestem i podpisem |
| `scripts/podglad-telefonu.mjs` | zrzuty 3 telefonów w 2 trybach, pomiar usterek, arkusz PNG |
| `scripts/ikony-z-znaku.mjs` | pliki wejściowe `capacitor-assets` z jednego znaku SVG |
| `scripts/kontrola-projektu.py` | statyczna kontrola konfiguracji, wersji, strony i manifestu przed budową |
| `scripts/buduj.sh` | APK debug, AAB i APK release z pomiarem czasu i rozmiaru, klucz próbny w `$TMPDIR` |
| `scripts/kontrola-apk.sh` | pakiet, SDK, uprawnienia wobec listy, rozmiar, strona w pakiecie |
| `assets/szablon-aplikacji/www/index.html` | strona wzorcowa: `viewport-fit=cover`, `color-scheme`, `theme-color` dla obu trybów, pasek dolny |
| `assets/szablon-aplikacji/www/styl.css` | paleta jasna i ciemna jako zmienne, odstępy z `env()` i `--safe-area-inset-*`, osadzony krój, ruch z `prefers-reduced-motion` |
| `assets/szablon-aplikacji/www/aplikacja.js` | logika wzorcowa: wtyczki przez `Capacitor.Plugins`, zgody po akcji, komunikaty w przeglądarce, przycisk wstecz |
| `assets/szablon-aplikacji/www/czcionki/figtree.ttf` | krój zmienny osadzony w aplikacji (polskie znaki) |
| `assets/szablon-aplikacji/ikony/znak.svg` | wzorcowy znak: źródło ikon i ekranu startowego |

## Odesłania do sąsiednich programów

| Potrzeba | Program |
|---|---|
| PWA pod HTTPS jako Trusted Web Activity | `bubblewrap` |
| nowa aplikacja React Native, budowa iOS | `expo-nowy`, `eas` |
| własny interfejs natywny | `flutter` |
| budowa strony przed `sync` | `vite` |
| podpis, wyrównanie, metadane APK | `adb` (aapt2, apksigner, zipalign), `keytool` |
| AAB: walidacja, uniwersalny APK, rozmiar pobrania | `bundletool` |
| test na urządzeniu | `android-emulator`, `adb`, `scrcpy`, testy UI `maestro` |
| zrzut i ocena strony | `playwright`, `lighthouse` |
| wydanie do sklepu | `fastlane` |
| zrzuty do sklepu | `open-screenshot-generator` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `capacitor` · danaco-id-1248 · plik `SKILL.md`
