---
name: appium
description: "Appium 3.8.0 z sterownikiem UiAutomator2 8.7.0 to serwer WebDriver do automatyzacji i testów E2E aplikacji Android: sesje z capabilities, selektory accessibility id i UiSelector, klient webdriverio lub Python, diagnostyka doctor. Używaj zawsze, gdy aplikacja Android ma być testowana kodem (kliknięcia, wpisywanie, asercje, zrzuty) na telefonie lub emulatorze widocznym w adb devices. Sesja bez urządzenia kończy się błędem po 20 s. Przepływy w YAML bez kodu to maestro, strony w przeglądarce to playwright."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1001
  program: appium
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "3.8.0"
---

# appium

Appium to serwer protokołu WebDriver, który tłumaczy polecenia testu („kliknij”, „wpisz”, „odczytaj element”) na
natywną automatyzację Androida (UiAutomator2, przez `adb`). Sam nie dostarcza urządzenia: potrzebny jest telefon
lub emulator widoczny w `adb devices`. Na tym serwerze działa serwer, sterownik i diagnostyka, ale nie ma urządzenia,
więc sesji z aplikacją tu nie utworzysz. Poniższe przepisy sprawdzają wszystko, co da się sprawdzić bez sprzętu.

## Na tym serwerze

| Element | Stan (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `appium` 3.8.0 → `/danaco-nexus/danaco-programs/bin/appium` |
| sterownik | `uiautomator2@8.7.0` (`appium driver list --installed`) |
| `APPIUM_HOME` | kopia środowiska w `$XDG_CACHE_HOME/appium`, tworzona przy pierwszym uruchomieniu |
| Android SDK, Java | `ANDROID_HOME` i `JAVA_HOME` ustawia nakładka; `adb` 1.0.41 |
| urządzenie | brak telefonu i emulatora (emulator wymaga KVM i nie jest zainstalowany) |
| serwer | `appium server --address 127.0.0.1 --port PORT`; domyślnie nasłuchuje na `0.0.0.0` |
| sesja bez urządzenia | błąd `Could not find a connected Android device in 20000ms` po ok. 21 s |
| `doctor` | `appium driver doctor uiautomator2` zgłasza 1 wymaganą poprawkę (brak `emulator`), kod 1 |

## Droga do pierwszego testu z urządzeniem

1. `adb devices -l` — urządzenie ma stan `device` (debugowanie USB włączone, klucz zaakceptowany).
2. `scripts/serwer-appium.sh start` — serwer na wolnym porcie, tylko na pętli zwrotnej.
3. Klient (`webdriverio`, Python `Appium-Python-Client`) łączy się z `http://127.0.0.1:PORT` i podaje capabilities
   (`references/sessions-and-capabilities.md`): `platformName: Android`, `appium:automationName: UiAutomator2`, `appium:udid`,
   `appium:app` albo `appium:appPackage` z `appium:appActivity`.
4. Selektory: `~accessibility-id` (najstabilniejszy), `android=new UiSelector()…`, `id` zasobu; hierarchię widoków czytaj
   `getPageSource()`.
5. Po teście zamknij sesję i serwer: `scripts/serwer-appium.sh stop PID`.

## Przepisy

### Wersja i sterownik

```bash przepis
appium --version
appium driver list --installed 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -o 'uiautomator2@8.7.0'
# oczekiwane: 3.8.0
# oczekiwane: uiautomator2@8.7.0
```

### Diagnostyka środowiska

```bash przepis
appium driver doctor uiautomator2 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E 'ANDROID_HOME is set|JAVA_HOME is set|1 required fix needed' || true
# oczekiwane: ANDROID_HOME is set
# oczekiwane: JAVA_HOME is set
# oczekiwane: 1 required fix needed
```

Brakujący `emulator` jest wymagany przez sterownik, więc `doctor` kończy się kodem 1 także bez urządzenia fizycznego.
Brak `bundletool.jar` i GStreamera jest opcjonalny.

### Serwer odpowiada na /status i odrzuca sesję bez platformName

```bash przepis
bash "$SKILL_DIR/scripts/serwer-appium.sh" start > serwer.txt
PORT=$(sed -n 's/^port: //p' serwer.txt)
PID=$(sed -n 's/^pid: //p' serwer.txt)
curl -s "http://127.0.0.1:$PORT/status" | jq -r '.value.ready'
bash "$SKILL_DIR/scripts/serwer-appium.sh" sesja "$PORT" '{"appium:automationName":"UiAutomator2"}' | head -1
bash "$SKILL_DIR/scripts/serwer-appium.sh" stop "$PID"
# oczekiwane: true
# oczekiwane: 'platformName' is required to be present
# oczekiwane: serwer zatrzymany
```

### Brak urządzenia rozpoznasz po czasie i komunikacie

```bash przepis
# limit: 120
bash "$SKILL_DIR/scripts/serwer-appium.sh" start > serwer.txt
PORT=$(sed -n 's/^port: //p' serwer.txt)
PID=$(sed -n 's/^pid: //p' serwer.txt)
bash "$SKILL_DIR/scripts/serwer-appium.sh" sesja "$PORT" '{"platformName":"Android","appium:automationName":"UiAutomator2","appium:deviceName":"proba"}' | head -1
bash "$SKILL_DIR/scripts/serwer-appium.sh" stop "$PID" > /dev/null
# oczekiwane: Could not find a connected Android device in 20000ms
```

Błąd walidacji (brak `platformName`) przychodzi w ułamku sekundy i dotyczy skryptu klienta. Poprawne capabilities bez
urządzenia czekają ok. 20 s i oznaczają stan środowiska.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Could not find a connected Android device in 20000ms` | brak urządzenia w `adb devices` | podłącz telefon lub emulator; bez sprzętu zakończ na diagnostyce |
| klient wisi wielokrotność 20 s | domyślne ponawianie sesji (`webdriverio`) | `connectionRetryCount: 0` w testach środowiska |
| port 4723 zajęty | inna sesja lub agent | `--port` wolny i zatrzymanie serwera po teście |
| serwer widoczny z sieci | domyślne `0.0.0.0` | zawsze `--address 127.0.0.1` |
| `doctor` kończy się kodem 1 | brak `emulator` (wymagany) | to stan serwera; nie obchodź, zgłoś brak urządzenia |
| `No package.json could be found for "uiautomator2" driver` | nieaktualna ścieżka w `extensions.yaml` kopii środowiska | ścieżka poprawiona we wzorcu; stara kopia konta: zamień `/danaco/programy/` na `/danaco-nexus/danaco-programs/` w `$XDG_CACHE_HOME/appium/node_modules/.cache/appium/extensions.yaml` |
| równoległe sesje kolidują | ten sam `systemPort` lub urządzenie | osobny `appium:systemPort` i `appium:udid` na sesję |
| `adb` zostaje w tle | demon uruchomiony przy pierwszym użyciu | `adb kill-server`, gdy nikt inny z niego nie korzysta |
| sterowniki chcą się instalować w `~` | `APPIUM_HOME` poza pamięcią konta | nie instaluj sterowników; tylko `uiautomator2` jest dostępny |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/sessions-and-capabilities.md` | capabilities, selektory, przykłady klienta webdriverio i Pythona, czekanie na elementy |
| `references/device-and-diagnosis.md` | wymagania sprzętowe, emulator, równoległe sesje, nagrywanie, błędy sesji |
| `scripts/serwer-appium.sh` | start serwera na wolnym porcie (pętla zwrotna), odczyt statusu, sesja próbna curl, zatrzymanie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `appium` · danaco-id-1001 · plik `SKILL.md`
