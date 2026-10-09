---
name: poczta-narzedzia
description: Narzędzia poczty i kalendarza — testowy przechwytywacz SMTP z podglądem i REST API (`mailpit`), klient poczty CLI dla IMAP/SMTP/JMAP/Maildir z wynikiem JSON (`himalaya`), oraz środowisko `python-komunikacja` z bibliotekami IMAPClient, caldav, icalendar i recurring-ical-events. Sięgaj po ten skill, gdy trzeba przetestować wysyłkę poczty transakcyjnej aplikacji klienta BEZ ryzyka wysłania czegokolwiek na prawdziwy adres, przygotować/odczytać wiadomość w lokalnym formacie Maildir, albo wygenerować/rozwinąć cykliczne zdarzenie kalendarzowe (iCalendar/RRULE) w pełni offline.
license: Mailpit — licencja MIT. Himalaya — licencja MIT. IMAPClient — licencja New BSD. caldav — licencja GNU GPLv3. icalendar — licencja BSD-2-Clause. recurring-ical-events — licencja LGPL-3.0. Wszystkie wolne, bez ograniczeń komercyjnych.
---

# poczta-narzedzia — mailpit, himalaya, python-komunikacja

## 1. Co to jest i kiedy sięgać

- **mailpit 1.31.3** — serwer SMTP „pułapka”: przyjmuje pocztę, nigdzie jej nie wysyła, pokazuje w
  panelu i REST API, a do tego **ocenia** wiadomość: zgodność HTML z klientami poczty, działanie
  linków, nagłówki `List-Unsubscribe`. Standard testowania poczty transakcyjnej i newsletterów.
- **himalaya 2.1.0** — klient poczty CLI (IMAP, SMTP, Maildir, JMAP, Gmail, Graph), wynik `--json`.
- **python-komunikacja** — Python z `imapclient` 4.1.0, `caldav` 3.3.1, `icalendar`,
  `recurring-ical-events`.

**Kiedy nie:** prawdziwa wysyłka do klientów → serwer SMTP klienta / dostawca wysyłkowy;
migracja skrzynek → `imapsync` (`polaczenia-i-przesyl-danych`); kalendarz i kontakty CLI, import CSV,
kontrola plików `.ics`/`.vcf` → `kalendarz-i-kontakty-caldav`; serwer CalDAV → `radicale`;
budowa HTML maila (MJML) → `biblioteki-npm-do-osadzenia` (GrapesJS) — tutaj tylko jego ocena.

## 2. Mailpit — instancja testowa (sprawdzone 02.10.2026)

```bash
mailpit --listen 127.0.0.1:PORT_WWW --smtp 127.0.0.1:PORT_SMTP --database $PWD/mailpit.db \
  --disable-version-check --smtp-auth-accept-any --smtp-auth-allow-insecure > mailpit.log 2>&1 &
echo $! > mailpit.pid
curl -s http://127.0.0.1:PORT_WWW/readyz
```
- Wersja: `mailpit version` (podkomenda, nie `--version`). Domyślne porty `[::]:1025`/`[::]:8025`
  słuchają na **wszystkich interfejsach** — zawsze podawaj `127.0.0.1:PORT`.
- Aplikację klienta kierujesz na `127.0.0.1:PORT_SMTP` (bez TLS); `--smtp-auth-accept-any` pozwala
  jej logować się dowolnym hasłem. Test logowania prawdziwego: `--smtp-auth-file plik`
  (`login:hasło` w wierszu, plik 0600) zamiast `accept-any`.
- `--max 500` (domyślnie) — starsze wiadomości są usuwane; przy testach masowych zwiększ.
- `--allow-internal-http-requests` — tylko gdy kontrola linków ma sprawdzać adresy 127.0.0.1.
- Zatrzymanie: `kill $(cat mailpit.pid)`.

### API
| Endpoint | Do czego |
|---|---|
| `GET /api/v1/messages?limit=N` | lista (`ID`, `Subject`, `From`, `To`) |
| `GET /api/v1/search?query=…` | wyszukiwanie: `subject:"zamówienia"`, `to:jan@example.com`, `from:`, słowa z treści |
| `GET /api/v1/message/ID` | treść: `Text`, `HTML`, `Size`, załączniki, `ListUnsubscribe` |
| `GET /api/v1/message/ID/raw` | surowe źródło (MIME, nagłówki dokładnie jak wysłane) |
| `GET /api/v1/message/ID/html-check` | zgodność HTML/CSS z klientami poczty (`Total.Supported` %) |
| `GET /api/v1/message/ID/link-check` | status każdego linku i obrazu |
| `DELETE /api/v1/messages` `{"IDs":[…]}` | czyszczenie między scenariuszami |
Pułapka: pole `Text` w API jest **generowane z HTML**, gdy wiadomość nie ma części `text/plain`
(sprawdzone: wiadomość tylko-HTML miała `Text` 48 znaków). Obecność części tekstowej i nagłówków
sprawdzaj w `/raw`.

## 3. Jakość poczty transakcyjnej — kryteria i automatyczna ocena

### Co odróżnia dobry e-mail od przeciętnego (i co trafia do spamu)
- `From` z nazwą wyświetlaną i domeną nadawcy z SPF/DKIM/DMARC (to konfiguracja DNS — skill
  `bezpieczenstwo-poczty-i-biura`), `Date`, `Message-ID` z własną domeną.
- `multipart/alternative`: część **tekstowa i HTML** — brak tekstu obniża ocenę antyspamową i
  dostępność.
- HTML: `lang="pl"`, układ na tabelach, bez `display:flex`/`position`/`<video>` (część klientów,
  zwłaszcza Outlook, ich nie obsługuje), obrazy z `alt` i jawną szerokością, rozmiar < 102 kB
  (Gmail obcina dłuższe — „Wyświetl całą wiadomość”).
- Linki bezwzględne `https://`, działające (404 w potwierdzeniu zamówienia to realny problem
  obsługi klienta).
- Wiadomości marketingowe: nagłówki `List-Unsubscribe` (mailto i https) oraz
  `List-Unsubscribe-Post: List-Unsubscribe=One-Click` — od 2024 wymagane przez Gmail i Yahoo dla
  nadawców masowych.
- Treść: konkretny temat („Potwierdzenie zamówienia nr 1024”), kwoty z jednostką (`499,99 zł`,
  twarda spacja), dane kontaktowe.

### Pomiar (sprawdzone 02.10.2026)
| Wiadomość | HTML wspierany | Linki | Uwagi |
|---|---|---|---|
| dobra: tekst+HTML, `lang`, `alt`, `List-Unsubscribe` + One-Click | **92,3 %** (`<body>` i `width` częściowo) | 2 × 404 (adresy przykładowe) | — |
| słaba: tylko HTML z `display:flex`, `position`, `<video>`, bez nagłówka `Date` | **82,1 %** | 1 × `connection refused` | brak `lang`, obraz bez `alt` |

### Skrypt `references/sprawdz_mail.py`
```bash
P=/danaco-nexus/danaco-programs/katalog/skille/poczta-narzedzia/references/sprawdz_mail.py
python3 $P http://127.0.0.1:PORT_WWW 'subject:"Potwierdzenie"'             # transakcyjny
python3 $P http://127.0.0.1:PORT_WWW 'subject:"Newsletter"' --marketing    # + List-Unsubscribe
python3 $P http://127.0.0.1:PORT_WWW --bez-linkow                          # najnowsza, bez sprawdzania linków
```
BŁĘDY (kod wyjścia 1): brak `Date`/`Message-ID` w surowej wiadomości, brak `text/plain`, zgodność
HTML < 90 %, rozmiar > 102 kB, niedziałające linki, newsletter bez `List-Unsubscribe`. Uwagi: brak
nazwy w `From`, brak `lang`, obrazy bez `alt`, zgodność 90–95 %, brak One-Click. Wynik próby: dobra
wiadomość — 0 błędów, 1 uwaga (92,3 %); słaba — 4 błędy, 3 uwagi.

### Przepis A — test e-maili aplikacji klienta
1. Mailpit (sekcja 2), aplikacja z `SMTP_HOST=127.0.0.1`, `SMTP_PORT=PORT_SMTP`.
2. Wywołaj scenariusze (rejestracja, reset hasła, zamówienie) — po jednym na raz.
3. Po każdym: `sprawdz_mail.py` z zapytaniem po temacie; asercje treści (numer zamówienia, kwota,
   link resetu z tokenem) z `/api/v1/message/ID`.
4. Polskie znaki: temat i treść w API bez `Ã`/`Å` — zakodowanie nagłówków (`=?utf-8?…`) robi
   biblioteka; ręcznie sklejane nagłówki psują je.
5. Raport: tabela scenariusz → wynik skryptu → zrzut panelu Mailpit.

Wysyłka z Pythona (poprawnie: `EmailMessage`, tekst + HTML, nagłówki):
```python
import smtplib
from email.message import EmailMessage
from email.utils import make_msgid, formatdate
m = EmailMessage()
m['From'] = 'Sklep Danaco <sklep@example.com>'; m['To'] = 'jan@example.com'
m['Subject'] = 'Potwierdzenie zamówienia nr 1024'
m['Date'] = formatdate(localtime=True); m['Message-ID'] = make_msgid(domain='example.com')
m.set_content('Dziękujemy za zamówienie nr 1024.\nSuma: 499,99 zł')
m.add_alternative('<!doctype html><html lang="pl">…</html>', subtype='html')
with smtplib.SMTP('127.0.0.1', PORT_SMTP) as s:
    s.send_message(m)
```

## 4. himalaya — konfiguracja sprawdzona

```toml
[accounts.test]
default = true
email = "agent@example.com"
display-name = "Agent Danaco"

[accounts.test.maildir]
root = "/ścieżka/md"                 # nie root-dir; nie backend.type = "maildir" (cicho ignorowane)

[accounts.test.smtp]
server = "smtp://127.0.0.1:PORT_SMTP" # adres jako URL; dla TLS: smtps://host:465
sasl.login = { username = "agent", password.cmd = "cat /ścieżka/smtphaslo" }   # albo sasl.plain
```
Sprawdzone 02.10.2026: `server = "smtp://…"` → `Message successfully sent` (sam `"host:port"` bez
schematu — błąd); z `sasl.login` i `sasl.plain` wysyłka do Mailpita wymagającego hasła
(`--smtp-auth-file`) przeszła (2/2 wiadomości). Forma `sasl = { type = "login", … }` → błąd
parsowania TOML. Hasło przez `password.cmd` (plik 0600), nie `password.raw` w konfiguracji.
Wcześniejsza wersja skilla uznała konfigurację SMTP za nierozwiązaną — to już nieaktualne.

Polecenia:
```bash
printf 'From: Agent Danaco <agent@example.com>\r\nTo: jan@example.com\r\nSubject: Test\r\n\r\nTreść\r\n' \
  | himalaya --config h.toml message send
himalaya --config h.toml envelope list -m INBOX                 # tabela
himalaya --config h.toml --json envelope list -m INBOX          # {"envelopes":[{"id":"1.eml",…}]}
himalaya --config h.toml message read -m INBOX 1.eml            # id z listy (dla Maildir: nazwa pliku)
```
`--json` jest flagą globalną (przed poleceniem; `--output json` nie istnieje). Skrzynkę podajesz
`-m` (bez niej: „Mailbox is required”). Struktura Maildir: `ROOT/INBOX/{cur,new,tmp}`.

## 5. Kalendarz w Pythonie (offline)

```python
from icalendar import Calendar, Event
from datetime import datetime
from zoneinfo import ZoneInfo
import recurring_ical_events
cal = Calendar(); cal.add('prodid', '-//Danaco//PL'); cal.add('version', '2.0')
ev = Event(); ev.add('uid', 'spotkanie-1@danaco'); ev.add('summary', 'Spotkanie z klientem')
ev.add('dtstart', datetime(2026, 10, 5, 10, tzinfo=ZoneInfo('Europe/Warsaw')))
ev.add('dtend', datetime(2026, 10, 5, 11, tzinfo=ZoneInfo('Europe/Warsaw')))
ev.add('dtstamp', datetime.now(ZoneInfo('UTC'))); ev.add('rrule', {'freq': 'weekly', 'count': 4})
cal.add_component(ev); cal.add_missing_timezones()
for z in recurring_ical_events.of(cal).between((2026, 10, 1), (2026, 11, 1)):
    print(z["DTSTART"].dt)          # sprawdzone: 05–19.10 10:00+02:00, 26.10 10:00+01:00 (po zmianie czasu)
```
(uruchamiaj `python-komunikacja`). Strefa przez `ZoneInfo` + `add_missing_timezones()` — bez
strefy zdarzenie jest „pływające”, z UTC przesunie się o godzinę po zmianie czasu (wyjaśnienie i
pomiar: skill `kalendarz-i-kontakty-caldav`, sekcja 2). Zaproszenie mailem: plik `.ics` z
`METHOD:REQUEST` jako załącznik `text/calendar` — testuj w Mailpicie jak każdy e-mail.

IMAP (`imapclient`) i CalDAV (`caldav`) wymagają serwera: CalDAV sprawdzisz lokalnie na `radicale`;
dla IMAP na tym serwerze nie ma instancji testowej — kod przygotuj, uruchom u klienta.

## 6. Licencje

Mailpit, himalaya — MIT; IMAPClient — BSD; caldav — GPL-3.0; icalendar — BSD-2-Clause;
recurring-ical-events — LGPL-3.0.
