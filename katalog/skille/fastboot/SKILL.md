---
name: fastboot
description: "fastboot z Android SDK platform-tools 37.0.1 obsługuje telefon Android w trybie bootloadera przez USB lub sieć: lista urządzeń, odczyt zmiennych (getvar), wgrywanie obrazów partycji (flash, update, flashall), sloty A/B, odblokowanie bootloadera i restart. Używaj, gdy przy serwerze jest urządzenie testowe w trybie fastboot i właściciel poleca odczyt informacji lub wgranie obrazu, oraz gdy polecenie wisi na waiting for any device. Instalację APK i logcat obsługuje adb. flash, erase i unlock kasują dane."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0938
  program: fastboot
  dziedzina: mobilne
  plik: SKILL.md
  wersja-programu: "37.0.1"
---

# fastboot

`fastboot` rozmawia z telefonem Android, który pracuje w bootloaderze, a nie w systemie. Odczyt zmiennych jest
bezpieczny. Wgrywanie obrazów, wymazywanie i odblokowanie bootloadera kasują dane albo zmieniają system, więc
wykonuje się je wyłącznie na wyraźne polecenie właściciela urządzenia, po wskazaniu konkretnego telefonu i obrazu.
Drugi kłopot praktyczny: polecenia bez urządzenia nie kończą się błędem, tylko czekają bez końca.

## Na tym serwerze

| Element | Stan (sprawdzone 10.10.2026) |
|---|---|
| wersja | `fastboot version 37.0.1-15733141` z `/danaco-nexus/danaco-programs/kod/android/sdk/platform-tools/` |
| urządzenie | brak telefonu w trybie fastboot |
| `fastboot devices -l` | pusty wynik, kod 0 |
| `fastboot getvar all` bez urządzenia | `< waiting for any device >` i oczekiwanie bez końca (kod 124 przy `timeout 5`) |
| uprawnienia USB | konto potrzebuje reguł udev; `no permissions` to problem systemu, nie programu |

Wnioski: każde polecenie `fastboot` z `timeout`, a kilka urządzeń wskazuj przez `-s SERIAL`.
Wgrywania obrazów nie wykonano na sprzęcie; składnia pochodzi z `fastboot --help`.

## Podział poleceń

| Rodzaj | Polecenia | Zasada |
|---|---|---|
| odczyt | `devices -l`, `getvar NAZWA`, `getvar all`, `flashing get_unlock_ability` | wolno bez pytania, z `timeout` |
| restart | `reboot`, `reboot bootloader` | zmienia stan telefonu, ale nie kasuje danych |
| zmiana | `flash`, `flashall`, `update`, `boot`, `set_active`, `flash:raw` | tylko na polecenie, po potwierdzeniu partycji i obrazu |
| niszczące | `erase`, `format`, `-w`, `flashing unlock`, `flashing lock`, `oem …`, `wipe-super`, `delete-logical-partition` | kasują dane lub wymuszają wymazanie; tylko na wyraźne polecenie właściciela urządzenia |

Odblokowanie bootloadera wymaga zgody na samym telefonie i zawsze wymazuje dane użytkownika.

## Kolejność bezpiecznej pracy

1. `adb devices` (system działa) albo urządzenie już w bootloaderze; `adb reboot bootloader` przełącza telefon.
2. `scripts/odczyt-urzadzenia.sh` — numer seryjny, model, slot, stan blokady, wersja bootloadera.
3. Zapisz dane z `getvar` w raporcie przed jakąkolwiek zmianą.
4. Przy wgrywaniu: obraz zgodny z modelem (`getvar product`), partycja z `getvar partition-type:NAZWA`, slot (`--slot`), brak `--force` bez uzasadnienia.
5. Po pracy `fastboot reboot` i kontrola, że telefon startuje.

## Przepisy

### Wersja

```bash przepis
fastboot --version | head -1
# oczekiwane: fastboot version 37.0.1
```

### Lista urządzeń bez telefonu

```bash przepis
timeout 5 fastboot devices -l
echo "kod=$?"
# oczekiwane: kod=0
```

### Polecenie bez urządzenia czeka bez końca

```bash przepis
timeout 5 fastboot getvar product 2>&1 || echo "kod=$?"
# oczekiwane: waiting for any device
# oczekiwane: kod=124
```

### Skrypt rozpoznaje brak urządzenia

```bash przepis
bash "$SKILL_DIR/scripts/odczyt-urzadzenia.sh" || echo "kod=$?"
# oczekiwane: brak urządzenia w trybie fastboot
# oczekiwane: kod=1
```

### Polecenia podzielone na odczyt i zmiany

```bash przepis
fastboot --help | grep -oE '^ (devices|getvar|flash|erase|reboot|flashing lock)' | sort -u
# oczekiwane: devices
# oczekiwane: erase
# oczekiwane: getvar
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `< waiting for any device >` | brak telefonu w bootloaderze | `timeout`, kabel, tryb fastboot (`adb reboot bootloader`) |
| `no permissions` | brak reguł udev dla USB | zgłoś administratorowi; nie obchodź |
| kilka urządzeń | fastboot odmawia wyboru | `-s SERIAL` z `fastboot devices` |
| `FAILED (remote: 'Flashing is not allowed in Lock State')` | zablokowany bootloader | odblokowanie (kasuje dane) tylko na polecenie |
| `FAILED (remote: 'unknown command')` | polecenie nieobsługiwane przez bootloader | `getvar all`, fastbootd (`reboot fastboot`) dla partycji logicznych |
| plik za duży | limit rozmiaru pobierania | `-S 256M` (sparse) |
| telefon w pętli po wgraniu | obraz niezgodny lub zły slot | `set_active`, ponowne wgranie właściwego obrazu |
| `--force` | omija kontrole zgodności | tylko z jawnym uzasadnieniem |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/zmienne-i-sloty.md` | odczyt `getvar`, sloty A/B, partycje logiczne i fastbootd, stan blokady |
| `references/wgrywanie-i-odzyskiwanie.md` | kolejność wgrywania obrazu, `update` i `flashall`, odblokowanie, odzyskiwanie po błędzie |
| `scripts/odczyt-urzadzenia.sh` | bezpieczny odczyt informacji z limitem czasu i werdyktem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fastboot` · danaco-id-0938 · plik `SKILL.md`
