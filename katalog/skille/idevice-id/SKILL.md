---
name: idevice-id
description: "libimobiledevice 1.4.0: idevice_id wypisuje UDID iPhone'ów i iPadów podłączonych przez USB lub sieć, a narzędzia rodziny (ideviceinfo, idevicepair, idevicebackup2, idevicesyslog, idevicecrashreport, ifuse, idevicediagnostics, idevicedate) czytają informacje, tworzą kopię zapasową, zbierają dziennik, raporty awarii i pliki aplikacji. Używaj, gdy przy serwerze jest fizyczny iPhone lub iPad, albo gdy trzeba rozpoznać, czemu lista urządzeń jest pusta (brak usbmuxd, zaufania, kodów wyjścia 255, 1 i 139). Android obsługuje adb, podpis aplikacji Apple rcodesign."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0942
  program: idevice_id
  dziedzina: mobilne
  plik: SKILL.md
  wersja-programu: "1.4.0"
---

# idevice-id

`idevice_id` to pierwsze polecenie rodziny libimobiledevice: pokazuje, czy iPhone lub iPad jest
widoczny dla serwera. Cała rodzina rozmawia z urządzeniem wyłącznie przez demona `usbmuxd`, więc bez
fizycznego urządzenia przy serwerze i działającej usługi żadna czynność poza diagnozą środowiska nie
ma sensu. Ten plik uczy tej diagnozy oraz poprawnej kolejności prac, gdy urządzenie jest.

## Na tym serwerze

| Element | Stan (sprawdzone 10.10.2026) |
|---|---|
| wersja | libimobiledevice 1.4.0 (`/usr/bin/idevice_id` i reszta rodziny z pakietu systemowego) |
| `usbmuxd` | brak działającego procesu; plik gniazda `/var/run/usbmuxd` bywa obecny, ale nie wystarcza |
| urządzenie Apple | brak (`lsusb` pokazuje tylko wirtualne huby serwera) |
| `idevice_id -l` | `ERROR: Unable to retrieve device list!`, kod 255 |
| reguły USB | konto potrzebuje dostępu do urządzenia USB, inaczej `no permissions` |

Bez urządzenia przepisy z tego pliku pokazują wyłącznie rozpoznanie stanu. Pełne przepływy z urządzeniem
(`references/przeplywy-z-urzadzeniem.md`) mają składnię sprawdzoną w `--help` każdego narzędzia, ale nie były wykonane na sprzęcie.

## Kolejność przy każdym zadaniu z iPhone'em

1. `bash $SKILL_DIR/scripts/stan-srodowiska.sh` — jednoznaczny werdykt: `brak-demona`, `brak-urzadzenia` albo `gotowe`.
2. Przy `gotowe`: `idevice_id -l` daje UDID; w dalszych poleceniach zawsze `-u UDID`, bo drugie urządzenie może pojawić się w trakcie pracy.
3. `idevicepair -u UDID validate` — parowanie; telefon musi pokazać okno „Zaufaj temu komputerowi”.
4. Dopiero potem właściwa czynność (informacje, dziennik, kopia, pliki aplikacji).

## Przepisy

### Wersja

```bash przepis
idevice_id --version
# oczekiwane: idevice_id 1.4.0
```

### Werdykt o środowisku

```bash przepis
bash "$SKILL_DIR/scripts/stan-srodowiska.sh" || true
# oczekiwane: stan środowiska:
```

Skrypt kończy się kodem 0 tylko dla `gotowe`, dlatego w przepisie jest `|| true`; w zadaniach sprawdzaj ten kod.

### Brak urządzenia: komunikat i kod wyjścia

```bash przepis
timeout 5 idevice_id -l < /dev/null 2>&1 || echo "kod=$?"
timeout 5 idevicepair validate < /dev/null 2>&1 || echo "kod=$?"
# oczekiwane: Unable to retrieve device list
# oczekiwane: No device found
```

### Katalog wyjściowy musi istnieć

```bash przepis
timeout 5 idevicecrashreport /nie/ma/takiego/katalogu < /dev/null 2>&1 || echo "kod=$?"
mkdir -p raporty
timeout 5 idevicecrashreport raporty < /dev/null 2>&1 | head -1 || true
# oczekiwane: does not exist
# oczekiwane: kod=1
```

### Awaria programu zamiast komunikatu

```bash przepis
(timeout 5 idevicepair systembuid < /dev/null > /dev/null 2>&1) || echo "kod=$?"
# oczekiwane: kod=139
```

Kod 139 (SIGSEGV) przy braku demona zwracają `idevicepair systembuid` i `idevicediagnostics diagnostics`.
To zachowanie programu, nie awaria serwera; traktuj je jak „brak urządzenia lub demona”.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Unable to retrieve device list`, kod 255 | `usbmuxd` nie działa albo brak dostępu do gniazda | `scripts/stan-srodowiska.sh`; start usługi należy do administratora |
| `No device found`, kod 1 lub 255 | demon jest, urządzenia brak lub nie zaufało komputerowi | kabel, odblokowany ekran, „Zaufaj” |
| ta sama sytuacja, różne kody wyjścia | 255, 1, 0 (`idevicepair list`) i 139 zależnie od polecenia | nie używaj jednego warunku `$? -ne 0` dla całej rodziny |
| `idevicepair list` zwraca 0 bez urządzenia | czyta tylko lokalne rekordy parowania | gotowość testuj `idevice_id -l`, nie `list` |
| `idevicesyslog` czeka bez końca | czeka na podłączenie urządzenia | `timeout`, `-u UDID`, `-x` |
| `Directory … does not exist` | `idevicecrashreport` i `idevicebackup2` nie tworzą katalogu | `mkdir -p` przed uruchomieniem |
| `ifuse` zostawia montowanie | brak odmontowania | `fusermount -u PUNKT` zawsze po pracy |
| kopia zapasowa pyta o hasło | zaszyfrowana kopia | `BACKUP_PASSWORD` w zmiennej, nie w wierszu poleceń |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/przeplywy-z-urzadzeniem.md` | parowanie, informacje, dziennik, raporty awarii, kopia zapasowa, pliki aplikacji |
| `references/kody-wyjscia-i-diagnoza.md` | tabela komunikatów i kodów wyjścia całej rodziny, diagnoza demona i USB |
| `scripts/stan-srodowiska.sh` | werdykt: brak demona, brak urządzenia albo gotowe |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `idevice-id` · danaco-id-0942 · plik `SKILL.md`
