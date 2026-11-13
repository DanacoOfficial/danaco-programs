---
skill: veeamconfig
danaco-id: danaco-id-1220
program: veeamconfig
plik: references/interpretacja-sesji.md
temat: "Ocena sesji kopii Veeam: stany, szczegóły session info, dziennik session log, przyczyny błędów z serwerów Danaco, progi skryptu oceny"
---

# Interpretacja sesji kopii Veeam

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy masz wynik `sudo veeamconfig session list`, `session info` albo
`session log` i musisz ocenić, czy kopia jest aktualna, dlaczego sesja się nie powiodła i co
przekazać właścicielowi. Przykłady pochodzą z danaco-nexus i danaco-kvm-gra2 (06–09.10.2026).

## 1. Lista sesji

```text
Job name                                           Type    ID                                      State    Created at        Started at        Finished at
vspc-tenant-cc1-878952-danaco-nexus-14d_retention  Backup  {94f2a449-b5d7-4b6c-a88a-f50f3e5e66c4}  Failed   2026-10-06 22:00  2026-10-06 22:00  2026-10-06 22:21
vspc-tenant-cc1-878952-danaco-nexus-14d_retention  Backup  {336de46c-a036-4c58-81b9-8f0c964bba32}  Success  2026-10-08 22:00  2026-10-08 22:00  2026-10-09 03:43
Total amount: 3
```

Kolumny oddzielają co najmniej dwie spacje; nazwa zadania nie ma spacji. Czasy są w strefie serwera
(UTC na obu serwerach). Domyślnie lista obejmuje wszystkie sesje w bazie; `--24` i `--7` zawężają
okno, `--jobId` zadanie. Na końcu jest wiersz `Total amount: N`.

## 2. Stany

| Stan | Co oznacza | Co zrobić |
|---|---|---|
| `Success` | kopia powstała bez błędów | nic; sprawdź wiek względem harmonogramu |
| `Warning` | kopia powstała z ostrzeżeniami | `session log`, wiersze inne niż `[info]` |
| `Failed` | kopia nie powstała | `session log`, ostatnie wiersze `[error]` |
| `Running` | trwa | brak `Finished at`; nie oceniaj jako błędu |

Na serwerach Danaco zaobserwowano `Success` i `Failed`. Dziennik sesji zawierał znaczniki `[info]`
i `[error]`; skrypt liczy każdy znacznik w nawiasach kwadratowych.

## 3. Progi skryptu `ocen-sesje-veeam.py sesje`

| Warunek | Werdykt |
|---|---|
| brak sesji na liście | ALARM |
| brak `Success` w ciągu `--maks-godzin` (domyślnie 26 h) | ALARM |
| ostatnia sesja ma stan inny niż `Success` i `Running` | UWAGA |
| na liście są `Failed` albo `Warning`, ale ostatnia jest udana | UWAGA |
| pozostałe | OK |

26 h to doba harmonogramu (22:00) plus zapas na kopię trwającą kilka godzin (sesja z 08.10 trwała
5 h 43 min). Opcja `--teraz 'RRRR-MM-DD GG:MM'` ustala chwilę odniesienia, `--zadanie` ogranicza ocenę
do zadań istniejących w `job list`.

## 4. `session info`

| Pole | Przykład (sesja udana 08.10) | Znaczenie |
|---|---|---|
| `State` | `Success` | stan |
| `Creation time`, `Start time`, `End time` | 2026-10-08 22:00:03 → 2026-10-09 03:43:46 | czas trwania 5 h 43 min |
| `Processed` | 1.4 TB | dane odczytane ze źródła |
| `Transferred` | 838.2 GB | dane wysłane po kompresji i deduplikacji |
| `Attempt` | `#1 from 1` | ponowienia wyłączone w zadaniu |
| `OIB ID` | identyfikator punktu | łączy sesję z punktem przywracania |

Dla nieudanej sesji 06.10: `Processed: 40.6 GB`, `Transferred: 14.7 GB` — kopia przerwana na
początku woluminu `md5`.

## 5. Dziennik sesji

Wiersz: `RRRR-MM-DD GG:MM:SS UTC [znacznik] treść`. Typowy przebieg udany:

1. `Job ... started`, `Preparing to backup`, `Creating volume snapshot`.
2. `Starting full backup to [...]` albo przyrostowa, `Network traffic will be encrypted`.
3. `Backed up <wolumin> <rozmiar> at <prędkość>` dla każdego woluminu (`nvme0n1`, `nvme1n1`, `md2`,
   `md3`, `md1`, `md5`).
4. `Releasing snapshot`, `Processing finished at ...`.

Nieudany: wiersz `[error]` przy woluminie przetwarzanym w chwili awarii (`Backing up md5 24.3 GB at
29.4 MB/s (1%)`), potem `Failed to perform backup`, przyczyna i `Processing finished with errors`.

## 6. Przyczyny zaobserwowane na serwerach Danaco

| Komunikat | Serwer, data | Znaczenie | Postępowanie |
|---|---|---|---|
| `Snapshot overflow` | nexus 06.10 i 07.10, server 06.10 | w czasie kopii zapisano więcej zmian, niż mieści magazyn migawki; `blksnap.log`: `Set snapshot device is corrupted for [9:5] with error code 28` (`md5`, `ENOSPC`) | ustalić, co pisało intensywnie w oknie kopii (`sar -d`, zadania nocne); rekomendacja dla właściciela: zmiana godziny kopii albo miejsca migawki w portalu |
| `Failed to perform an operation on the service provider side: CreateBackup` | server 07.10, sesja trwała 0 minut | błąd po stronie repozytorium dostawcy | sprawdzić następną sesję; przy powtórzeniu zgłoszenie do dostawcy przez właściciela |

Po obu błędach następna sesja (08.10) zakończyła się `Success` na obu serwerach.

## 7. Zadania usunięte

Sesje zostają w bazie po usunięciu albo zastąpieniu zadania. Na danaco-kvm-gra2 sesja 06.10 należy do
`vspc-tenant-cc1-878952-danaco-server-30d_retention`, którego `job list` już nie zawiera. Bez opcji
`--zadanie` skrypt oceni je jako ALARM (brak sukcesu) — porównuj z `job list`.

## 8. Punkty przywracania

`sudo veeamconfig backup list` → `Backup ID`; `sudo veeamconfig point list --backupId <ID>` →
punkty z kolumnami `OIB ID`, `Type` (`Full`), `Created at`, `Is corrupt`, `Retention`. Aktualność
kopii potwierdza punkt z datą po ostatniej sesji `Success` i `Is corrupt: false`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `veeamconfig` · danaco-id-1220 · plik `references/interpretacja-sesji.md`
