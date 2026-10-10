---
name: python-komunikacja
description: "Uruchamia Pythona 3.13 ze środowiskiem do poczty i kalendarzy (python-komunikacja): IMAPClient 4.1 do skrzynek IMAP, caldav 3.3 do serwerów CalDAV (Radicale, Nextcloud, Google), icalendar 7.3 do plików .ics i zaproszeń, recurring-ical-events do rozwijania zdarzeń cyklicznych z poprawną zmianą czasu. Używaj zawsze, gdy trzeba napisać skrypt czytający skrzynkę IMAP, utworzyć albo odczytać plik .ics, wysłać zaproszenie na spotkanie, policzyć terminy zdarzeń cyklicznych w zakresie dat, pobrać lub dodać rezerwacje w kalendarzu CalDAV klienta albo przygotować raport z kalendarza."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0322
  program: python-komunikacja
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "3.13.15"
---

# python-komunikacja

Osobny interpreter Pythona z bibliotekami poczty i kalendarza. Biblioteki nie są widoczne
z `python3` ani z innych środowisk — skrypt uruchamiaj tym poleceniem.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-komunikacja` → `/danaco-nexus/danaco-programs/serwery/python-komunikacja/srodowisko/bin/python` |
| Python | 3.13.15 |
| biblioteki | `imapclient` 4.1.0, `caldav` 3.3.1, `icalendar` 7.3.0, `recurring_ical_events` |
| serwer CalDAV do prób | `radicale` (lokalnie, na 127.0.0.1) |
| serwer IMAP do prób | brak — kod IMAP sprawdzaj na skrzynce klienta albo testowej |

Kiedy co innego: odczyt i wysyłka poczty bez pisania kodu — `himalaya`; synchronizacja kalendarza
z katalogiem plików — `vdirsyncer`; terminarz w konsoli — `khal`; kontakty — `khard`; serwer
kalendarzy — `radicale`; poczta testowa — `mailpit`.

## Przepisy

### Zdarzenie cykliczne i zmiana czasu

```bash przepis
python-komunikacja "$SKILL_DIR/scripts/utworz_wydarzenie.py" spotkania.ics "Spotkanie z klientem" 2026-10-12T10:00 60 "FREQ=WEEKLY;COUNT=4"
python-komunikacja "$SKILL_DIR/scripts/rozwin_cykliczne.py" spotkania.ics 2026-10-01 2026-12-01 | cut -f1
# oczekiwane: zapisano spotkania.ics
# oczekiwane: 2026-10-19T10:00:00+02:00
# oczekiwane: 2026-10-26T10:00:00+01:00
```

Strefa `ZoneInfo("Europe/Warsaw")` z `add_missing_timezones()` zachowuje godzinę 10:00 po zmianie
czasu (25 października przesunięcie +02:00 → +01:00). Zdarzenie bez strefy jest „pływające”,
a zapisane w UTC przesunie się o godzinę. Samo `walk("VEVENT")` pokazuje tylko wzorzec — terminy
daje `recurring_ical_events.of(kal).between(od, do)`, uwzględniając `EXDATE` i zmienione wystąpienia.

### Zaproszenie na spotkanie

```bash przepis
python-komunikacja "$SKILL_DIR/scripts/utworz_wydarzenie.py" zaproszenie.ics "Odbiór prac" 2026-10-20T14:30 30 --zaproszenie biuro@example.com jan@example.com
grep -E '^(METHOD|ORGANIZER|ATTENDEE)' zaproszenie.ics
python-komunikacja -c "import icalendar; k = icalendar.Calendar.from_ical(open('zaproszenie.ics', 'rb').read()); print([str(e['SUMMARY']) for e in k.walk('VEVENT')])"
# oczekiwane: METHOD:REQUEST
# oczekiwane: ATTENDEE;RSVP=TRUE:mailto:jan@example.com
# oczekiwane: ['Odbiór prac']
```

Zaproszenie wysyła się jako załącznik `text/calendar; method=REQUEST` wiadomości e-mail; przed
wysyłką do ludzi sprawdź je w `mailpit`.

### Rezerwacje w kalendarzu CalDAV

```bash przepis
echo 'jan:haslo-proby' > konta
radicale --server-hosts 127.0.0.1:38971 --auth-type htpasswd --auth-htpasswd-filename konta --auth-htpasswd-encryption plain --storage-filesystem-folder ./dane > radicale.log 2>&1 & r=$!
trap 'kill $r 2>/dev/null; wait $r 2>/dev/null || true' EXIT
for _ in $(seq 50); do curl -s --noproxy '*' -o /dev/null http://127.0.0.1:38971/ && break; sleep 0.1; done
NO_PROXY='*' python-komunikacja "$SKILL_DIR/scripts/caldav_rezerwacje.py" http://127.0.0.1:38971/ jan haslo-proby
# oczekiwane: kalendarze: ['Rezerwacje']
# oczekiwane: pazdziernik: ['Wizyta: Anna']
```

`principal().make_calendar(name=…)` zakłada kalendarz, `save_event(dtstart=…, summary=…, uid=…)`
dodaje zdarzenie, `search(start=…, end=…, event=True, expand=True)` zwraca zdarzenia z zakresu
(z rozwinięciem cyklicznych po stronie serwera). Nazwę kalendarza czytaj `get_display_name()`
(atrybut `name` jest przestarzały). Hasło konta (`plain` tylko w próbie) w produkcji z pliku 0600
albo zmiennej, a Radicale z kontami bcrypt.

## IMAP

```bash przepis-bez-uruchomienia
# powód: na serwerze nie ma skrzynki IMAP do prób; wymaga konta klienta
IMAP_HASLO="$(cat /danaco-nexus/danaco-projects/klient/sekrety/imap-haslo)" python-komunikacja - <<'PY'
import email, os
from imapclient import IMAPClient
with IMAPClient("imap.klient.pl", ssl=True) as s:
    s.login("biuro@klient.pl", os.environ["IMAP_HASLO"])
    s.select_folder("INBOX", readonly=True)
    for uid, dane in s.fetch(s.search(["UNSEEN", "SUBJECT", "faktura"]), ["RFC822"]).items():
        w = email.message_from_bytes(dane[b"RFC822"])
        print(uid, w["From"], w["Subject"], [c.get_filename() for c in w.walk() if c.get_filename()])
PY
```

`readonly=True` nie zmienia flag (wiadomości nie stają się przeczytane). Wyszukiwanie po polsku:
`s.search(["SUBJECT", "zamówienie"], charset="UTF-8")`. Długie nasłuchiwanie nowych wiadomości:
`s.idle()` i `s.idle_check(timeout=…)`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError: icalendar` | skrypt uruchomiony `python3` | `python-komunikacja` |
| godzina zdarzenia przesunięta po zmianie czasu | zapis w UTC albo bez strefy | `ZoneInfo("Europe/Warsaw")`, `add_missing_timezones()` |
| widać jedno zdarzenie zamiast serii | `walk("VEVENT")` | `recurring_ical_events.of(…).between(…)` |
| `DeprecationWarning: The 'name' attribute` | stare API caldav | `get_display_name()` |
| połączenie z lokalnym serwerem przez pośrednika | zmienne proxy | `NO_PROXY='*'` dla adresów 127.0.0.1 |
| wiadomości IMAP oznaczone jako przeczytane | `select_folder` bez `readonly` | `readonly=True` przy odczycie |

## Pliki paczki

- `scripts/utworz_wydarzenie.py` — sięgaj po niego, gdy trzeba zapisać zdarzenie, serię albo
  zaproszenie `.ics` ze strefą Europe/Warsaw.
- `scripts/rozwin_cykliczne.py` — terminy wszystkich zdarzeń pliku `.ics` w zakresie dat
  (raporty, kontrola kolizji).
- `scripts/caldav_rezerwacje.py` — wzorzec klienta CalDAV: kalendarz, dwa zdarzenia, wyszukiwanie
  w zakresie dat.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-komunikacja` · danaco-id-0322 · plik `SKILL.md`
