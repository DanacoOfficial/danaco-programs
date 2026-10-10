---
name: khal
description: "khal 0.13.1: kalendarz w wierszu poleceń na plikach .ics w katalogu vdir — dodawanie zdarzeń (new, także całodniowych i cyklicznych), lista i wyszukiwanie, wynik JSON do skryptów, import zaproszeń .ics, podgląd pliku bez importu (printics), kontrola poprawności plików przed importem. Używaj zawsze, gdy trzeba dodać spotkanie do kalendarza, wypisać terminy z zakresu dat, sprawdzić zawartość albo poprawność pliku .ics, zaimportować zaproszenie albo zdiagnozować przesunięte godziny po zmianie czasu. Synchronizację z serwerem CalDAV wykonuje vdirsyncer, kontakty vCard obsługuje khard, własny serwer CalDAV radicale."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0288
  program: khal
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "0.13.1"
---

# khal

khal czyta i zapisuje katalog vdir: jeden plik `.ics` na zdarzenie. Nie łączy się z serwerem —
to robi `vdirsyncer` — więc wszystko, co khal pokazuje, wynika z plików i z konfiguracji stref
czasowych. Większość błędów kalendarzy to złe strefy i powtórzone UID; obie rzeczy sprawdzaj
przed oddaniem.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `khal` → nakładka `bin/khal` (pakiety Ubuntu w `poczta/kalendarze-cli/program`) |
| wersja | `khal, version 0.13.1` |
| konfiguracja | zawsze `khal -c khal.conf` — zmienna `KHAL_CONFIG` jest ignorowana, a `~/.config` zamknięty |
| alias | `ikhal` (interfejs interaktywny — nie dla sesji agenta) |
| kontrola plików | `/usr/bin/python3 "$SKILL_DIR/scripts/sprawdz-vdir.py"` (biblioteki icalendar i vobject z instalacji khal) |

Kiedy co innego: synchronizacja z serwerem CalDAV lub między katalogami — `vdirsyncer`;
kontakty — `khard`; serwer CalDAV dla klienta — `radicale`; zaproszenia e-mailem — `msmtp`.

## Przepisy

Konfiguracja z `assets/khal.conf` ma oba ustawienia stref (`local_timezone` i
`default_timezone`) oraz formaty dat ISO. Bez `default_timezone` `khal new` zapisuje godzinę w UTC.

### Spotkanie, urlop i lista w formacie do skryptu

```bash przepis
# opcja-spoza-pomocy: --day-format — pomoc podpolecenia (khal list --help, khal import --help)
# opcja-spoza-pomocy: --format — pomoc podpolecenia (khal list --help, khal import --help)
mkdir -p praca && sed "s#KATALOG#$PWD#" "$SKILL_DIR/assets/khal.conf" > khal.conf
khal -c khal.conf new -a praca 2026-11-10 09:00 10:00 "Spotkanie z klientem" -l "Sala A"
khal -c khal.conf new -a praca 2026-12-01 "Urlop zespołu"
khal -c khal.conf list --day-format '' --format '{start-date} {start-time}-{end-time} {title}' 2026-11-10 2026-12-02
grep -h '^DTSTART' praca/*.ics | sort
# oczekiwane: 2026-11-10 09:00-10:00 Spotkanie z klientem
# oczekiwane: 2026-12-01 - Urlop zespołu
# oczekiwane: DTSTART;TZID=Europe/Warsaw:20261110T090000
# oczekiwane: DTSTART;VALUE=DATE:20261201
```

Nagłówki dni (`wtorek, …` albo `Tuesday, …`) zależą od `LANG` — w skryptach wyłączaj je
`--day-format ''` i podawaj `--format`. Pola formatu: `{start-date}`, `{start-time}`, `{end-time}`,
`{title}`, `{location}`, `{description}`, `{uid}`.

### Wynik JSON i wyszukiwanie

```bash przepis
# opcja-spoza-pomocy: --day-format — pomoc podpolecenia (khal list --help, khal import --help)
# opcja-spoza-pomocy: --json — pomoc podpolecenia (khal list --help, khal import --help)
mkdir -p praca && sed "s#KATALOG#$PWD#" "$SKILL_DIR/assets/khal.conf" > khal.conf
khal -c khal.conf new -a praca 2026-11-12 14:00 15:30 "Odbiór strony WWW" > /dev/null
khal -c khal.conf list --day-format '' --json title --json start --json end 2026-11-12 1d | jq -r '.[0] | .start + " do " + .end + " " + .title'
khal -c khal.conf search "Odbiór" > wynik.txt && head -1 wynik.txt
# oczekiwane: 2026-11-12 14:00 do 2026-11-12 15:30 Odbiór strony WWW
# oczekiwane: 2026-11-12 14:00-2026-11-12 15:30 Odbiór strony WWW
```

### Import zaproszenia i pułapka zmiany czasu

```bash przepis
# opcja-spoza-pomocy: --day-format — pomoc podpolecenia (khal list --help, khal import --help)
# opcja-spoza-pomocy: --format — pomoc podpolecenia (khal list --help, khal import --help)
# opcja-spoza-pomocy: --batch — pomoc podpolecenia (khal list --help, khal import --help)
mkdir -p praca && sed "s#KATALOG#$PWD#" "$SKILL_DIR/assets/khal.conf" > khal.conf
printf 'BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Danaco//PL\r\nBEGIN:VEVENT\r\nUID:standup-tzid@danaco\r\nDTSTAMP:20261001T080000Z\r\nDTSTART;TZID=Europe/Warsaw:20261019T090000\r\nDTEND;TZID=Europe/Warsaw:20261019T091500\r\nRRULE:FREQ=WEEKLY;COUNT=3\r\nSUMMARY:Stand-up TZID\r\nEND:VEVENT\r\nBEGIN:VEVENT\r\nUID:standup-utc@danaco\r\nDTSTAMP:20261001T080000Z\r\nDTSTART:20261019T070000Z\r\nDTEND:20261019T071500Z\r\nRRULE:FREQ=WEEKLY;COUNT=3\r\nSUMMARY:Stand-up UTC\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n' > zaproszenie.ics
khal -c khal.conf printics zaproszenie.ics > podglad.txt && head -1 podglad.txt
khal -c khal.conf import --batch -a praca zaproszenie.ics 2> /dev/null
khal -c khal.conf list --day-format '' --format '{start-date} {start-time} {title}' 2026-10-26 1d
# oczekiwane: 2 events found in zaproszenie.ics
# oczekiwane: 2026-10-26 08:00 Stand-up UTC
# oczekiwane: 2026-10-26 09:00 Stand-up TZID
```

Oba stand-upy 19.10 są o 9:00, ale po zmianie czasu 25.10 zdarzenie zapisane w UTC (`Z`)
przesuwa się na 8:00. Zdarzenia cykliczne zapisuj zawsze z `TZID`; UTC tylko dla momentu stałego
na całym świecie. `import --batch` nadpisuje zdarzenie o tym samym UID bez pytania — bez
`--batch` khal pyta i zawiesza sesję agenta.

### Kontrola plików przed importem albo synchronizacją

```bash przepis
mkdir -p praca
printf 'BEGIN:VCALENDAR\r\nVERSION:2.0\r\nBEGIN:VEVENT\r\nUID:urlop@danaco\r\nDTSTART;VALUE=DATE:20261201\r\nDTEND;VALUE=DATE:20261201\r\nSUMMARY:Urlop\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n' > praca/zly.ics
/usr/bin/python3 "$SKILL_DIR/scripts/sprawdz-vdir.py" praca || echo "kod=$?"
# oczekiwane: VCALENDAR bez PRODID
# oczekiwane: brak DTSTAMP
# oczekiwane: DTEND przed DTSTART (lub równe przy zdarzeniu całodniowym)
# oczekiwane: kod=1
```

Skrypt sprawdza pola wymagane (`VERSION`, `PRODID`, `UID`, `DTSTAMP`, `DTSTART`), kolejność i typy
dat, `TZID` bez `VTIMEZONE`, czas pływający, UTF-8, CRLF, zawijanie wierszy i powtórzone UID w
całym katalogu. Kod 1 oznacza błędy, które odrzuci serwer albo zepsują synchronizację.

## Zasady zapisu zdarzeń

| Zapis | Znaczenie | Kiedy |
|---|---|---|
| `DTSTART;TZID=Europe/Warsaw:20261019T090000` | 9:00 czasu warszawskiego także po zmianie czasu | spotkania lokalne, zawsze zdarzenia cykliczne |
| `DTSTART:20261019T070000Z` | stały moment UTC | webinar dla wielu stref |
| `DTSTART:20261020T150000` | czas pływający, każdy klient pokaże 15:00 u siebie | prawie nigdy |
| `DTSTART;VALUE=DATE:20261201` + `DTEND` dnia następnego | cały dzień (`DTEND` wyłączny) | urlopy, terminy |

UID identyfikuje zdarzenie przy każdej synchronizacji: przy generowaniu plików z bazy lub CSV
nadawaj UID deterministyczny (np. `zamowienie-<id>@domena`), nigdy losowy — inaczej każdy import
tworzy duplikaty. Zmiana treści to ten sam UID i nowy `DTSTAMP` (`SEQUENCE+1` dla zaproszeń).
Masowe zdarzenia generuj biblioteką `icalendar` (`cal.add_missing_timezones()` dodaje
`VTIMEZONE`), nie `cat <<EOF` — biblioteka robi CRLF i zawijanie wierszy.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Cannot find a config file` | `KHAL_CONFIG` albo brak `-c` | `khal -c khal.conf …` |
| spotkanie 10:00 pokazane jako 12:00 | brak `default_timezone` | obie strefy w `[locale]` |
| po zmianie czasu spotkanie godzinę wcześniej | `DTSTART` w UTC | `TZID` |
| całodniowe na 0 albo 2 dni | `DTEND` nie jest dniem następnym | `DTEND` = dzień po ostatnim dniu |
| to samo zdarzenie dwa razy | powtórzony UID w dwóch plikach | `sprawdz-vdir.py`, usuń duplikat |
| sesja wisi | `khal edit`, `interactive`, `ikhal`, `import` bez `--batch` | polecenia nieinteraktywne |
| `warning: Cannot find timezone … in .ics file` | plik bez `VTIMEZONE` | ostrzeżenie; zdarzenie i tak trafia z poprawną strefą |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/khal.conf` | konfiguracja kalendarza projektu (strefy, formaty ISO); podmień `KATALOG` |
| `scripts/sprawdz-vdir.py` | kontrola plików `.ics` i `.vcf` przed importem albo `vdirsyncer sync` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `khal` · danaco-id-0288 · plik `SKILL.md`
