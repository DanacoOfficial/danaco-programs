---
name: kalendarz-i-kontakty-caldav
description: "Paczka trzech narzędzi CalDAV/CardDAV w wierszu poleceń oparta na wspólnym formacie vdir — khal (kalendarz: dodawanie i listowanie zdarzeń z plików .ics), khard (kontakty: lista, wyszukiwanie, wizytówki vCard) i vdirsyncer (synchronizacja obu z serwerem CalDAV/CardDAV albo między dwoma katalogami lokalnymi). Sięgaj po ten skill przy \"dodaj spotkanie do kalendarza z wiersza poleceń\", \"wypisz kontakty klienta\", \"zsynchronizuj lokalne wizytówki z serwerem CalDAV\" — praktyczne zarządzanie terminarzem/książką adresową bez interfejsu graficznego, np. do integracji z automatyzacją agenta."
---

# khal + khard + vdirsyncer — kalendarz i kontakty CalDAV/CardDAV z wiersza poleceń

## 1. Co to jest i kiedy sięgać

Wspólny format **vdir**: katalog, w którym każdy plik to jedno zdarzenie (`.ics`, iCalendar,
RFC 5545) albo jedna wizytówka (`.vcf`, vCard, RFC 6350).
- **khal 0.13.1** — kalendarz: `new`, `list`, `calendar`, `printics` (podgląd pliku bez importu).
- **khard 0.20.1** — kontakty: `list [tekst]`, `show`, `email`, `phone`, `merge`.
- **vdirsyncer 0.20.0** — synchronizacja dwustronna: vdir ↔ serwer CalDAV/CardDAV (Radicale,
  Nextcloud, Fastmail…) albo vdir ↔ vdir.

Programy: przenośne pakiety Ubuntu w `/danaco-nexus/danaco-programs/poczta/kalendarze-cli/program` (nakładki w
`/danaco-nexus/danaco-programs/bin`), Python systemowy `/usr/bin/python3` + `PYTHONPATH` na `dist-packages` tej
instalacji (tam też `icalendar` 6.3.1 i `vobject` — używa ich skrypt kontrolny, sekcja 4).

**Kiedy nie:** API Google Calendar / Microsoft Graph bez CalDAV → osobny klient z OAuth; PST z
Outlooka → `readpst -c v` (`odzysk-i-porzadkowanie-danych`), potem tutaj; własny serwer CalDAV dla
klienta → `radicale`; dziesiątki tysięcy kontaktów z wyszukiwaniem → baza (`datasette`).

## 2. Wiedza dziedzinowa: co psuje kalendarze i książki adresowe

### Czas i strefy — najczęstsze źródło błędów (sprawdzone 01.10.2026)
Trzy sposoby zapisu godziny w `.ics`:
| Zapis | Znaczenie | Kiedy |
|---|---|---|
| `DTSTART;TZID=Europe/Warsaw:20261019T090000` | 9:00 czasu warszawskiego, także po zmianie czasu | spotkania lokalne, **zawsze w cyklicznych** |
| `DTSTART:20261019T070000Z` | stały moment UTC | zdarzenia globalne (webinar dla wielu stref) |
| `DTSTART:20261020T150000` (bez Z i TZID) | czas „pływający” — każdy klient pokaże 15:00 w swojej strefie | prawie nigdy; budzik „o 7 rano gdziekolwiek” |
| `DTSTART;VALUE=DATE:20261101` | cały dzień; `DTEND` = **dzień następny** (wyłącznie) | urlopy, terminy |

Próba: cotygodniowy stand-up od 19.10.2026 (zmiana czasu 25.10), `khal list`:
```
poniedziałek, 19.10.2026   09:00 Stand-up TZID   09:00 Stand-up UTC
poniedziałek, 26.10.2026   09:00 Stand-up TZID   08:00 Stand-up UTC   <- UTC „przesunęło się”
```
Wniosek: zdarzenia cykliczne zapisuj z `TZID`; „Z” tylko gdy moment ma być stały na świecie.

`khal new` z konfiguracją bez `default_timezone` zapisał spotkanie 10:00 jako UTC i wyświetlał je
jako 12:00 — `local_timezone` steruje tylko wyświetlaniem. W `[locale]` ustawiaj **oba**.

### Tożsamość rekordu: UID
- `UID` identyfikuje zdarzenie/kontakt przy każdej synchronizacji. Powtórzony UID w dwóch plikach
  → `vdirsyncer sync` kończy się błędem (`error: 'zly.ics' / 'tz.ics'`), a khal po cichu pokazuje oba.
- Przy imporcie z CSV/bazy UID **deterministyczny** (np. `klient-<id>@danaco` albo skrót e-maila),
  nigdy losowy przy każdym uruchomieniu — inaczej każdy import tworzy duplikaty zamiast aktualizacji.
- Zmiana treści = ten sam UID, nowy `DTSTAMP`/`LAST-MODIFIED` (i `SEQUENCE+1` dla zaproszeń).

### Wymagane pola (to sprawdza skrypt z sekcji 4)
- `.ics`: `VERSION:2.0`, `PRODID`, w każdym `VEVENT` — `UID`, `DTSTAMP` (UTC, z `Z`), `DTSTART`;
  `DTEND` po `DTSTART` i tego samego typu (data vs data-czas); nie `DTEND` razem z `DURATION`;
  dla każdego `TZID` blok `VTIMEZONE` (RFC 5545; Google i Radicale tolerują brak, starsze Outlooki
  nie).
- `.vcf` 3.0: `VERSION`, `FN`, **`N`** (`Nazwisko;Imię;;;` — wymagane, eksport do Outlooka bez
  niego gubi nazwisko), `UID`; telefony w E.164 (`+48123456789`) — wtedy działają na każdym
  telefonie i w każdym kraju.
- Kodowanie UTF-8, wiersze CRLF, zawijanie wierszy > 75 bajtów (folding) — biblioteki
  `icalendar`/`vobject` robią to same; ręczne `cat <<EOF` nie.

### Synchronizacja to nie kopia zapasowa
Sprawdzone: usunięcie pliku po stronie B i `vdirsyncer sync` → `Deleting item utc-001@danaco from
kal_a`. Kasowanie propaguje się w obie strony. Kopia zapasowa = archiwum katalogu vdir
(`tar`, `restic`, `borg`), nie para vdirsyncer.

## 3. Konfiguracja (sprawdzona)

```ini
# khal.conf — przekazuj ZAWSZE flagą: khal -c khal.conf …  (KHAL_CONFIG nie zadziałało)
[calendars]
[[praca]]
path = /ścieżka/vdir-praca
type = calendar            # discover = katalog z podkatalogami-kalendarzami
[locale]
local_timezone = Europe/Warsaw
default_timezone = Europe/Warsaw
timeformat = %H:%M
dateformat = %Y-%m-%d
```
```ini
# khard.conf — export KHARD_CONFIG=… (działa)
[addressbooks]
[[kontakty]]
path = /ścieżka/vdir-kontakty
[general]
default_action = list
editor = vim
merge_editor = vimdiff
```
```toml
# vdirsyncer.conf — export VDIRSYNCER_CONFIG=… (działa)
[general]
status_path = "/ścieżka/status/"
[pair serwer]
a = "lokalny"
b = "radicale"
collections = null             # obowiązkowe od 0.9; ["from a","from b"] dla wielu kolekcji
conflict_resolution = "b wins" # bez tego konflikt = błąd i rc=1
[storage lokalny]
type = "filesystem"
path = "/ścieżka/vdir/"
fileext = ".ics"
[storage radicale]
type = "caldav"                # "carddav" dla kontaktów
url = "http://127.0.0.1:PORT/jan/praca/"
username = "jan"
password.fetch = ["command", "cat", "/ścieżka/haslo"]   # plik 0600, nigdy hasło w konfiguracji
```
Zmienne środowiskowe ustawiaj w **tym samym** wywołaniu powłoki, które uruchamia polecenie —
kolejne, osobne wywołania (SSH, `run_program`) ich nie dziedziczą.

## 4. Kontrola poprawności: `references/sprawdz_vdir.py`

```bash
export PYTHONPATH=/danaco-nexus/danaco-programs/poczta/kalendarze-cli/program/usr/lib/python3/dist-packages
/usr/bin/python3 /danaco-nexus/danaco-programs/katalog/skille/kalendarz-i-kontakty-caldav/references/sprawdz_vdir.py vdir-praca vdir-kontakty
```
Sprawdza reguły z sekcji 2 (pola wymagane, typy i kolejność dat, `TZID` bez `VTIMEZONE`, czas
pływający, UTF-8, CRLF, folding, powtórzone UID w całym katalogu, E.164, ten sam e-mail w kilku
wizytówkach). Kod wyjścia 1 przy BŁĘDACH. Próba 01.10.2026 na 6 plikach: wykrył brak `PRODID` i
`DTSTAMP`, całodniowe `DTEND` = `DTSTART`, vCard 3.0 bez `N`, powtórzony UID (dwa przypadki),
telefon `123456` nie-E.164, e-mail w 3 wizytówkach — 6 błędów, 8 uwag. Uruchamiaj przed każdym
importem i przed pierwszym `sync` z serwerem klienta. Pojedynczy plik podejrzysz też bez importu:
`khal -c khal.conf printics plik.ics` (argument to **ścieżka pliku**, nie nazwa kalendarza).

## 5. Przepisy

### A. Zdarzenie z wiersza poleceń
```bash
khal -c khal.conf new -a praca 2026-11-10 09:00 10:00 "Spotkanie z klientem"   # godzinowe
khal -c khal.conf new -a praca 2026-12-01 "Urlop zespołu"                       # całodniowe
khal -c khal.conf list 2026-11-10 2026-12-02
khal -c khal.conf calendar 2026-11-10 2026-11-10    # siatka miesięcy + lista
```

### B. Masowy import z CSV — pliki generowane biblioteką, nie `cat <<EOF`
```python
import csv, hashlib, vobject
for w in csv.DictReader(open('klienci.csv', encoding='utf-8')):
    k = vobject.vCard()
    k.add('uid').value = 'klient-' + hashlib.sha1(w['email'].lower().encode()).hexdigest()[:16]
    k.add('fn').value = f"{w['imie']} {w['nazwisko']}"
    k.add('n').value = vobject.vcard.Name(family=w['nazwisko'], given=w['imie'])
    e = k.add('email'); e.value = w['email']; e.type_param = 'WORK'
    t = k.add('tel'); t.value = w['telefon']; t.type_param = 'CELL'
    open(f"vdir-kontakty/{k.uid.value}.vcf", 'w').write(k.serialize())
```
(uruchom `/usr/bin/python3` z `PYTHONPATH` jak w sekcji 4; sprawdzone 01.10.2026: 2 wizytówki z „Żółkiewska”, `sprawdz_vdir.py` 0 błędów 0 uwag, `khard list` poprawnie). Biblioteka robi CRLF i folding; UID z
e-maila → ponowny import nadpisuje zamiast dublować. Potem: `sprawdz_vdir.py`, `khard list`,
liczba plików = liczba wierszy CSV. Kalendarz analogicznie `icalendar.Event()` z `DTSTART` jako
`datetime` z `ZoneInfo("Europe/Warsaw")` i `cal.add_missing_timezones()` (dodaje `VTIMEZONE`; sprawdzone — plik bez uwag, khal pokazuje 09:00–10:00).
khard nie ma polecenia „import” — wizytówkę „importuje” się, kopiując `.vcf` do katalogu vdir.

### C. Synchronizacja z serwerem CalDAV (sprawdzone z Radicale 3.8.1 na 127.0.0.1)
```bash
curl -s -u "jan:$(< haslo)" -X MKCALENDAR http://127.0.0.1:PORT/jan/praca/   # 201 - nowy kalendarz
export VDIRSYNCER_CONFIG=$PWD/vdirsyncer.conf
vdirsyncer discover serwer      # „Saved for serwer: collections = null”
vdirsyncer sync serwer          # „Copying (uploading) item tz-001@danaco to radicale”
```
Czas całości 1,7 s. Kontrola po stronie serwera:
`curl -s -u "jan:$(< haslo)" http://127.0.0.1:PORT/jan/praca/ | /usr/bin/grep -c BEGIN:VEVENT`
= liczba zdarzeń lokalnie. Pliki na serwerze dostają nazwy UUID — identyfikuj zdarzenia po UID,
nie po nazwie pliku. Konfiguracja serwera — skill `radicale`.

### D. Konflikty
Ta sama pozycja zmieniona po obu stronach między synchronizacjami → bez `conflict_resolution`:
`error: Item ID: float-001@danaco / Item href on side A: … side B: …`, kod wyjścia 1, nic nie
zmienione (sprawdzone). Decyzja: `"a wins"`/`"b wins"` gdy jedna strona jest źródłem prawdy (np.
system klienta), w przeciwnym razie zostaw błąd i rozstrzygnij ręcznie. Po ustawieniu `"a wins"`:
`Doing conflict resolution for item float-001@danaco… Copying (updating) … to kal_b`.

### E. Kontakty: wyszukiwanie i listy do potoku
`khard list Kowalski` (szuka we wszystkich polach), `khard email`, `khard phone`,
`khard show -a kontakty UID`. Duplikaty osób: `sprawdz_vdir.py` (ten sam e-mail) → `khard merge`.

## 6. Typowe błędy — szybka diagnoza

| Objaw | Przyczyna | Działanie |
|---|---|---|
| godziny przesunięte o 1–2 h | brak `default_timezone` / zapis „Z” w zdarzeniu cyklicznym | sekcja 2 |
| po zmianie czasu spotkanie o innej godzinie | `DTSTART` w UTC | `TZID` |
| całodniowe zdarzenie na 2 dni / 0 dni | `DTEND` nie = następny dzień | `DTEND` wyłączny |
| duplikaty po każdym imporcie | losowy UID | UID deterministyczny |
| `collections parameter missing` | brak `collections` w `[pair]` | `collections = null` |
| `Cannot find a config file` (khal) | `KHAL_CONFIG` | `-c PLIK` |
| sync kończy się błędem z dwiema nazwami plików | powtórzony UID albo konflikt | `sprawdz_vdir.py`, sekcja 5D |
| zniknęły zdarzenia lokalnie | usunięte po drugiej stronie pary | kopia z archiwum, nie z pary |

## 7. Łańcuchy i weryfikacja

- PST → `readpst -c v` → `sprawdz_vdir.py` (duplikaty UID z PST są częste) → poprawki → `khard list`.
- CSV klienta → przepis B → `sprawdz_vdir.py` → `vdirsyncer sync` do serwera klienta.
- Własny serwer → `radicale` + przepis C.
- Bramki: `sprawdz_vdir.py` rc=0; liczba plików vdir = liczba rekordów źródła; po `sync` liczba
  `BEGIN:VEVENT`/`BEGIN:VCARD` na serwerze = lokalnie; ponowny `vdirsyncer sync` nic nie kopiuje.

## 8. Licencje

khal i vdirsyncer — BSD-3-Clause, khard — GPL-3.0+, icalendar — BSD, vobject — Apache-2.0.
Narzędzia nie przetwarzają danych poza plikami użytkownika.
