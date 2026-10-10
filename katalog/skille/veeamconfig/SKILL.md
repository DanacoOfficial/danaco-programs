---
name: veeamconfig
description: "veeamconfig (Veeam Agent for Linux 13.1.1.4): odczyt stanu kopii zapasowych serwera - zadania (job list, job info), sesje kopii i ich wynik Success, Warning albo Failed (session list, session info), dziennik sesji z przyczyną błędu (session log), repozytoria, kopie i punkty przywracania, harmonogram, licencja i tryb zarządzania. Wymaga sudo: bez niego Permission denied przy gnieździe veeamservice.sock. Uruchamianie, zatrzymywanie, edycja i usuwanie zadań, kopii i repozytoriów to zmiana systemu kopii - nie wykonujesz ich. Sięgaj po ten skill przy zleceniach: czy kopia serwera się udała, kiedy była ostatnia udana kopia, dlaczego kopia nocna się nie powiodła, jakie punkty przywracania są dostępne, raport stanu kopii danaco-nexus i danaco-server."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program veeamconfig (Veeam Agent for Linux): licencja komercyjna Veeam Software Group GmbH (EULA w /usr/share/veeam/EULA)"
compatibility: "danaco-nexus: uruchamianie po nazwie veeamconfig, wyłącznie przez sudo; danaco-server: /usr/bin/veeamconfig 13.1.1.4 przez ssh danaco-server i sudo -n"
metadata:
  danaco-id: danaco-id-1220
  program: veeamconfig
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "13.1.1.4"
---

# veeamconfig — stan kopii zapasowych Veeam Agent for Linux

`veeamconfig` to wiersz poleceń Veeam Agent for Linux. Rozmawia z usługą `veeamservice` przez gniazdo
`/var/tmp/veeam/socket/veeamservice.sock` i pokazuje zadania kopii, sesje (przebiegi zadań) z ich
wynikiem, dzienniki sesji, repozytoria, kopie i punkty przywracania. Na obu serwerach Danaco agent
wykonuje co noc kopię całej maszyny do repozytorium chmurowego OVHcloud zarządzanego portalem kopii.

Najważniejsza wiedza: `veeamconfig` działa wyłącznie przez `sudo`. Bez roota każde wywołanie, także
`--version` i `help`, kończy się `Permission denied` / `Failed to connect:
/var/tmp/veeam/socket/veeamservice.sock.` i kodem 255. W diagnostyce tylko czytasz: uruchomienie,
zatrzymanie, edycja i usunięcie zadania, kopii albo repozytorium to zmiana systemu kopii.

Ten plik jest rdzeniem paczki. Pliki tematyczne są wymienione w sekcji „Pliki paczki”.

## 1. Do czego służy `veeamconfig` w diagnostyce

- Czy ostatnia kopia się udała: `sudo veeamconfig session list` (kolumna `State`).
- Dlaczego kopia się nie powiodła: `sudo veeamconfig session log --id <ID>`.
- Szczegóły przebiegu: ilość przetworzonych i przesłanych danych, próby (`session info`).
- Konfiguracja zadania: obiekty, kompresja, retencja, harmonogram (`job info`, `schedule show`).
- Repozytorium i jego dostępność (`repository list`, kolumna `Accessible`).
- Kopie i punkty przywracania (`backup list`, `point list`).
- Licencja i tryb zarządzania (`license show`, `mode info`).

## 2. Kiedy inny program zamiast `veeamconfig`

| Pytanie | Pierwszy wybór | Kiedy `veeamconfig` |
|---|---|---|
| czy usługa agenta działa | `systemctl is-active veeamservice` | gdy usługa działa, a kopie nie |
| błędy modułu migawek w jądrze | `journalctl -k`, `/var/log/veeam/blksnap.log` | potwierdzenie w dzienniku sesji |
| zajętość dysku źródłowego | `df -h`, `dust` | gdy kopia trwa coraz dłużej |
| kopie plików projektu | `rsync`, `restic`, `borg` | Veeam robi kopię całej maszyny |
| zmiana zadania, harmonogramu, retencji | portal kopii (tryb `Read-only`) | nigdy w diagnostyce |
| pakiet i wersja agenta | `dpkg-query -W -f='${Version}' veeam` | `sudo veeamconfig --version` |

## 3. Kto może uruchomić: stan na danaco-nexus (09.10.2026)

| Wywołanie | Bez roota (konto `admin`) | Przez `sudo` |
|---|---|---|
| `veeamconfig --version`, `help` | `Permission denied`, `Failed to connect ... veeamservice.sock`, kod 255 | `v13.1.1.4`, pomoc |
| `veeamconfig job list`, `session list` i inne | to samo, kod 255 | działa, kod 0 |
| `veeamconfig session info --id` z nieistniejącym ID | — | `Failed to get job session by id`, kod 255 |
| `veeamconfig ui` | — | interfejs tekstowy pełnoekranowy; w sesji agenta zawiesza pracę |

Gniazdo `/var/tmp/veeam/socket/veeamservice.sock` ma prawa `srw-rw---- root veeam`; do grupy `veeam`
należy tylko konto `veeam-usr-vspc-agent` (agent zarządzający portalu). Nie dopisuj kont do tej grupy
— używaj `sudo`. Szczegóły: `references/uprawnienia-i-bezpieczenstwo.md`.

## 4. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `veeamconfig`, dowiązanie `/danaco-nexus/danaco-programs/bin/veeamconfig` do `/usr/bin/veeamconfig` |
| Pakiety | `veeam` 13.1.1.4, `veeam-libs` 13.1.1.4 (właściciel `/usr/bin/veeamconfig`), `blksnap` 13.1.1.4 (moduł migawek), `veeamma` 9.3.0.35057 (agent zarządzający) |
| Usługi | `veeamservice.service` (agent), `veeammaservice.service` (agent zarządzający portalu) |
| Gniazda | `/var/tmp/veeam/socket/veeamservice.sock`, `events.sock` |
| Konfiguracja | `/etc/veeam/veeam.ini` (plik konfiguracyjny pakietu, zmieniony lokalnie) |
| Dzienniki | `/var/log/veeam/` (`drwxrws--- root veeam`): `Backup/`, `blksnap.log`, `bdevfilter.log`, `veeaminstaller.*.log.gz` |
| Licencja | `/usr/share/veeam/EULA`, `/usr/share/doc/veeam/copyright` |
| Dział | devops |
| Powiązane | `journalctl`, `systemctl`, `dpkg`, `df` |

## 5. Konfiguracja kopii na serwerach (09.10.2026)

| Rzecz | danaco-nexus | danaco-server |
|---|---|---|
| zadanie | `vspc-tenant-cc1-878952-danaco-nexus-14d_retention` | `vspc-tenant-cc1-878952-danaco-server-14d_retention` |
| rodzaj | `All System` (cała maszyna) | `All System` |
| repozytorium | chmurowe OVHcloud (`cloud`, `Accessible: true`) | to samo repozytorium |
| harmonogram | codziennie 22:00, uruchamianie automatyczne | codziennie 22:00 |
| retencja | `Max days: 14`, niezmienność kopii 4 dni | 14 dni |
| kompresja, blok | `Lz4`, 1024 KB | — |
| ponowienia | `Retries are not allowed` | — |
| tryb | `Owner: Backup portal (Management Agent)`, `Mode: Read-only` | to samo |
| licencja | `License source: administrator`, `Mode: Workstation` | to samo |

Tryb `Read-only` oznacza, że zadaniami i harmonogramem zarządza portal kopii (Veeam Service Provider
Console dostawcy); lokalnie tylko je odczytujesz.

## 6. Wynik ostatnich sesji (09.10.2026)

| Serwer | 06.10 | 07.10 | 08.10 (start 22:00) |
|---|---|---|---|
| danaco-nexus | `Failed` (22:21, `Snapshot overflow`) | `Failed` (22:45, `Snapshot overflow`) | `Success`, koniec 09.10 03:43, 1,4 TB przetworzone, 838,2 GB przesłane |
| danaco-server | `Failed` (zadanie `30d_retention`, `Snapshot overflow`) | `Failed` (`Failed to perform an operation on the service provider side: CreateBackup`) | `Success`, koniec 09.10 05:18 |

Na danaco-server pierwsza sesja należy do zadania `...-30d_retention`, którego nie ma już w
`job list` (zastąpione zadaniem `...-14d_retention`). Interpretacja błędów:
`references/interpretacja-sesji.md`.

## 7. Szybki start

```bash
sudo veeamconfig job list
sudo veeamconfig session list
sudo veeamconfig session list > sesje.txt && python3 $SKILL_DIR/scripts/ocen-sesje-veeam.py sesje sesje.txt
sudo veeamconfig session log --id <ID> | python3 $SKILL_DIR/scripts/ocen-sesje-veeam.py log
```

Pierwsze dwa pokazują zadania i sesje. Trzecie ocenia sesje skryptem paczki (werdykt dla każdego
zadania, wiek ostatniego sukcesu, sesje do przejrzenia). Czwarte wyciąga z dziennika sesji wiersze
błędów i zakończenie.

## 8. Polecenia odczytu

| Polecenie | Wynik |
|---|---|
| `veeamconfig --version` | `v13.1.1.4` |
| `veeamconfig job list` | zadania: nazwa, ID, rodzaj, repozytorium; opcje `--sortByTime`, `--sortByName`, `--reverseSort` |
| `veeamconfig job info --name NAZWA` | opcje, obiekty, harmonogram, kontrola zdrowia, niezmienność |
| `veeamconfig session list` | wszystkie sesje; `--24` ostatnia doba, `--7` ostatni tydzień, `--jobId ID` |
| `veeamconfig session info --id ID` | stan, czasy, przetworzone i przesłane dane, próby |
| `veeamconfig session log --id ID` | dziennik sesji z znacznikami `[info]`, `[error]` |
| `veeamconfig repository list` | repozytoria: lokalizacja, rodzaj, `Accessible` |
| `veeamconfig backup list` | kopie w repozytoriach z ID |
| `veeamconfig backup info --id ID` | szczegóły kopii |
| `veeamconfig point list --backupId ID` | punkty przywracania: data, rodzaj (`Full`), `Is corrupt` |
| `veeamconfig schedule show --jobName NAZWA` | harmonogram zadania |
| `veeamconfig license show` | źródło i tryb licencji |
| `veeamconfig mode info` | właściciel konfiguracji i tryb (`Read-only`) |

Każde z nich poprzedzasz `sudo`. Pełne opcje: `references/polecenia-i-opcje.md`.

## 9. Jak czytać stan sesji

| `State` | Znaczenie | Ocena |
|---|---|---|
| `Success` | kopia zakończona bez błędów | norma |
| `Warning` | kopia powstała, ale z ostrzeżeniami (np. pominięte pliki) | przejrzyj `session log` |
| `Failed` | kopia nie powstała | przyczyna w `session log`, `[error]` |
| `Running` | sesja trwa | brak kolumny `Finished at` |

Stany `Success` i `Failed` zaobserwowano na serwerach Danaco; `Warning` i `Running` opisuje
dokumentacja producenta. Skrypt paczki przyjmuje: brak sukcesu w ciągu 26 h (harmonogram dzienny
plus zapas) to ALARM; ostatnia sesja inna niż `Success` albo nieudane sesje na liście to UWAGA.

## 10. Przepisy

Przepisy uruchamiane nie używają roota: sprawdzają zachowanie bez uprawnień, prawa gniazda, wersję
pakietu, licencję oraz skrypt oceny na danych w formacie `session list` i `session log` (wiersze
z serwerów Danaco). Odczyt agenta jest w przepisach bez uruchomienia. `SKILL_DIR` wskazuje paczkę.

### Przepis 1: bez roota agent jest niedostępny

```bash przepis
veeamconfig session list || echo "kod-$?"
# oczekiwane: Permission denied
# oczekiwane: veeamservice.sock
# oczekiwane: kod-255
```

### Przepis 2: prawa gniazda usługi

```bash przepis
stat -c '%A %U %G %n' /var/tmp/veeam/socket/veeamservice.sock
# oczekiwane: srw-rw---- root veeam
```

### Przepis 3: wersja agenta z bazy pakietów

```bash przepis
dpkg-query -W -f='${Package} ${Version}\n' veeam veeam-libs blksnap
# oczekiwane: veeam 13.1.1.4
# oczekiwane: blksnap 13.1.1.4
```

### Przepis 4: licencja programu

```bash przepis
grep -E '^License' /usr/share/doc/veeam/copyright
test -s /usr/share/veeam/EULA && head -1 /usr/share/veeam/EULA
# oczekiwane: License: Proprietary
# oczekiwane: END USER LICENSE AGREEMENT
```

### Przepis 5: ocena listy sesji (dane z danaco-nexus)

```bash przepis
cat > sesje.txt <<'TXT'
Job name                                           Type    ID                                      State    Created at        Started at        Finished at
vspc-tenant-cc1-878952-danaco-nexus-14d_retention  Backup  {94f2a449-b5d7-4b6c-a88a-f50f3e5e66c4}  Failed   2026-10-06 22:00  2026-10-06 22:00  2026-10-06 22:21
vspc-tenant-cc1-878952-danaco-nexus-14d_retention  Backup  {caeae055-1e6a-4d1a-9c68-ff14bb8913f2}  Failed   2026-10-07 22:00  2026-10-07 22:00  2026-10-07 22:45
vspc-tenant-cc1-878952-danaco-nexus-14d_retention  Backup  {336de46c-a036-4c58-81b9-8f0c964bba32}  Success  2026-10-08 22:00  2026-10-08 22:00  2026-10-09 03:43
Total amount: 3
TXT
python3 $SKILL_DIR/scripts/ocen-sesje-veeam.py sesje sesje.txt --teraz '2026-10-09 18:00' || echo "kod-$?"
# oczekiwane: werdykt: UWAGA
# oczekiwane: ostatni sukces: 2026-10-08 22:00 (20.0 h temu)
# oczekiwane: kod-1
```

### Przepis 6: brak udanej kopii w oknie

```bash przepis
cat > sesje.txt <<'TXT'
Job name               Type    ID                                      State    Created at        Started at        Finished at
zadanie-testowe-14d    Backup  {943519a5-624a-4dcf-a8fb-ce317e533813}  Failed   2026-10-06 22:00  2026-10-06 22:00  2026-10-06 23:36
zadanie-testowe-14d    Backup  {1dbbb51c-1428-4231-9f86-076d317ac6a2}  Failed   2026-10-07 22:00  2026-10-07 22:00  2026-10-07 22:00
Total amount: 2
TXT
python3 $SKILL_DIR/scripts/ocen-sesje-veeam.py sesje sesje.txt --teraz '2026-10-08 08:00' || echo "kod-$?"
# oczekiwane: werdykt: ALARM
# oczekiwane: brak udanej kopii w ciągu 26 h
# oczekiwane: kod-2
```

### Przepis 7: przyczyna nieudanej sesji z dziennika

```bash przepis
cat > log.txt <<'TXT'
2026-10-06 22:00:07 UTC [info] Job vspc-tenant-cc1-878952-danaco-nexus-14d_retention started at 2026-10-06 22:00:07 UTC
2026-10-06 22:01:40 UTC [info] Creating volume snapshot
2026-10-06 22:03:31 UTC [info] Backed up md2 320 MB at 2.5 MB/s
2026-10-06 22:05:48 UTC [error] Backing up md5 24.3 GB at 29.4 MB/s (1%)
2026-10-06 22:21:16 UTC [error] Failed to perform backup
2026-10-06 22:21:16 UTC [error] Snapshot overflow
2026-10-06 22:21:16 UTC [error] Processing finished with errors at 2026-10-06 22:21:16 UTC
TXT
python3 $SKILL_DIR/scripts/ocen-sesje-veeam.py log log.txt || echo "kod-$?"
# oczekiwane: Snapshot overflow
# oczekiwane: werdykt: ALARM
# oczekiwane: kod-2
```

### Przepis 8: dziennik udanej sesji

```bash przepis
cat > log.txt <<'TXT'
2026-10-08 22:15:55 UTC [info] Backed up md5 1.4 TB at 72.7 MB/s
2026-10-09 03:43:33 UTC [info] Releasing snapshot
2026-10-09 03:43:46 UTC [info] Processing finished at 2026-10-09 03:43:46 UTC
TXT
python3 $SKILL_DIR/scripts/ocen-sesje-veeam.py log log.txt
# oczekiwane: znaczniki: [info] 3
# oczekiwane: werdykt: OK
```

### Przepis 9: tekst spoza veeamconfig jest odrzucany

```bash przepis
veeamconfig session list > brak.txt 2>&1 || true
python3 $SKILL_DIR/scripts/ocen-sesje-veeam.py sesje brak.txt || echo "kod-$?"
# oczekiwane: to nie jest wynik veeamconfig session list
# oczekiwane: kod-3
```

### Przepis 10: zadania, sesje i ocena (wymaga roota)

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo); gniazdo veeamservice.sock dostępne tylko dla root i grupy veeam
sudo veeamconfig job list
sudo veeamconfig session list --7 | python3 $SKILL_DIR/scripts/ocen-sesje-veeam.py sesje
```

### Przepis 11: szczegóły i dziennik sesji (wymaga roota)

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo veeamconfig session info --id 336de46c-a036-4c58-81b9-8f0c964bba32
sudo veeamconfig session log --id 336de46c-a036-4c58-81b9-8f0c964bba32 | tail -5
```

### Przepis 12: stan kopii na danaco-server (wymaga roota i SSH)

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo) na innym serwerze przez SSH
ssh -o BatchMode=yes danaco-server 'sudo -n veeamconfig session list' | python3 $SKILL_DIR/scripts/ocen-sesje-veeam.py sesje --zadanie vspc-tenant-cc1-878952-danaco-server-14d_retention
```

## 11. Polecenia zmieniające: poza diagnostyką

Tych poleceń asystent diagnostyczny nie uruchamia. Rekomendację przekazuje właścicielowi.

| Polecenie | Skutek |
|---|---|
| `veeamconfig job start --name NAZWA` | uruchamia kopię poza harmonogramem: godziny obciążenia dysków i łącza, migawka |
| `veeamconfig job start ... --activeFull` | pełna kopia od zera (1,4 TB na danaco-nexus) |
| `veeamconfig session stop --id ID` | przerywa trwającą kopię |
| `veeamconfig job create`, `job edit`, `job delete` | zmienia albo usuwa zadanie |
| `veeamconfig schedule set`, `enable`, `disable` | zmienia harmonogram |
| `veeamconfig repository create`, `edit`, `delete`, `rescan` | zmienia repozytoria |
| `veeamconfig backup delete` | usuwa kopię z bazy albo dysku |
| `veeamconfig backup mount`, `restore`, `point restore` | montuje albo przywraca dane (nadpisanie woluminów) |
| `veeamconfig license install`, `remove` | zmienia licencję |
| `veeamconfig mode reset` | przełącza agenta w tryb samodzielny, odłącza od portalu |
| `veeamconfig config import`, `config export` | importuje albo zapisuje konfigurację |
| `veeamconfig grabLogs`, `patchIso`, `downloadIso` | zapisuje duże pliki na dysku |

Konfiguracją zarządza portal (`Mode: Read-only`), więc lokalne zmiany są niezgodne z modelem
zarządzania nawet wtedy, gdy program je przyjmie. Szczegóły: `references/uprawnienia-i-bezpieczenstwo.md`.

## 12. Serwer danaco-server

| Rzecz | Stan (09.10.2026) |
|---|---|
| `veeamconfig` | `/usr/bin/veeamconfig`, `sudo -n veeamconfig --version` → `v13.1.1.4` |
| pakiety | `veeam`, `veeam-libs`, `blksnap` 13.1.1.4, `veeamma` 9.3.0.35057 |
| bez roota | `Permission denied`, `Failed to connect: /var/tmp/veeam/socket/veeamservice.sock.` |
| zadanie | `vspc-tenant-cc1-878952-danaco-server-14d_retention`, codziennie 22:00 |
| tryb, licencja | `Read-only`, `Workstation` |

Polecenia: `ssh -o BatchMode=yes danaco-server 'sudo -n veeamconfig <polecenie>'`.

## 13. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Permission denied`, `Failed to connect ... veeamservice.sock`, kod 255 | brak roota | `sudo veeamconfig ...` |
| ten sam błąd mimo `sudo` | usługa `veeamservice` nie działa | `systemctl status veeamservice` |
| ID w nawiasach `{...}` | tak wypisuje lista | `--id` przyjmuje ID z nawiasami i bez |
| ALARM dla zadania, którego nie ma w `job list` | stare sesje usuniętego zadania | `--zadanie` w skrypcie |
| `veeamconfig ui` zawiesza sesję | interfejs pełnoekranowy | tylko polecenia tekstowe |
| `config show` nie istnieje | grupa `config` ma tylko `import` i `export` | `job info`, `mode info` |
| `[error]` przy wierszu `Backing up md5 ... (1%)` | błąd oznacza wolumin przetwarzany w chwili awarii | przyczyna w kolejnych wierszach |
| `Snapshot overflow` | przepełnienie miejsca migawki przy intensywnych zapisach | sekcja 14 i `references/interpretacja-sesji.md` |
| dziennik sesji po angielsku, daty UTC | program nie ma lokalizacji | podawaj czasy z dopiskiem UTC |

## 14. Diagnoza nieudanej kopii krok po kroku

1. `sudo veeamconfig session list --7` — które sesje mają `Failed`, od kiedy.
2. `sudo veeamconfig session log --id <ID>` — wiersze `[error]`; ostatni przed `Processing finished
   with errors` zwykle nazywa przyczynę.
3. `Snapshot overflow`: w czasie kopii na woluminie (na danaco-nexus `md5`) zapisano więcej zmian,
   niż mieści magazyn migawki. Sprawdź, co pisało intensywnie o 22:00–23:00 (`sar -d`, zadania
   nocne, kosz opróżniany o 21:45, kopia OVH), i dziennik `/var/log/veeam/blksnap.log`.
4. `Failed to perform an operation on the service provider side`: błąd po stronie repozytorium
   dostawcy — sprawdź kolejną sesję; powtarzający się błąd zgłasza właściciel dostawcy.
5. `sudo veeamconfig session info --id <ID>` — ile przetworzono przed błędem.
6. Kolejna udana sesja i `point list` — czy istnieje aktualny punkt przywracania.
7. Raport dla właściciela; zmian w zadaniu nie wykonujesz.

## 15. Weryfikacja wyniku

1. Odczyt pochodzi z `sudo` (bez komunikatu o gnieździe).
2. Ocena obejmuje każde zadanie z `job list`, a sesje usuniętych zadań są odnotowane osobno.
3. Dla każdej sesji `Failed` przyczyna pochodzi z `session log`, nie z domysłu.
4. Ostatni punkt przywracania (`point list`) ma `Is corrupt: false` i datę po ostatnim sukcesie.
5. Raport podaje czasy z oznaczeniem UTC i datę odczytu.

## 16. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Czy kopia serwera się udała?” | `session list --24`, skrypt `sesje` |
| „Kiedy była ostatnia udana kopia?” | skrypt `sesje` (wiersz `ostatni sukces`) |
| „Dlaczego kopia nocna padła?” | `session log --id`, skrypt `log`, sekcja 14 |
| „Jakie mamy punkty przywracania?” | `backup list`, `point list --backupId` |
| „Raport kopii obu serwerów” | to samo lokalnie i przez `ssh danaco-server`, tabela jak w sekcji 6 |
| „Uruchom kopię teraz” | poza diagnostyką; rekomendacja dla właściciela z kosztami (sekcja 11) |
| „Zmień retencję lub godzinę” | konfiguracją zarządza portal kopii; przekaż właścicielowi |

## 17. Raport z diagnozy

Raport zawiera: serwer, datę odczytu, zadania z `job list` (harmonogram, retencja, repozytorium),
sesje z ostatnich 7 dni ze stanem, przyczyny sesji `Failed` z dziennika, wiek ostatniego sukcesu,
ostatni punkt przywracania, werdykt skryptu `ocen-sesje-veeam.py` i rekomendację.

## 18. Pytania i odpowiedzi

**Czy `veeamconfig` działa bez `sudo`?** Nie, nawet `--version`. Kod wyjścia 255.

**Czy mogę uruchomić kopię, żeby sprawdzić, czy działa?** Nie w diagnostyce. Pełna kopia danaco-nexus
trwa kilka godzin i przesyła setki gigabajtów; decyzja należy do właściciela.

**Dlaczego dwie sesje `Failed`, a kopia jest?** Sesja z 08.10 ma `Success` i punkt przywracania `Full`
z 08.10 22:03. Wcześniejsze błędy nie unieważniają późniejszej kopii.

**Co znaczy `Read-only`?** Agent jest zarządzany przez portal kopii; lokalnie tylko odczyt.

**Gdzie są pełne dzienniki agenta?** `/var/log/veeam/` (grupa `veeam`, czytelne przez `sudo`).

## 19. Dzienniki agenta na dysku

| Ścieżka | Zawartość |
|---|---|
| `/var/log/veeam/Backup/<zadanie>/Session_<data>_<czas>_{<ID>}/` | pełne dzienniki każdej sesji |
| `/var/log/veeam/blksnap.log` | moduł migawek: utworzenie, zniszczenie, błędy migawki |
| `/var/log/veeam/bdevfilter.log` | filtr urządzeń blokowych |
| `/var/log/veeam/config/veeamconfig.log` | każde wywołanie `veeamconfig` (także odczyty) |
| `/var/log/veeam/veeaminstaller.*.log.gz` | instalacje i aktualizacje agenta |

Katalog ma prawa `drwxrws--- root veeam`, więc czytasz go przez `sudo`. Przy nieudanych sesjach
06.10 i 07.10 `blksnap.log` zawiera `ERR :Set snapshot device is corrupted for [9:5] with error code 28`:
urządzenie 9:5 to `md5`, kod 28 to `ENOSPC` (brak miejsca na zmiany migawki). To potwierdza
przyczynę `Snapshot overflow` z dziennika sesji.

```bash
sudo grep -E 'ERR|overflow' /var/log/veeam/blksnap.log | tail -5
```

## 20. Punkty przywracania

`sudo veeamconfig backup list` podaje kopię (`Backup ID`), a `sudo veeamconfig point list --backupId
<ID>` jej punkty. Na danaco-nexus 09.10.2026: jeden punkt `Full` z 2026-10-08 22:03, `Is corrupt:
false`. Pierwsza pełna kopia powstała dopiero w trzeciej sesji (dwie poprzednie przerwał
`Snapshot overflow`). Retencja 14 dni oznacza, że lista punktów rośnie do 14 dziennych punktów.
Montowanie i przywracanie punktu (`point mount`, `point restore`) to operacje poza diagnostyką.

## 21. Zasady bezpieczeństwa

- Każdy odczyt przez `sudo`; nie dopisujesz kont do grupy `veeam` i nie zmieniasz praw gniazda.
- Nie uruchamiasz `veeamconfig ui` (interfejs pełnoekranowy) w sesji agenta.
- Nie wykonujesz poleceń z sekcji 11; opisujesz je jako rekomendację dla właściciela.
- Identyfikatory zadań, repozytorium i dzierżawcy portalu to dane wewnętrzne — nie publikujesz ich
  poza zespołem.

## 22. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| zadanie (job) | definicja kopii: co, dokąd, kiedy, z jaką retencją |
| sesja | jeden przebieg zadania z wynikiem `Success`, `Warning`, `Failed` |
| repozytorium | miejsce przechowywania kopii (tu chmurowe, dostawca OVHcloud) |
| punkt przywracania | stan maszyny z chwili kopii, do odtworzenia |
| migawka (snapshot) | zamrożony obraz woluminu na czas kopii (moduł `blksnap`) |
| `Snapshot overflow` | przepełnienie miejsca na zmiany zapisywane w czasie migawki |
| retencja | jak długo przechowywane są punkty (14 dni) |
| niezmienność (immutability) | okres, w którym kopii nie da się usunąć ani zmienić (4 dni) |
| portal kopii | konsola dostawcy zarządzająca agentem (`Read-only` lokalnie) |

## 23. Licencja programu

- Veeam Agent for Linux 13.1.1.4 (`veeamconfig`): oprogramowanie komercyjne, `License: Proprietary`
  w `/usr/share/doc/veeam/copyright` (© Veeam Software Group GmbH). Używanie wymaga akceptacji umowy
  licencyjnej `/usr/share/veeam/EULA` (END USER LICENSE AGREEMENT, aktualizacja 11.04.2025). Licencja
  agenta na serwerach: `License source: administrator`, `Mode: Workstation`.
- Komponenty firm trzecich: `/usr/share/veeam/3rdPartyNotices.txt`. `sudo veeamconfig agreement show`
  na danaco-nexus: `Veeam End User Software license agreement accepted: yes` i to samo dla licencji
  komponentów firm trzecich.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 24. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/interpretacja-sesji.md](references/interpretacja-sesji.md) | gdy oceniasz stan sesji, dziennik sesji, przyczynę błędu albo punkty przywracania |
| [references/polecenia-i-opcje.md](references/polecenia-i-opcje.md) | gdy potrzebujesz pełnej listy poleceń, opcji i formatu wyników |
| [references/uprawnienia-i-bezpieczenstwo.md](references/uprawnienia-i-bezpieczenstwo.md) | gdy widzisz `Permission denied` albo zlecenie dotyczy polecenia zmieniającego |
| [scripts/ocen-sesje-veeam.py](scripts/ocen-sesje-veeam.py) | gdy chcesz ocenić `session list` albo wyciągnąć błędy z `session log` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `veeamconfig` · danaco-id-1220 · plik `SKILL.md`
