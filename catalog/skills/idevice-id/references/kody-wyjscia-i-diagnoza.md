---
skill: idevice-id
danaco-id: danaco-id-0942
program: idevice_id
plik: references/kody-wyjscia-i-diagnoza.md
temat: "Komunikaty i kody wyjścia rodziny libimobiledevice bez urządzenia oraz diagnoza usbmuxd i USB"
---
# Kody wyjścia i diagnoza

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy polecenie rodziny kończy się błędem i trzeba odróżnić brak demona, brak
urządzenia i awarię programu, albo gdy piszesz skrypt sprawdzający wyniki tych poleceń.

## Zachowanie bez urządzenia i bez demona (zmierzone 10.10.2026)

| Polecenie | Komunikat | Kod |
|---|---|---|
| `idevice_id -l`, `idevice_id -n` | `ERROR: Unable to retrieve device list!` | 255 |
| `ideviceinfo` | `ERROR: No device found!` | 255 |
| `idevicedate` | `No device found.` | 255 |
| `idevicepair validate` | `No device found.` | 1 |
| `idevicesyslog` | `No device found. Plug in a device or pass UDID with -u to wait …` | 1 |
| `ideviceimagemounter list` | `No device found.` | 1 |
| `idevicecrashreport KATALOG_ISTNIEJĄCY` | komunikat o braku urządzenia | 1 lub 255 |
| `idevicecrashreport KATALOG_BRAKUJĄCY` | `ERROR: Directory '…' does not exist.` | 1 |
| `idevicepair list` | pusta lista | 0 |
| `idevicepair systembuid` | brak komunikatu (awaria SIGSEGV) | 139 |
| `idevicediagnostics diagnostics` | brak komunikatu (awaria SIGSEGV) | 139 |

Wnioski do skryptów:

- Warunek gotowości to `idevice_id -l` z niepustym wyjściem i kodem 0.
- Każde polecenie ma własną interpretację kodów; nie używaj jednego sprawdzenia `$? -ne 0` dla całej rodziny.
- Kod 139 przy `systembuid` i `diagnostics` oznacza brak demona, nie błąd w skrypcie.
- `idevicepair list` czyta lokalne rekordy parowania, więc jego sukces nie dowodzi gotowości środowiska.

## Diagnoza demona i USB

```bash
pgrep -x usbmuxd          # proces demona (brak wyniku = brak demona)
ls -l /var/run/usbmuxd    # gniazdo; samo istnienie pliku nie dowodzi, że demon działa
lsusb | grep -i apple     # czy jądro widzi urządzenie; brak wpisu = kabel, port albo zaufanie
```

Uruchomienie `usbmuxd`, reguły udev i dostęp do USB wymagają uprawnień administratora; na tym serwerze są
poza zakresem zwykłego konta, więc zgłoś brak demona właścicielowi zamiast go obchodzić.

## Gdy urządzenie jest, a wynik mimo to błędny

1. Ekran odblokowany, wyświetlone okno „Zaufaj” zaakceptowane (`idevicepair validate` kod 0).
2. Jedno urządzenie na raz albo jawne `-u UDID`.
3. `-d` (debug) pokazuje komunikację z `usbmuxd` — dodaj do polecenia, gdy komunikat jest niejasny.
4. Wersja iOS nowsza niż biblioteka: niektóre usługi (obraz dewelopera dla iOS 17 i nowszych) wymagają
   nowszej libimobiledevice; sprawdź `idevice_id --version`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `idevice-id` · danaco-id-0942 · plik `references/kody-wyjscia-i-diagnoza.md`
