---
skill: journalctl
danaco-id: danaco-id-1201
program: journalctl
plik: references/przyczyna-restartu.md
temat: "Dlaczego serwer się zrestartował: poprzednie rozruchy, zamknięcie czyste kontra przerwanie, kto zlecił restart"
---

# Przyczyna restartu serwera

## Kiedy czytać ten plik

Gdy ktoś pyta „dlaczego serwer się zrestartował", gdy usługi mają nowy czas startu bez zlecenia albo w dzienniku
jest luka. Zestaw dowodów zbiera `scripts/przyczyna-restartu.sh` (na danaco-nexus uruchom z domyślnym
`sudo journalctl`; bez uprawnień wynik jest niepełny).

## 1. Rozruchy

```bash
journalctl -q --no-pager --list-boots | tail -n 4
```

Wiersz ma numer względny (0 bieżący, −1 poprzedni), `_BOOT_ID`, czas pierwszego i ostatniego wpisu. Koniec
rozruchu −1 to czas restartu; początek rozruchu 0 to czas ponownego uruchomienia. Różnica to czas niedostępności.
10.10.2026 na danaco-nexus: rozruch −1 od 29.09 08:12:56 do 08.10 03:19:57, rozruch 0 od 08.10 03:22:06, czyli
2 minuty 9 sekund przerwy. Rozruch −2 trwał 28 sekund (28.09 03:21:27 do 03:21:55): krótki rozruch zwykle oznacza
kolejny restart zaraz po poprzednim.

## 2. Zamknięcie czyste czy przerwanie

| Dowód na końcu rozruchu −1 | Wniosek |
|---|---|
| `systemd-logind: System is rebooting` (lub `powering down`), `Reached target reboot.target`, `Shutting down.`, `Journal stopped` | zamknięcie czyste: ktoś lub coś zleciło restart |
| koniec bez `Journal stopped`, bez wierszy zamykania, ostatni wiersz to zwykła praca usług | przerwanie: zanik zasilania, twardy reset, panika jądra, zawieszenie sprzętu |
| `Kernel panic`, `BUG:`, `Oops` w ostatnich wierszach | panika lub błąd jądra |
| `watchdog did not stop`, `Watchdog timeout` | restart wymuszony przez nadzór sprzętowy |
| `Out of memory: Killed process 1 (systemd)` lub zabicie kluczowych procesów tuż przed końcem | restart po wyczerpaniu pamięci (rzadki, ale możliwy) |
| `Power key pressed`, `Received SIGPWR` | zdarzenie zasilania |

Rzeczywisty przykład (08.10.2026 03:18:42): `systemd-logind: System is rebooting.`, następnie
`Reached target reboot.target - System Reboot.` o 03:19:57 i `systemd-journald: Journal stopped`:
zamknięcie czyste, trwało 75 sekund.

## 3. Kto zlecił

| Wiersz | Źródło |
|---|---|
| `sudo[PID]: konto : ... COMMAND=/usr/sbin/reboot` lub `shutdown`, `systemctl reboot` | konto z `sudo`; w wierszu jest użytkownik i katalog |
| `unattended-upgrade` z `Rebooting` lub `Automatic-Reboot` | automatyczny restart po aktualizacji |
| `systemd-logind: System is rebooting` bez wiersza `sudo` | zlecenie z sesji lub z narzędzia (SSH, panel), szukaj `session-N.scope` blisko |
| `needrestart`, `apt` w dzienniku tuż przed zamknięciem | aktualizacja jądra lub bibliotek |

Polecenie szukające zlecenia:

```bash
sudo journalctl -q --no-pager -b -1 -o short-iso -g 'COMMAND=.*(reboot|shutdown|poweroff)|System is (rebooting|powering)|Automatic-Reboot|Rebooting' | cut -c1-200
```

Wiersze `sudo` zawierają pełny wiersz polecenia; przed wklejeniem do raportu przepuść je przez
`scripts/maskuj-sekrety.sh` (polecenie bywa z hasłem lub tokenem).

## 4. Co było przed restartem

```bash
sudo journalctl -q --no-pager -b -1 -n 200 -o short-iso -p warning | cut -c1-200      # ostatnie 200 ostrzeżeń i błędów
sudo journalctl -q --no-pager -b -1 -k -n 80 -o short-iso | cut -c1-200               # jądro tuż przed końcem
```

Przy przerwaniu bez zamknięcia szukaj: rosnących błędów dysku (`I/O error`), `soft lockup`, `Machine check`,
temperatury, OOM w ostatnich minutach, zaniku sieci. Brak jakichkolwiek ostrzeżeń i nagłe urwanie wskazuje na
zasilanie lub twardy reset; potwierdzenie dają logi sprzętu zarządzającego (BMC) i listy zdarzeń sprzętowych,
poza dziennikiem systemu.

## 5. Limity

Dziennik trwały sięga do pierwszego wpisu, który nie został wyparty przez limit (`SystemMaxUse=1G` na danaco-nexus).
Najstarszy dostępny wpis pokazuje pierwszy wiersz `--list-boots`. Jeżeli restart był dawniej, dziennika
może już nie być; wtedy szukaj w `/var/log/syslog*` i `/var/log/apt/history.log`
(starsze dzienniki tekstowe istnieją niezależnie od dziennika systemd).

## 6. Wynik diagnozy

W raporcie: czas restartu (koniec rozruchu −1, początek 0), rodzaj (czyste, przerwanie), zleceniodawca (konto,
usługa, automat) z cytowanym wierszem, czas niedostępności, co było tuż przed i dowód drugiego źródła (np.
`/var/log/apt/history.log`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `journalctl` · danaco-id-1201 · plik `references/przyczyna-restartu.md`
