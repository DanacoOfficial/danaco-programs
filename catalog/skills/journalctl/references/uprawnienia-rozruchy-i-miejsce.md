---
skill: journalctl
danaco-id: danaco-id-1201
program: journalctl
plik: references/uprawnienia-rozruchy-i-miejsce.md
temat: "Kto widzi który dziennik, wskazówka Hint, sudo na danaco-nexus i grupy na danaco-kvm-gra2, poprzednie rozruchy, miejsce i limity dziennika"
---

# Uprawnienia, rozruchy i miejsce dziennika

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy `journalctl` zwraca pusty wynik albo wskazówkę `Hint`, gdy nie wiesz, czy
wynik obejmuje cały system, gdy szukasz zdarzeń sprzed restartu serwera albo gdy pytanie dotyczy
miejsca zajmowanego przez dziennik i jego limitów. Stan sprawdzono 09.10.2026.

## 1. Kto widzi który dziennik

`systemd-journald` zapisuje wpisy systemu do `system.journal`, a wpisy procesów kont o UID od 1000 do
osobnych plików `user-<UID>.journal`. Konto bez specjalnych grup czyta tylko swoje pliki.

| Konto | danaco-nexus | danaco-kvm-gra2 |
|---|---|---|
| `admin` (UID 1001) bez `sudo` | tylko własne wpisy; wskazówka `Hint` | cały dziennik (grupy `adm` i `systemd-journal`) |
| `admin` z `sudo` | cały dziennik | cały dziennik |
| `agent` (UID 1002) bez `sudo` | tylko własne wpisy (brak grup `adm`, `systemd-journal`) | nie dotyczy |
| konto `diagnostic` (powstanie) | zależy od grup nadanych przez właściciela | — |

Katalog `/var/log/journal` należy do `root:systemd-journal` i ma listę ACL z `group:adm:r-x`, więc
członkostwo w `adm` wystarcza do odczytu całości. Konto systemowe o UID poniżej 1000 nie ma własnego
pliku dziennika: jego wpisy idą do dziennika systemowego, więc bez grupy `adm` nie zobaczy nawet
swoich wpisów. Przy zakładaniu konta `diagnostic` warto to uwzględnić.

## 2. Objawy braku uprawnień

| Objaw | Znaczenie |
|---|---|
| `Hint: You are currently not seeing messages from other users and the system.` na stderr | czytasz tylko dziennik konta |
| `-- No entries --` przy `-k` albo `-u ssh` | brak dostępu do dziennika systemowego, nie brak zdarzeń |
| `--disk-usage` pokazuje mniej niż limit | liczone są tylko pliki dostępne dla konta (440.6M zamiast 1G) |
| `-p err -b` pokazuje błędy tylko programów konta | jak wyżej |

Kod wyjścia we wszystkich tych przypadkach to 0. Pewny test dostępu: `journalctl -q -k -b -n 1`; jądro
zawsze coś zapisuje po rozruchu, więc pusty wynik oznacza brak dostępu do dziennika systemowego.

## 3. Praca przez sudo i przez SSH

Na danaco-nexus konto `danaco-official` ma `sudo` bez hasła; pełny dziennik czytasz
`sudo journalctl ...`. W przepisach paczki `sudo` jest zakazane (przepisy uruchamia test w piaskownicy
bez roota), dlatego przepisy z `sudo` są oznaczone jako `przepis-bez-uruchomienia`.

Na danaco-kvm-gra2 konto `danaco-official` czyta dziennik bez `sudo`:

```bash
ssh -o BatchMode=yes danaco-kvm-gra2 'journalctl -q --no-pager -p err -b -o short-iso | tail -n 30'
ssh -o BatchMode=yes danaco-kvm-gra2 'journalctl -q --no-pager -u caddy.service --since "-1h" -o short-iso'
```

Polecenie w pojedynczym cudzysłowie wykonuje się na zdalnym serwerze; potok `| tail` też. Język
zdalnej sesji to angielski (`Operation not permitted`, `Oct 09`), lokalnej — polski.

## 4. Rozruchy

`journalctl --list-boots` działa bez `sudo`, ale bez niego pokazuje tylko rozruchy, w których konto
coś zapisało. Z `sudo` na danaco-nexus 09.10.2026:

```text
-2 60d342b0d05d45c1a0c9a600a940817d Mon 2026-09-28 03:21:27 UTC Mon 2026-09-28 03:21:55 UTC
-1 58f3f50bb35f4f178fc542f8381ceb2a Mon 2026-09-28 16:44:56 UTC Thu 2026-10-08 03:19:57 UTC
 0 8b6627c8abbb4f96b129e6cab925d72a Thu 2026-10-08 03:22:06 UTC Fri 2026-10-09 18:30:02 UTC
```

Kolumny: numer względny, identyfikator rozruchu, pierwszy i ostatni wpis. Ostatni wpis rozruchu `-1`
(03:19:57) i pierwszy rozruchu `0` (03:22:06) wyznaczają przerwę — tu dwie minuty. Rozruch `-1`
kończy się wierszami `systemd-shutdown[1]: Sending SIGTERM to remaining processes...` i
`systemd-journald: Journal stopped`, czyli zamknięciem uporządkowanym. Co działo się tuż przed restartem:

```bash
sudo journalctl -q --no-pager -b -1 -n 100 -o short-iso
sudo journalctl -q --no-pager -b -1 -p warning -o short-iso | tail -n 40
```

Rozruch zakończony awarią (zanik zasilania, panika jądra) nie ma w końcówce komunikatów zamykania
(`systemd-shutdown`, `Journal stopped`); ostatni wpis urywa się w środku zwykłej pracy.
Nieistniejący numer (`-b -7`) daje `No journal boot entry found for the specified boot` i kod 1.

## 5. Miejsce i limity

| Rzecz | Wartość na danaco-nexus |
|---|---|
| katalog | `/var/log/journal/<machine-id>/` (dziennik trwały) |
| limit | `SystemMaxUse=1G`, `SystemKeepFree=5G` w `/etc/systemd/journald.conf.d/50-danaco-limit.conf` |
| zajętość z `sudo` | `Archived and active journals take up 1G in the file system.` |
| zajętość bez `sudo` | `... take up 440.6M ...` (tylko pliki dostępne dla konta) |
| danaco-kvm-gra2 | `... take up 402.7M ...` |

Przy osiągniętym limicie journald usuwa najstarsze pliki archiwalne; najstarszy dostępny wpis to
pierwszy wiersz `sudo journalctl --list-boots`. Czyszczenie ręczne (`--vacuum-time`, `--vacuum-size`,
`--vacuum-files`) kasuje pliki trwale i zmienia system — tylko na polecenie właściciela.

Główne źródła objętości pokaże ranking liczby wpisów:

```bash
sudo journalctl -q -b -o json --no-pager --output-fields=SYSLOG_IDENTIFIER | jq -r .SYSLOG_IDENTIFIER | sort | uniq -c | sort -rn | head
```

Na danaco-nexus wiele wpisów to `[UFW BLOCK]` od jądra (odrzucone połączenia z internetu, priorytet
`warning`). To normalne przy zaporze z logowaniem; ich liczba nie jest objawem awarii.

## 6. Spójność plików

`sudo journalctl --verify` sprawdza pliki dziennika i wypisuje `PASS` albo `FAIL` dla każdego. Plik
uszkodzony przez twardy restart dostaje przy kolejnym uruchomieniu journald sufiks `~` i jest
odkładany; `journalctl` czyta z niego to, co da się odczytać.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `journalctl` · danaco-id-1201 · plik `references/uprawnienia-rozruchy-i-miejsce.md`
