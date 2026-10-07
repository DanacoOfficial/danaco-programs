# Ściągawka formatów vCard i iCalendar do generowania plików wprost

## vCard 3.0 — pola najczęściej potrzebne przy imporcie danych klienta

```
BEGIN:VCARD
VERSION:3.0
UID:unikalny-identyfikator-001
FN:Jan Kowalski
N:Kowalski;Jan;;;
ORG:Danaco Sp. z o.o.
TITLE:Kierownik projektu
EMAIL;TYPE=WORK:jan.kowalski@example.com
EMAIL;TYPE=HOME:jan.prywatnie@example.com
TEL;TYPE=CELL:+48123456789
TEL;TYPE=WORK,VOICE:+48221234567
ADR;TYPE=WORK:;;ul. Przykładowa 1;Warszawa;;00-001;Polska
URL:https://example.com
NOTE:Kontakt pozyskany przez formularz strony.
BDAY:1985-06-15
END:VCARD
```

Uwagi praktyczne:
- `UID` **musi być unikalny** w obrębie całej książki adresowej (katalogu vdir) — khard/vdirsyncer
  używają go do rozpoznania „to ten sam kontakt” przy synchronizacji; przy masowym imporcie z CSV
  generuj UID np. z hashu e-maila albo numeru klienta z systemu źródłowego, nigdy losowo przy
  każdym uruchomieniu skryptu (inaczej powtórny import tworzy duplikaty zamiast aktualizować).
- Pole `N` (ustrukturyzowane nazwisko: Nazwisko;Imię;DrugieImię;Prefiks;Sufiks) jest **oddzielne**
  od `FN` (pełna nazwa do wyświetlenia) — khard pokazuje głównie `FN`, ale niektóre programy
  synchronizujące/eksportujące (np. do Outlooka) wymagają poprawnie wypełnionego też `N`.
- Nazwa pliku w katalogu vdir **nie musi** odpowiadać `UID`, ale dobra praktyka to
  `<UID>.vcf` — ułatwia ręczną diagnostykę bez otwierania każdego pliku.

## iCalendar (.ics) — zdarzenie z pełną specyfikacją strefy czasowej

```
BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//Danaco//Nexus//PL
BEGIN:VEVENT
UID:zdarzenie-001@danaco
DTSTAMP:20260928T120000Z
DTSTART;TZID=Europe/Warsaw:20261110T090000
DTEND;TZID=Europe/Warsaw:20261110T100000
SUMMARY:Spotkanie z klientem Danaco
DESCRIPTION:Omówienie zakresu projektu Q4.
LOCATION:Sala konferencyjna A
END:VEVENT
END:VCALENDAR
```

Uwagi praktyczne:
- `DTSTART;TZID=Europe/Warsaw:...` (strefa czasowa **jawnie w samym pliku**) jest odporniejsze na
  pułapkę opisaną w głównym pliku SKILL.md (`default_timezone` w konfiguracji `khal`) — jeśli
  agent generuje pliki `.ics` bezpośrednio (z pominięciem `khal new`), warto zawsze dodawać
  `TZID` explicite zamiast polegać na konfiguracji odczytującego programu.
- `DTSTAMP` (znacznik czasu **utworzenia wpisu w kalendarzu**, zawsze w UTC z `Z` na końcu) różni
  się od `DTSTART`/`DTEND` (czas **samego wydarzenia**) — częsta pomyłka przy ręcznym pisaniu
  plików ICS od zera.
- Wydarzenie cykliczne: dodaj `RRULE:FREQ=WEEKLY;BYDAY=MO;COUNT=10` (co poniedziałek, 10
  wystąpień) wewnątrz `VEVENT` — khal poprawnie rozwija reguły powtarzania przy `khal list`.

## Zestawienie: kiedy generować plik ręcznie, a kiedy przez polecenie narzędzia

| Sytuacja | Zalecane podejście |
|---|---|
| Pojedyncze, jednorazowe dodanie przez człowieka | `khal new`/interaktywny `khard new` |
| Masowy import z CSV/bazy danych klienta | generowanie plików `.vcf`/`.ics` wprost skryptem (wzorzec z przepisu 3 głównego pliku) — szybsze, bez N wywołań procesu narzędzia w pętli |
| Synchronizacja z zewnętrznym serwerem CalDAV/CardDAV | zawsze przez `vdirsyncer`, nigdy ręczna manipulacja plikami po stronie zdalnej |
| Jednorazowa migracja/kopia zapasowa | para `vdirsyncer` typu `filesystem`↔`filesystem`, bez potrzeby żadnego serwera |
