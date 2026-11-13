---
skill: nvme
danaco-id: danaco-id-1205
program: nvme
plik: references/uprawnienia-i-bezpieczenstwo.md
temat: "Uprawnienia nvme (co działa bez roota), komunikaty błędów, polecenia niszczące dane i lista kontrolna przed poleceniem spoza odczytu"
---

# Uprawnienia i bezpieczeństwo nvme

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy `nvme` zgłasza `Permission denied`, gdy nie wiesz, czy polecenie zadziała
bez `sudo`, oraz zawsze, gdy zlecenie dotyczy polecenia spoza odczytu (format, sanitize, firmware,
przestrzenie nazw, reset). Plik zawiera listę kontrolną, którą przechodzisz przed takim poleceniem.

## 1. Skąd biorą się uprawnienia

`nvme list`, `list-subsys` i `show-topology` czytają katalog `/sys/class/nvme/` i
`/sys/class/nvme-subsystem/`, które są dostępne dla każdego konta. Wszystkie pozostałe podpolecenia
wysyłają komendę do kontrolera przez `ioctl` na urządzeniu znakowym albo blokowym:

| Urządzenie | Prawa na danaco-nexus | Dostęp konta `danaco-official` |
|---|---|---|
| `/dev/nvme0`, `/dev/nvme1` | `crw------- root root` | brak |
| `/dev/nvme0n1`, `/dev/nvme1n1` | `brw-rw---- root disk` | brak (konto nie jest w grupie `disk`) |
| `/dev/ng0n1`, `/dev/ng1n1` | `crw------- root root` | brak |

Konto `danaco-official` ma `sudo` bez hasła. Nie zmieniaj praw urządzeń, nie dodawaj reguł udev i
nie dopisuj kont do grupy `disk`: grupa daje odczyt i zapis surowych danych z pominięciem praw plików.

## 2. Objawy braku uprawnień

| Polecenie bez roota | Wynik | Kod |
|---|---|---|
| `nvme smart-log /dev/nvme0` | `/dev/nvme0: Permission denied` na stderr i pomoc polecenia | 1 |
| `nvme smart-log /dev/nvme0 -o json` | `{"error":"/dev/nvme0: Permission denied"}` na stdout | 1 |
| `nvme id-ctrl /dev/nvme0` | `Permission denied` i pomoc | 1 |
| `nvme smart-log /dev/nvme0 --dry-run` | `Permission denied` — urządzenie jest otwierane | 1 |
| `nvme list` | pełna lista | 0 |

Skrypt czytający JSON musi sprawdzić klucz `error`; `scripts/ocen-nvme.py` zwraca wtedy
`BŁĄD DANYCH` i kod 3.

## 3. Odczyt bez roota: co da się ustalić

| Informacja | Źródło bez roota |
|---|---|
| lista dysków, model, numer seryjny, firmware | `nvme list` |
| zajętość przestrzeni nazw | `nvme list` (`Usage`) |
| adres PCI, stan ścieżki | `nvme list -v`, `nvme list-subsys` |
| temperatura | `/sys/class/nvme/nvme0/hwmon*/temp1_input`, `sensors` |
| zużycie, zapas, błędy nośnika | niedostępne bez roota |

## 4. Polecenia niszczące i zmieniające stan

| Grupa | Polecenia | Ryzyko |
|---|---|---|
| kasowanie danych | `format`, `sanitize`, `write-zeroes`, `dsm` (deallocate) | nieodwracalna utrata danych |
| zapis danych | `write`, `write-uncor`, `copy`, `io-passthru` | uszkodzenie systemu plików i macierzy |
| firmware | `fw-download`, `fw-commit` | dysk może przestać działać, zmiana zachowania |
| przestrzenie nazw | `create-ns`, `delete-ns`, `attach-ns`, `detach-ns` | znikają urządzenia blokowe i dane |
| ustawienia | `set-feature`, `set-property`, `set-reg`, `lockdown` | zmiana zachowania kontrolera |
| reset | `reset`, `subsystem-reset` | przerwanie I/O pod zamontowanym systemem plików |
| szyfrowanie | `sed initialize`, `security-send` | blokada dostępu do danych |
| testy | `device-self-test` | obciążenie dysku, zmiana stanu |
| dowolne | `admin-passthru` | dowolna komenda, także niszcząca |

`sanitize` po uruchomieniu działa w kontrolerze i nie da się go cofnąć ani zatrzymać restartem
serwera. `format` kasuje całą przestrzeń nazw; na dyskach z szybkim kasowaniem trwa to sekundy.

## 5. Lista kontrolna przed poleceniem spoza odczytu

Wykonujesz polecenie z sekcji 4 tylko na wyraźne polecenie właściciela, po przejściu tej listy:

1. Nazwa urządzenia sprawdzona w `nvme list -v` (model, numer seryjny, adres PCI) — `nvme0` i
   `nvme1` na danaco-nexus mają ten sam model.
2. Ustalono, do których macierzy należy dysk (`cat /proc/mdstat`, `lsblk`); na danaco-nexus każdy
   dysk jest składnikiem RAID0 (`md2`, `md3`, `md5`), więc kasowanie jednego niszczy te macierze.
3. Właściciel dostał opis: co zostanie zmienione albo usunięte i czy da się to cofnąć.
4. Polecenie najpierw z `--dry-run`, żeby zobaczyć komendę.
5. Po wykonaniu: `nvme list`, `sudo nvme smart-log`, `journalctl -k` — stan po zmianie.

## 6. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Permission denied` | brak roota | `sudo` |
| pomoc zamiast wyniku | błąd przed wysłaniem komendy | czytaj pierwszy wiersz komunikatu |
| `/dev/nvme9: No such file or directory` | brak urządzenia | `nvme list` |
| ten sam wynik dla `/dev/nvme0` i `/dev/nvme0n1` | logi kontrolera są dostępne przez oba urządzenia | to nie błąd; w raporcie podawaj kontroler |
| JSON z kluczem `error` | błąd przy `-o json` | sprawdź klucz przed analizą |

## 7. danaco-kvm-gra2

`nvme` nie jest zainstalowany (pakiet `nvme-cli`). Instalacja jest zmianą systemu i wymaga decyzji
właściciela. Bez niej dostępne są dane z sysfs (`model`, `firmware_rev`, `state`, temperatura) przez
`ssh -o BatchMode=yes danaco-kvm-gra2`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `nvme` · danaco-id-1205 · plik `references/uprawnienia-i-bezpieczenstwo.md`
