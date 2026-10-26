---
skill: journalctl
danaco-id: danaco-id-1201
program: journalctl
plik: references/usluga-i-zaleznosci.md
temat: "Usługa w dzienniku: -u a _SYSTEMD_UNIT, wyniki Result, łańcuch zależności, pętla restartów, pola _PID i SYSLOG_IDENTIFIER"
---

# Usługa i jej zależności w dzienniku

## Kiedy czytać ten plik

Gdy usługa nie wstaje, pada, restartuje się w pętli albo trzeba ustalić, która z kilku powiązanych jednostek
zawiodła pierwsza. Wzorce poniżej odtworzono 11.10.2026 na własnych jednostkach `danaco-proba-*`
(`scripts/jednostka-probna.sh`), a nie na usługach serwera.

## 1. Cztery sposoby wskazania usługi

| Filtr | Co zwraca | Kiedy |
|---|---|---|
| `-u nazwa.service` | wpisy procesów jednostki oraz wiersze `systemd` o niej (`UNIT=`) | pytanie „co się działo z usługą" |
| `_SYSTEMD_UNIT=nazwa.service` | tylko to, co procesy jednostki same napisały | „co usługa mówiła" |
| `_PID=1234` | wszystkie wpisy jednego procesu, także gdy zmienił jednostkę | proces wyróżniony w innym wierszu |
| `-t identyfikator` (`SYSLOG_IDENTIFIER=`) | wpisy programu o danej nazwie niezależnie od jednostki | proces uruchomiony poza usługą, `cron`, `sudo`, `sshd-session` |

W przykładowej jednostce próbnej `-u` pokazał 5 wierszy: `Started`, dwa wiersze programu,
`Main process exited` i `Failed with result`. `_SYSTEMD_UNIT=` pokazałoby tylko wiersze programu. Dlatego
do diagnozy zaczynaj od `-u`: wiersze `systemd` niosą kod wyjścia i wynik.

## 2. Wynik jednostki w dzienniku: znaczenie

Sprawdzone wiersze z jednostek próbnych i prawdziwego dziennika:

| Wiersz (fragment) | Znaczenie | Gdzie szukać przyczyny |
|---|---|---|
| `Main process exited, code=exited, status=2/INVALIDARGUMENT` + `Failed with result 'exit-code'` | program sam zakończył się z kodem 2 | wiersze programu tuż przed; konfiguracja, argumenty |
| `code=killed, status=9/KILL` + `Failed with result 'oom-kill'` | jądro zabiło proces z braku pamięci (limit jednostki albo cały serwer) | `scripts/oom-jadro.sh`, `references/jadro-oom-dysk-siec.md` |
| `Failed with result 'signal'` | proces dostał sygnał (SIGSEGV, SIGABRT, SIGKILL z zewnątrz) | `coredump`, `dmesg`, kto wysłał (`sudo journalctl _COMM=systemd-coredump`) |
| `Service reached runtime time limit. Stopping.` + `Failed with result 'timeout'` | przekroczono `RuntimeMaxSec` albo `TimeoutStartSec`/`TimeoutStopSec` | czas wykonania wobec limitu; blokada na I/O, sieci |
| `Scheduled restart job, restart counter is at N` | `Restart=` wznawia po awarii | liczba kolejnych upadków i odstęp `RestartSec` |
| `Start request repeated too quickly` | przekroczono `StartLimitBurst` w `StartLimitIntervalSec`; jednostka w stanie `failed` aż do ręcznego resetu | pierwszy upadek w serii, nie ostatni |
| `Dependency failed for X` | jednostka zależna nie wystartowała, bo wymaganie padło | jednostka z `Requires=`/`After=`: jej własny dziennik |
| `Failed to start X - opis` | start się nie udał (nie wiadomo jeszcze dlaczego) | wiersze zaraz przed |
| `X.service: Consumed 25.092s CPU time` | podsumowanie zużycia przy zatrzymaniu | pomocne przy wycieku zasobów |

Kod wyjścia 1 to ogólny błąd programu, 2 zwykle zły argument lub brak pliku, 126 i 127 problem z uruchomieniem
polecenia (uprawnienia, brak programu), 137 (=128+9) zabicie SIGKILL, 143 (=128+15) SIGTERM.

## 3. Pierwszy upadek w serii

Pętla restartów kończy się komunikatem o zbyt szybkim restarcie, ale przyczyna jest w pierwszym wierszu serii.
Na jednostce próbnej z `Restart=on-failure` i `StartLimitBurst=3` dziennik miał trzy cykle (`Started`, wiersz
programu, `Main process exited`, `Scheduled restart job`), a potem `Start request repeated too quickly` i
`Failed to start`. Wniosek: czytaj od pierwszego cyklu, nie od końcowego komunikatu. Polecenie:

```bash
bash $SKILL_DIR/scripts/jednostka-probna.sh restart      # odtworzenie
sudo journalctl -q --no-pager -u usluga.service --since "-30min" -o short-iso | grep -m 6 -E 'Started|Main process exited|Failed'
```

Liczbę upadków i stan pokaże `systemctl show -p NRestarts,Result,ExecMainStatus usluga.service`
(program `systemctl`).

## 4. Łańcuch zależności i kolejność awarii

Gdy kilka jednostek pada kolejno, kolejność czasu mówi, kto zawiódł pierwszy; reszta to skutki.
Odtworzony łańcuch (jednostki próbne `a`, `b`, `c`, 11.10.2026, wartości UTC):

| Czas | Jednostka | Wiersz | Rola |
|---|---|---|---|
| 00:17:33 | a | `brak pliku konfiguracji /nie/ma/partia.conf` (kod 2) | przyczyna |
| 00:17:35 | b | `Połączenie z kolejką odrzucone po 3 próbach` | skutek |
| 00:17:36 | c | `Połączenie z bazą przerwane` (dwa razy) | skutek, najwięcej wpisów |

Ranking według liczby wpisów wskazałby `c`; kolejność czasu wskazuje `a`. Narzędzie:

```bash
sudo journalctl -q --no-pager --since "-10min" -o json | bash $SKILL_DIR/scripts/pierwszy-blad.sh 3 10
```

Skrypt wypisuje najwcześniejszy wpis o priorytecie `err` lub wyższym z każdego źródła, od najwcześniejszego.
Pierwszy wiersz to hipoteza przyczyny, następne to kandydaci na skutki; potwierdź zależność w pliku
jednostki (`systemctl cat X`, program `systemctl`) i w treści wierszy (kolejka, baza, plik).

## 5. Wiersze `UNIT` i `INVOCATION_ID`

Wiersze `systemd[1]` o jednostce mają pole `UNIT=nazwa.service`; wiersze procesów mają `_SYSTEMD_UNIT`.
`statystyka-bledow.sh` i `podsumuj-bledy.sh` biorą `UNIT` przed `_SYSTEMD_UNIT`, więc awaria usługi jest
policzona na usługę, a nie na `systemd`. Każde uruchomienie jednostki ma `INVOCATION_ID`; filtr
`_SYSTEMD_INVOCATION_ID=ID` wskazuje wpisy jednego uruchomienia (przydatne przy usłudze uruchamianej cyklicznie
przez timer, gdy trzeba porównać dwa przebiegi).

## 6. Jednostki użytkownika

Jednostki uruchomione przez `systemd-run --user` czytasz `journalctl --user -u nazwa`. Wpisy trafiają do
dziennika konta; konto bez `sudo` widzi je bez dodatkowych uprawnień. Na danaco-nexus jednostki usług
systemowych (`danaco-nexus-*.service`) są w dzienniku systemowym i wymagają `sudo`.

## 7. Wzorce

| Pytanie | Polecenie |
|---|---|
| dlaczego usługa nie wstaje | `sudo journalctl -q --no-pager -u X.service -b -n 80 -o short-iso` i szukaj `Failed`, `exit-code`, `status=` |
| od kiedy pada | `sudo journalctl -q --no-pager -u X.service -b -g 'Failed with result' -o short-iso \| head -n 1` |
| ile razy padła w dobie | `sudo journalctl -q --no-pager -u X.service --since -1d -g 'Failed with result' -o cat \| wc -l` |
| co mówiła tuż przed śmiercią | `sudo journalctl -q --no-pager _SYSTEMD_UNIT=X.service --until "czas upadku" -n 20 -o short-iso` |
| jakie jednostki w ogóle istnieją w dzienniku | `sudo journalctl -F _SYSTEMD_UNIT \| grep wzorzec` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `journalctl` · danaco-id-1201 · plik `references/usluga-i-zaleznosci.md`
