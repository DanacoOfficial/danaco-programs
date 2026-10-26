---
skill: idevice-id
danaco-id: danaco-id-0942
program: idevice_id
plik: references/przeplywy-z-urzadzeniem.md
temat: "Przepływy z podłączonym iPhone'em: parowanie, informacje, dziennik, raporty awarii, kopia zapasowa i pliki aplikacji"
---
# Przepływy z urządzeniem

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy `scripts/stan-srodowiska.sh` zwraca `gotowe`, czyli serwer widzi iPhone'a lub
iPada. Składnia pochodzi z `--help` każdego narzędzia (libimobiledevice 1.4.0); na tym serwerze nie
wykonano jej na sprzęcie, więc przy pierwszym użyciu sprawdzaj wynik krok po kroku.

## Parowanie

```bash
idevice_id -l                       # UDID podłączonych urządzeń
idevicepair -u UDID pair            # telefon pokazuje okno „Zaufaj temu komputerowi”
idevicepair -u UDID validate        # potwierdzenie parowania
```

`idevicepair unpair` cofa zaufanie. Parowanie sieciowe (`-w`) działa tylko dla Apple TV.

## Informacje o urządzeniu

```bash
ideviceinfo -u UDID -s                                        # pełny zrzut bez automatycznego parowania
ideviceinfo -u UDID -q com.apple.mobile.battery               # stan baterii
ideviceinfo -u UDID -k ProductVersion                         # pojedynczy klucz
ideviceinfo -u UDID -x > urzadzenie.plist                     # format plist do dalszego przetwarzania
```

Znane domeny wypisuje `ideviceinfo --help` (m.in. `com.apple.disk_usage`, `com.apple.mobile.battery`).

## Dziennik na żywo i raporty awarii

```bash
idevicesyslog -u UDID -x -o dziennik.log -m MojaAplikacja &   # filtr po napisie, plik wyjściowy
idevicesyslog -u UDID pidlist                                  # procesy na urządzeniu
mkdir -p raporty && idevicecrashreport -u UDID -e -k raporty   # -e wyodrębnia .crash, -k nie usuwa z urządzenia
```

Dziennik zatrzymuj sygnałem po numerze procesu, który uruchomiłeś; `-x` kończy dziennik po odłączeniu
urządzenia. `idevicecrashreport` bez `-k` usuwa raporty z urządzenia po skopiowaniu.

## Kopia zapasowa

```bash
mkdir -p kopia
idevicebackup2 -u UDID backup --full kopia
idevicebackup2 -u UDID info kopia
idevicebackup2 -u UDID unback kopia      # rozpakowanie do kopia/_unback_/
```

`restore` nadpisuje dane na urządzeniu; wykonuj go tylko na polecenie właściciela urządzenia.
Hasło zaszyfrowanej kopii podawaj zmienną `BACKUP_PASSWORD`.

## Pliki aplikacji (FUSE)

```bash
ifuse --list-apps -u UDID                                # aplikacje z udostępnianiem plików
mkdir -p montaz
ifuse --documents com.firma.Aplikacja montaz -u UDID
cp -r montaz/. wyciagniete/
fusermount -u montaz
```

`--container APPID` montuje całą piaskownicę aplikacji, `--root` cały system plików (tylko urządzenie
po jailbreaku).

## Diagnostyka i zegar

```bash
idevicediagnostics -u UDID diagnostics WiFi    # typy: All, WiFi, GasGauge, NAND
idevicedate -u UDID                             # data urządzenia
```

`idevicediagnostics shutdown`, `restart` i `sleep` wyłączają lub restartują urządzenie. `idevicedate --set`
działa na iOS 6 i nowszych tylko w kreatorze przed aktywacją.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `idevice-id` · danaco-id-0942 · plik `references/przeplywy-z-urzadzeniem.md`
