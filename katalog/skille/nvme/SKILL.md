---
name: nvme
description: "nvme (nvme-cli 2.16): diagnostyka dysków NVMe - lista dysków z modelem, firmware i zajętością (nvme list działa bez roota), log SMART przez smart-log z percent_used, avail_spare, media_errors, critical_warning i temperaturą w kelwinach, dziennik błędów error-log, identyfikacja kontrolera id-ctrl, log firmware i testów własnych, wynik JSON (-o json). Odczyt logów wymaga sudo, bez niego Permission denied. Polecenia zapisu (format, sanitize, fw-download, fw-commit, delete-ns) niszczą dane i są poza zakresem diagnostyki. Sięgaj po ten skill przy zleceniach: lista dysków NVMe serwera, zużycie i zdrowie SSD NVMe, temperatura dysków NVMe, błędy kontrolera NVMe w dzienniku, wersja firmware dysków, raport stanu dysków do przeglądu."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program nvme (nvme-cli): GPL-2.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie nvme, logi i identyfikacja przez sudo, nvme list bez roota; danaco-server: programu brak (pakiet nvme-cli nie jest zainstalowany)"
metadata:
  danaco-id: danaco-id-1205
  program: nvme
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "2.16"
---

# nvme — diagnostyka dysków NVMe (nvme-cli)

`nvme` z pakietu nvme-cli rozmawia bezpośrednio z kontrolerem dysku NVMe: wypisuje dyski i
przestrzenie nazw, czyta strony logów (SMART/Health, błędy, firmware, testy własne) i strukturę
identyfikacji kontrolera. Dla asystenta diagnostycznego to narzędzie do odczytu stanu dysków NVMe,
uzupełniające `smartctl` o surowe pola specyfikacji NVMe.

Najważniejsza wiedza: `nvme list`, `nvme list-subsys` i `nvme show-topology` działają bez roota.
Każde polecenie wysyłające komendę do kontrolera (`smart-log`, `error-log`, `id-ctrl`, `fw-log`)
wymaga `sudo`; bez niego kończy się `/dev/nvme0: Permission denied` i kodem 1. Program ma też
polecenia zapisu, które kasują dane albo zmieniają firmware — w diagnostyce ich nie używasz.

Ten plik jest rdzeniem paczki. Pliki tematyczne są wymienione w sekcji „Pliki paczki”.

## 1. Do czego służy `nvme`

- Lista dysków NVMe: model, numer seryjny, firmware, zajętość przestrzeni nazw (`nvme list`).
- Log SMART/Health: zużycie, zapas bloków, błędy nośnika, temperatura (`nvme smart-log`).
- Dziennik błędów kontrolera (`nvme error-log`).
- Identyfikacja kontrolera: progi temperatury, obsługiwane polecenia, sloty firmware (`nvme id-ctrl`).
- Wersje firmware w slotach (`nvme fw-log`) i wyniki testów własnych (`nvme self-test-log`).
- Topologia podsystemów i ścieżek (`nvme list-subsys`, `nvme show-topology`).
- Wynik JSON (`-o json`) do automatycznej oceny skryptem paczki.

## 2. Kiedy inny program zamiast `nvme`

| Pytanie | Pierwszy wybór | Kiedy `nvme` |
|---|---|---|
| werdykt zdrowia dla NVMe i SATA jednym programem | `smartctl -H` | gdy potrzebne surowe pola NVMe |
| ile miejsca zajmują pliki | `df -h`, `dust` | nigdy, `Usage` w `nvme list` to zajęte bloki, nie pliki |
| układ partycji i macierzy | `lsblk`, `/proc/mdstat` | gdy chcesz powiązać przestrzeń nazw z kontrolerem |
| temperatura bez roota | `sensors`, `/sys/class/nvme/nvme0/hwmon*/temp1_input` | gdy chcesz też czas powyżej progów |
| czy dysk jest wolny | `iostat -x 1`, `sar -d` | gdy szukasz przyczyny w logach kontrolera |
| błędy I/O w jądrze | `journalctl -k`, `dmesg` | potwierdzenie w `error-log` i `smart-log` |

## 3. Kto może uruchomić: stan na danaco-nexus (09.10.2026)

| Polecenie | Bez roota (konto `admin`) | Przez `sudo` |
|---|---|---|
| `nvme version` | działa | działa |
| `nvme list`, `nvme list -o json`, `nvme list -v` | działa (dane z sysfs) | działa |
| `nvme list-subsys`, `nvme show-topology` | działa | działa |
| `nvme smart-log /dev/nvme0` | `/dev/nvme0: Permission denied`, pomoc polecenia, kod 1 | działa |
| `nvme smart-log /dev/nvme0 -o json` | `{"error":"/dev/nvme0: Permission denied"}` na wyjściu, kod 1 | działa |
| `nvme error-log`, `id-ctrl`, `fw-log`, `self-test-log` | `Permission denied`, kod 1 | działa |
| `--dry-run` | nadal `Permission denied` (urządzenie jest otwierane) | wypisuje komendę zamiast ją wysłać |

Urządzenie kontrolera `/dev/nvme0` ma prawa `crw------- root root`. Nie zmieniaj praw urządzeń i
nie dopisuj kont do grupy `disk` — używaj `sudo`. Szczegóły: `references/uprawnienia-i-bezpieczenstwo.md`.

## 4. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `nvme`, dowiązanie `/danaco-nexus/danaco-programs/bin/nvme` do `/usr/sbin/nvme` |
| Pakiet | `nvme-cli` 2.16-1 (pakiet systemowy Ubuntu) |
| Wersja | `nvme version 2.16 (git 2.16)`, `libnvme version 1.16.1 (git 1.16.1)` |
| Dział | devops |
| Konfiguracja | `/etc/nvme/` (`discovery.conf`, `hostnqn`, `hostid` — dla NVMe over Fabrics) |
| Wtyczki producentów | `solidigm`, `ocp`, `wdc`, `zns`, `sed` i inne (`nvme help`) |
| Powiązane | `smartctl`, `lsblk`, `sensors`, `journalctl` |

Wyniki zapisuj w katalogu projektu albo w `$TMPDIR`; katalog domowy konta jest zamknięty do zapisu.

## 5. Dyski na danaco-nexus (09.10.2026)

| Kontroler | Przestrzeń nazw | Model | Firmware | Zajęte / rozmiar | Adres PCI |
|---|---|---|---|---|---|
| `nvme0` | `/dev/nvme0n1` | SAMSUNG MZQL2960HCJR-00A07 | GDC5A02Q | 871 / 960 GB | 0000:01:00.0 |
| `nvme1` | `/dev/nvme1n1` | SAMSUNG MZQL2960HCJR-00A07 | GDC5A02Q | 868 / 960 GB | 0000:02:00.0 |

NQN podsystemów wskazuje model PM9A3 w obudowie 2,5 cala. `smart-log`: `critical_warning` 0,
`percent_used` 0%, `avail_spare` 100% (próg 10%), `media_errors` 0, `num_err_log_entries` 0,
temperatura 313–314 K (40–41 °C). Z `id-ctrl`: `wctemp` 353 K (80 °C), `cctemp` 356 K (83 °C).
Kolumna `Usage` w `nvme list` to bloki zajęte w przestrzeni nazw (partycje macierzy `md`), nie
zajętość systemów plików.

## 6. Szybki start

```bash
nvme list
sudo nvme smart-log /dev/nvme0
sudo nvme smart-log /dev/nvme0 -o json > nvme0.json && python3 $SKILL_DIR/scripts/ocen-nvme.py --prog-temp 80 nvme0.json
sudo nvme error-log /dev/nvme0 -e 4
```

Pierwsze działa bez roota. Drugie pokazuje log SMART/Health czytelnie (temperatura w °C, K i °F).
Trzecie zapisuje JSON i ocenia go skryptem paczki. Czwarte pokazuje cztery najnowsze wpisy
dziennika błędów.

## 7. Polecenia diagnostyczne (tylko odczyt)

| Polecenie | Wynik | Root |
|---|---|---|
| `nvme list` | dyski i przestrzenie nazw | nie |
| `nvme list -v` | podsystemy, kontrolery z adresem PCI, przestrzenie nazw | nie |
| `nvme list-subsys` | podsystemy z NQN i stanem ścieżek (`live`) | nie |
| `nvme show-topology` | drzewo podsystem, przestrzeń nazw, kontroler | nie |
| `nvme smart-log DEV` | log SMART/Health | tak |
| `nvme smart-log DEV -H` | jak wyżej, z rozpisanymi bitami `critical_warning` | tak |
| `nvme error-log DEV -e N` | N wpisów dziennika błędów | tak |
| `nvme id-ctrl DEV` | identyfikacja kontrolera (`mn`, `fr`, `wctemp`, `cctemp`, `oacs`, `frmw`) | tak |
| `nvme id-ns DEV -n 1` | identyfikacja przestrzeni nazw (formaty LBA) | tak |
| `nvme fw-log DEV` | firmware w slotach (`frs1`, `frs2`), aktywny slot `afi` | tak |
| `nvme self-test-log DEV` | wyniki testów własnych | tak |
| `nvme effects-log DEV` | które polecenia zmieniają dane (pomocne przy ocenie ryzyka) | tak |
| `nvme supported-log-pages DEV` | dostępne strony logów | tak |

`DEV` to kontroler (`/dev/nvme0`) albo przestrzeń nazw (`/dev/nvme0n1`). Opcja `-o json` daje wynik
JSON, `-o binary` surowe bajty. Pełne opcje: `references/polecenia-i-opcje.md`.

### 7.1. Wtyczki producentów

`nvme help` wymienia 32 wtyczki, m.in. `intel`, `micron`, `wdc`, `seagate`, `solidigm`, `dell`,
`ocp` (dyski chmurowe OCP), `sed` (szyfrowanie Opal), `zns` (strefowe przestrzenie nazw). Wtyczki
czytają logi specyficzne dla producenta: `nvme <wtyczka> help` pokazuje polecenia. Dla dysków
Samsung na danaco-nexus i danaco-server osobnej wtyczki nie ma — wystarczają standardowe logi.

| Wtyczka | Kiedy może się przydać |
|---|---|
| `ocp` | dyski zgodne z OCP Datacenter NVMe SSD (logi rozszerzone SMART) |
| `intel`, `solidigm` | dyski Intel i Solidigm (temperatury, liczniki producenta) |
| `wdc`, `sndk` | dyski Western Digital i Sandisk |
| `sed` | stan blokady szyfrowania Opal (odczyt `sed discover`) |

## 8. Jak czytać `nvme smart-log`

| Pole (JSON) | Wiersz tekstowy | Norma | Problem |
|---|---|---|---|
| `critical_warning` | `critical_warning` | 0 | każdy ustawiony bit |
| `temperature` | `temperature : 40 °C (313 K, 104 °F)` | poniżej `wctemp` | od `wctemp` z `id-ctrl` |
| `avail_spare` | `available_spare` | 100% albo blisko | spadek do `spare_thresh` |
| `spare_thresh` | `available_spare_threshold` | stały próg (10%) | — |
| `percent_used` | `percentage_used` | 0–79% | od 80% planuj wymianę |
| `media_errors` | `media_errors` | 0 | każda wartość większa od 0 |
| `num_err_log_entries` | `num_err_log_entries` | 0 albo stała | szybki wzrost |
| `warning_temp_time` | `Warning Temperature Time` | 0 | minuty powyżej `wctemp` |
| `critical_comp_time` | `Critical Composite Temperature Time` | 0 | minuty powyżej `cctemp` |
| `unsafe_shutdowns` | `unsafe_shutdowns` | dowolna | informacja o twardych restartach |
| `data_units_written` | `Data Units Written` | — | jednostka = 512 000 bajtów |

Temperatura w JSON jest w kelwinach: od wartości odejmij 273 (313 K to 40 °C). Progi `wctemp` i
`cctemp` z `id-ctrl` także są w kelwinach. Bity `critical_warning` i przykłady werdyktów:
`references/interpretacja-logow.md`.

## 9. Przepisy

Przepisy uruchamiane nie używają roota: wersja, lista dysków i topologia z sysfs, zachowanie bez
uprawnień oraz skrypt oceny na danych w budowie `nvme smart-log -o json`. Odczyt logów kontrolera
jest w przepisach bez uruchomienia. Zmienna `SKILL_DIR` wskazuje katalog paczki.

### Przepis 1: wersja programu

```bash przepis
nvme version
# oczekiwane: nvme version 2.16
# oczekiwane: libnvme version 1.16.1
```

### Przepis 2: lista dysków bez roota

```bash przepis
nvme list
# oczekiwane: /dev/nvme0n1
# oczekiwane: SAMSUNG MZQL2960HCJR-00A07
```

### Przepis 3: podsumowanie listy z JSON

```bash przepis
nvme list -o json > lista.json
python3 $SKILL_DIR/scripts/ocen-nvme.py lista.json
# oczekiwane: urządzenia NVMe: 2
# oczekiwane: firmware GDC5A02Q
```

### Przepis 4: topologia i stan ścieżek

```bash przepis
nvme list-subsys
# oczekiwane: nvme-subsys0
# oczekiwane: live
```

### Przepis 5: bez roota log SMART jest niedostępny

Przy `-o json` komunikat błędu trafia na standardowe wyjście jako obiekt `error`.

```bash przepis
nvme smart-log /dev/nvme0 -o json > log.json || echo "kod-$?"
cat log.json
python3 $SKILL_DIR/scripts/ocen-nvme.py log.json || echo "ocena-$?"
# oczekiwane: kod-1
# oczekiwane: Permission denied
# oczekiwane: ocena-3
```

### Przepis 6: zdrowy dysk (budowa jak w `nvme smart-log -o json`)

```bash przepis
cat > zdrowy.json <<'JSON'
{"critical_warning": 0, "temperature": 313, "avail_spare": 100, "spare_thresh": 10, "percent_used": 0,
 "data_units_written": 27338936, "power_on_hours": 1271, "unsafe_shutdowns": 59, "media_errors": 0,
 "num_err_log_entries": 0, "warning_temp_time": 0, "critical_comp_time": 0}
JSON
python3 $SKILL_DIR/scripts/ocen-nvme.py --prog-temp 80 zdrowy.json
# oczekiwane: werdykt: OK
# oczekiwane: temperatura: 40 °C (313 K
```

### Przepis 7: dysk przegrzany, zużyty, z błędami nośnika

```bash przepis
cat > awaria.json <<'JSON'
{"critical_warning": 2, "temperature": 356, "avail_spare": 40, "spare_thresh": 10, "percent_used": 91,
 "power_on_hours": 41000, "unsafe_shutdowns": 3, "media_errors": 7, "num_err_log_entries": 30,
 "warning_temp_time": 125, "critical_comp_time": 4}
JSON
python3 $SKILL_DIR/scripts/ocen-nvme.py --prog-temp 80 awaria.json || echo "kod-$?"
# oczekiwane: werdykt: ALARM
# oczekiwane: critical_warning bit 1
# oczekiwane: media_errors 7
# oczekiwane: kod-2
```

### Przepis 8: przeliczenie kelwinów i jednostek zapisu

```bash przepis
python3 -c 'k = 353; print(f"wctemp {k} K = {k - 273} °C"); du = 27338936; print(f"zapis {du * 512000 / 1e12:.1f} TB")'
# oczekiwane: wctemp 353 K = 80 °C
# oczekiwane: zapis 14.0 TB
```

### Przepis 9: temperatura z sysfs bez roota

```bash przepis
for d in /sys/class/nvme/nvme*; do echo "${d##*/} $(cat $d/state) $(( $(cat $d/hwmon*/temp1_input) / 1000 )) °C"; done
# oczekiwane: nvme0 live
```

### Przepis 10: pełny log SMART i dziennik błędów (wymaga roota)

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo nvme smart-log /dev/nvme0 -H
sudo nvme error-log /dev/nvme0 -e 4
```

### Przepis 11: ocena obu dysków (wymaga roota)

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
for n in 0 1; do sudo nvme smart-log /dev/nvme$n -o json > "$TMPDIR/nvme$n.json"; done
python3 $SKILL_DIR/scripts/ocen-nvme.py --prog-temp 80 "$TMPDIR"/nvme0.json "$TMPDIR"/nvme1.json
```

### Przepis 12: progi temperatury i firmware z identyfikacji (wymaga roota)

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo nvme id-ctrl /dev/nvme0 | grep -E '^(mn|fr|wctemp|cctemp) '
sudo nvme fw-log /dev/nvme0
```

## 10. Polecenia zapisu: poza zakresem diagnostyki

`nvme` potrafi kasować i przepisywać dane oraz zmieniać firmware. Tych poleceń asystent diagnostyczny
nie uruchamia i nie proponuje jako kroku diagnozy. Nawet na wyraźne polecenie najpierw podajesz, który
dysk i jakie dane zostaną utracone (na danaco-nexus każdy dysk należy do macierzy RAID0 `md2`, `md3`,
`md5` — utrata jednego dysku niszczy te macierze).

| Polecenie | Skutek |
|---|---|
| `nvme format` | formatuje przestrzeń nazw, kasuje wszystkie dane |
| `nvme sanitize` | trwale niszczy dane całego dysku (także bloki zapasowe), operacja w tle |
| `nvme fw-download`, `nvme fw-commit` | wgrywa i aktywuje firmware; błąd może unieruchomić dysk |
| `nvme delete-ns`, `create-ns`, `attach-ns`, `detach-ns` | zmienia przestrzenie nazw, znikają urządzenia blokowe |
| `nvme write`, `write-zeroes`, `write-uncor`, `dsm` | zapisuje, zeruje albo psuje bloki |
| `nvme set-feature`, `set-property`, `set-reg` | zmienia ustawienia kontrolera |
| `nvme reset`, `subsystem-reset` | resetuje kontroler pod działającym systemem plików |
| `nvme device-self-test` | uruchamia test własny (zmiana stanu, obciążenie) |
| `nvme admin-passthru`, `io-passthru` | dowolna komenda, także niszcząca |

Szczegóły i lista kontrolna przed każdym poleceniem spoza odczytu:
`references/uprawnienia-i-bezpieczenstwo.md`.

## 11. Serwer danaco-server

| Rzecz | Stan (09.10.2026) |
|---|---|
| `nvme` | brak (`command -v nvme` nic nie zwraca) |
| Potrzebny pakiet | `nvme-cli` |
| Dyski | 2 × SAMSUNG MZVL2512HCJQ-00B07 (512 GB), firmware GXA7802Q |
| Odczyt bez `nvme` | sysfs: `model`, `firmware_rev`, `state`, `hwmon*/temp1_input` |

Instalację pakietu zatwierdza właściciel. Do tego czasu:

```bash
ssh -o BatchMode=yes danaco-server 'for d in /sys/class/nvme/nvme*; do echo "$d $(cat $d/model) $(cat $d/firmware_rev) $(cat $d/state)"; done'
```

## 12. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Permission denied` i pomoc polecenia, kod 1 | brak roota | `sudo nvme ...` |
| JSON `{"error": "..."}` zamiast logu | błąd przy `-o json` trafia na wyjście | sprawdź klucz `error` przed oceną |
| temperatura 313 uznana za 313 °C | JSON i `id-ctrl` podają kelwiny | odejmij 273 |
| `Usage` blisko pełnego dysku | zajęte bloki przestrzeni nazw, nie pliki | zajętość plików z `df -h` |
| numer seryjny w raporcie | `nvme list` pokazuje SN bez roota | nie publikuj SN poza zespołem |
| `error-log` pełen zer | puste wpisy (`error_count 0`, `Successful Completion`) | liczy się `num_err_log_entries` z `smart-log` |
| `--dry-run` bez roota nie pomaga | program i tak otwiera urządzenie | `sudo` albo sysfs |
| kolory i kody `[1m` w pomocy | pomoc formatowana sekwencjami terminala | czytaj w terminalu albo usuń je `sed` |
| polecenie zapisu w historii zlecenia | pomyłka urządzenia (`nvme0` a `nvme1`) | sekcja 10, lista kontrolna |

## 13. Weryfikacja wyniku

1. Log pochodzi z `sudo nvme smart-log`, a JSON nie zawiera klucza `error`.
2. Sprawdzono oba kontrolery z `nvme list`, nie tylko pierwszy.
3. Temperatura przeliczona z kelwinów i porównana z `wctemp` z `id-ctrl`.
4. Wynik zgodny z `smartctl -a` (te same liczniki, inne nazwy pól) i z `sensors`.
5. Raport podaje datę, `power_on_hours` i `data_units_written`, żeby następny przegląd policzył przyrost.

## 14. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Jakie dyski NVMe ma serwer?” | `nvme list` (bez roota), `nvme list -v` dla adresów PCI |
| „Sprawdź zdrowie SSD” | `sudo nvme smart-log -o json` dla każdego kontrolera i `ocen-nvme.py` |
| „Dyski się grzeją” | `smart-log` (temperatura, `warning_temp_time`), `id-ctrl` (progi), `sensors` |
| „W dzienniku jądra są resety NVMe” | `journalctl -k`, `sudo nvme error-log -e 16`, `num_err_log_entries` |
| „Jaki firmware mają dyski?” | `nvme list` (kolumna `FW Rev`), `sudo nvme fw-log` dla slotów |
| „Zaktualizuj firmware” | poza diagnostyką; tylko na polecenie właściciela, z planem i oknem serwisowym |
| „Dyski na danaco-server” | brak `nvme`; sysfs przez `ssh`, rekomendacja pakietu `nvme-cli` |

## 15. Raport z diagnozy

Raport zawiera: listę kontrolerów (model, firmware, adres PCI), datę odczytu, `critical_warning`,
`percent_used`, `avail_spare`, `media_errors`, `num_err_log_entries`, temperaturę w °C z progami,
godziny pracy, werdykt `ocen-nvme.py`, zestawienie z `smartctl` i dziennikiem jądra oraz rekomendację.

## 16. Pytania i odpowiedzi

**Czy `nvme list` wymaga roota?** Nie. Dane pochodzą z sysfs, działa na koncie `admin`.

**Czym `nvme smart-log` różni się od `smartctl -a`?** Te same liczniki z tej samej strony logu.
`nvme` podaje nazwy pól ze specyfikacji i temperaturę w kelwinach w JSON; `smartctl` dodaje
werdykt `PASSED` i obsługuje też dyski SATA.

**Dlaczego `error-log` pokazuje wpisy, skoro błędów nie ma?** Program wypisuje żądaną liczbę wpisów,
także pustych (`error_count: 0`). Liczba prawdziwych błędów to `num_err_log_entries`.

**Czy mogę uruchomić test własny?** `nvme device-self-test` zmienia stan dysku — tylko na wyraźne
polecenie właściciela, zwykle wystarczy `smartctl -t short` z tym samym skutkiem.

**Czy `--dry-run` jest bezpieczny?** Wypisuje komendę zamiast ją wysłać, ale nadal wymaga roota;
nie zastępuje przeczytania sekcji 10 przed poleceniem zapisu.

**Dlaczego `percent_used` to 0% po 14 TB zapisów?** Pole jest liczbą całkowitą; 0% oznacza zużycie
poniżej 1% trwałości deklarowanej przez producenta.

## 17. Nazwy pól: `nvme` a `smartctl`

| `nvme smart-log -o json` | `smartctl -j -a` (`nvme_smart_health_information_log`) | Uwagi |
|---|---|---|
| `critical_warning` | `critical_warning` | ta sama maska bitów |
| `temperature` (K) | `temperature` (°C) | różnica 273 |
| `avail_spare` | `available_spare` | % |
| `spare_thresh` | `available_spare_threshold` | % |
| `percent_used` | `percentage_used` | % |
| `media_errors` | `media_errors` | liczba |
| `num_err_log_entries` | `num_err_log_entries` | liczba |
| `host_read_commands` | `host_reads` | liczba |
| `host_write_commands` | `host_writes` | liczba |
| `temperature_sensor_1` (K) | `temperature_sensors[0]` (°C) | czujniki dodatkowe |

Skrypt paczki czyta nazwy z `nvme`; dla wyniku `smartctl -j` użyj skilla `smartctl`.

## 18. Diagnoza krok po kroku: dwa przykłady

### 18.1. „W dzienniku jądra są komunikaty nvme”

1. `journalctl -k --since -2d | grep -i nvme` — rodzaj komunikatu: `timeout`, `resetting
   controller`, `I/O error`, `critical medium error`.
2. `nvme list` — czy kontroler nadal jest widoczny; `nvme list-subsys` — czy ścieżka ma stan `live`.
3. `sudo nvme smart-log /dev/nvmeX -o json` i `ocen-nvme.py` — czy rosną `media_errors` i
   `num_err_log_entries`.
4. `sudo nvme error-log /dev/nvmeX -e 16` — wpisy z niezerowym `error_count` i `status_field`.
5. Wynik zestaw z `/proc/mdstat`: czy macierz nie straciła dysku.

### 18.2. „Czy dyski wytrzymają kolejny rok?”

1. `percent_used` i `avail_spare` dla obu kontrolerów.
2. Przyrost `data_units_written` od poprzedniego przeglądu podzielony przez liczbę dni daje zapis
   dobowy; porównaj z dokumentacją producenta modelu.
3. `unsafe_shutdowns` i `warning_temp_time` — czy dyski pracują w złych warunkach.
4. Rekomendacja: bez zmian, obserwacja albo plan wymiany (decyzja właściciela).

## 19. Zasady bezpieczeństwa

- W diagnozie używasz wyłącznie poleceń z sekcji 7; polecenia z sekcji 10 tylko na wyraźne
  polecenie właściciela, po podaniu skutków.
- Przed każdym poleceniem z urządzeniem sprawdź nazwę w `nvme list` — `nvme0` i `nvme1` mają ten
  sam model, różnią się adresem PCI i numerem seryjnym.
- Numery seryjne i NQN to dane identyfikujące sprzęt; w raportach zewnętrznych je pomijaj.
- Wyniki JSON zapisuj w `$TMPDIR` albo w katalogu projektu, nie w katalogu domowym.

## 20. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| kontroler | urządzenie znakowe `/dev/nvme0`, przyjmuje komendy administracyjne |
| przestrzeń nazw (namespace) | urządzenie blokowe `/dev/nvme0n1` z danymi |
| urządzenie ogólne | `/dev/ng0n1`, dostęp znakowy do przestrzeni nazw |
| podsystem | `nvme-subsys0`, grupa kontrolerów i przestrzeni nazw z jednym NQN |
| NQN | nazwa kwalifikowana podsystemu NVMe (zawiera model i numer seryjny) |
| strona logu | struktura danych zwracana przez Get Log Page (SMART 0x02, błędy 0x01) |
| `wctemp`, `cctemp` | progi temperatury ostrzegawczej i krytycznej w kelwinach |
| slot firmware | miejsce na obraz firmware; `afi` wskazuje aktywny |

## 21. Licencja programu

- `nvme` (nvme-cli 2.16): GNU General Public License w wersji 2 lub późniejszej (`GPL-2+` dla
  `Files: *` w `/usr/share/doc/nvme-cli/copyright`; część plików GPL-2 i LGPL-2.1+). Bez ograniczeń
  komercyjnych przy używaniu programu.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 22. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/interpretacja-logow.md](references/interpretacja-logow.md) | gdy oceniasz `smart-log`, `error-log`, `fw-log` i `self-test-log`: bity, progi, przykłady |
| [references/polecenia-i-opcje.md](references/polecenia-i-opcje.md) | gdy potrzebujesz opcji podpolecenia, formatu wyjścia albo kluczy JSON |
| [references/uprawnienia-i-bezpieczenstwo.md](references/uprawnienia-i-bezpieczenstwo.md) | gdy widzisz `Permission denied` albo zlecenie dotyczy polecenia zapisu |
| [scripts/ocen-nvme.py](scripts/ocen-nvme.py) | gdy chcesz ocenić `smart-log -o json` albo podsumować `nvme list -o json` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `nvme` · danaco-id-1205 · plik `SKILL.md`
