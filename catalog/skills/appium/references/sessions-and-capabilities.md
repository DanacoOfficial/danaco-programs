---
skill: appium
danaco-id: danaco-id-1001
program: appium
plik: references/sessions-and-capabilities.md
temat: "Capabilities sesji UiAutomator2, selektory elementów i przykłady klienta webdriverio oraz Pythona"
---
# Sesje i capabilities

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy piszesz test aplikacji Android dla Appium: dobierasz capabilities, selektory i klienta.
Przykłady poniżej pochodzą z dokumentacji Appium 3 i sterownika UiAutomator2; na tym serwerze nie były wykonane na
urządzeniu, bo go nie ma. Sprawdzony jest serwer, walidacja capabilities i błąd braku urządzenia.

## Capabilities

| Capability | Znaczenie |
|---|---|
| `platformName: Android` | wymagane; brak daje natychmiastowy błąd `'platformName' is required to be present` |
| `appium:automationName: UiAutomator2` | wybór zainstalowanego sterownika |
| `appium:udid` | konkretne urządzenie z `adb devices -l` (konieczne przy kilku urządzeniach) |
| `appium:app` | ścieżka do APK instalowanego na początku sesji |
| `appium:appPackage`, `appium:appActivity` | uruchomienie już zainstalowanej aplikacji (szybsze przy wielu testach) |
| `appium:noReset`, `appium:fullReset` | zachowanie lub usunięcie danych i aplikacji między sesjami |
| `appium:autoGrantPermissions` | automatyczne przyznanie uprawnień |
| `appium:systemPort` | port komunikacji sterownika z urządzeniem; unikalny dla każdej równoległej sesji |
| `appium:newCommandTimeout` | sekundy bez polecenia, po których serwer kończy sesję (domyślnie 60) |

## Selektory

| Strategia | Przykład | Uwagi |
|---|---|---|
| accessibility id | `~przycisk-logowania` | najstabilniejszy; w kodzie aplikacji `contentDescription` lub `testTag` |
| id zasobu | `id=pl.firma.app:id/login` | wymaga pełnej nazwy zasobu |
| UiSelector | `android=new UiSelector().text("Zaloguj")` | także `textContains`, `resourceId`, `scrollable(true)` |
| xpath | `//android.widget.Button[@text='Zaloguj']` | najwolniejszy i kruchy; ostatnia deska ratunku |

Hierarchię widoków czytaj z `getPageSource()` (XML), zamiast zgadywać z zrzutu ekranu. Teksty zmieniają się z
językiem aplikacji, więc identyfikatory są odporniejsze niż `text`.

## Klient webdriverio

```js
const { remote } = require('webdriverio');
const przegladarka = await remote({
  hostname: '127.0.0.1', port: PORT, path: '/', connectionRetryCount: 0,
  capabilities: {
    platformName: 'Android',
    'appium:automationName': 'UiAutomator2',
    'appium:udid': UDID,
    'appium:app': '/ścieżka/aplikacja.apk',
    'appium:systemPort': 8201,
  },
});
await przegladarka.$('~przycisk-logowania').click();
await przegladarka.$('android=new UiSelector().text("Panel")').waitForDisplayed({ timeout: 10000 });
await przegladarka.deleteSession();
```

`connectionRetryCount: 0` wyłącza domyślne ponawianie, które przy braku urządzenia mnoży 20-sekundowe oczekiwanie.

## Klient Python

```python
from appium import webdriver
from appium.options.android import UiAutomator2Options

opcje = UiAutomator2Options().load_capabilities({
    "platformName": "Android", "appium:udid": UDID, "appium:app": "/ścieżka/aplikacja.apk",
})
sterownik = webdriver.Remote(f"http://127.0.0.1:{PORT}", options=opcje)
sterownik.find_element("accessibility id", "przycisk-logowania").click()
sterownik.quit()
```

Pakiet `Appium-Python-Client` instaluje się w środowisku projektu; na serwerze zadba o to właściwa dziedzina (python).

## Czekanie i stabilność

Używaj jawnego czekania na element (`waitForDisplayed`, `WebDriverWait`), a nie `sleep`. Animacje i ładowanie sieciowe
wydłużają czas; zaczynaj od 10 s. Po błędzie zapisz `getPageSource()` i zrzut `takeScreenshot()` do raportu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `appium` · danaco-id-1001 · plik `references/sessions-and-capabilities.md`
