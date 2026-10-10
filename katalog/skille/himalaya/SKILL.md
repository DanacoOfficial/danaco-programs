---
name: himalaya
description: "Czyta, wyszukuje, wysyła i porządkuje pocztę z wiersza poleceń (Himalaya 2.1.0): konta IMAP, SMTP, JMAP, Gmail API, Microsoft Graph i Maildir w pliku TOML, lista kopert i wyszukiwanie z wynikiem JSON, odczyt wiadomości, pobieranie załączników, wysyłka gotowej wiadomości, kopiowanie i przenoszenie między folderami. Używaj zawsze, gdy skrypt albo agent ma odczytać skrzynkę klienta, znaleźć wiadomość po temacie, nadawcy lub dacie, pobrać fakturę z załącznika, wysłać wiadomość przez SMTP albo przejrzeć lokalną kopię poczty w Maildir."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0279
  program: himalaya
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "2.1.0"
---

# himalaya

Klient poczty bez interfejsu graficznego: polecenia `envelope` (koperty: lista, wyszukiwanie),
`message` (odczyt, wysyłka, kopiowanie, przenoszenie, usuwanie), `attachment` (lista, pobranie),
`flag`, `mailbox`. Flaga globalna `--json` daje wynik do skryptów.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `himalaya` → `/danaco-nexus/danaco-programs/bin/himalaya` |
| wersja | v2.1.0 (+imap +smtp +maildir +jmap +gmail +msgraph +m2dir) |
| konfiguracja | zawsze `-c konto.toml` z katalogu projektu (domyślna `~/.config/himalaya/config.toml` jest poza miejscem pracy) |
| konto do prób | `scripts/konto-proba.sh` — Maildir z dwiema wiadomościami i `konto.toml` |

Kiedy co innego: synchronizacja całej skrzynki do Maildir — `mbsync`; wyszukiwanie pełnotekstowe
w dużym archiwum — `notmuch`; sama wysyłka z crona — `msmtp`; migracja między serwerami —
`imapsync`; poczta testowa aplikacji — `mailpit`; archiwum Outlooka — `readpst`; logika IMAP
w Pythonie — `python-komunikacja` (IMAPClient).

## Konfiguracja konta

```toml
[accounts.biuro]
default = true
email = "biuro@klient.pl"
display-name = "Biuro"

[accounts.biuro.imap]
server = "imaps://imap.klient.pl:993"
sasl.login = { username = "biuro@klient.pl", password.cmd = "cat /danaco-nexus/danaco-projects/klient/sekrety/imap-haslo" }

[accounts.biuro.smtp]
server = "smtps://smtp.klient.pl:465"
sasl.login = { username = "biuro@klient.pl", password.cmd = "cat /danaco-nexus/danaco-projects/klient/sekrety/smtp-haslo" }
```

- Backend to podtabela `[accounts.NAZWA.maildir]` z polem `root` (albo `.imap`, `.jmap`). Zapis
  `backend.type = "maildir"` daje błąd parsowania TOML.
- SMTP: adres jako URL (`smtp://host:port`, `smtps://host:465`); sam `host:port` to błąd.
  Uwierzytelnianie `sasl.login` albo `sasl.plain`; forma `sasl = { type = "login", … }` się nie parsuje.
- IMAP ma te same pola co SMTP: `server = "imaps://host:993"` i `sasl.login`/`sasl.plain`; pola
  `host`, `port`, `login`, `auth.cmd` ze starszych wersji kończą się `unknown field`.
- Hasła tylko przez `password.cmd` czytające plik 0600, nigdy jawnie w TOML.
- `himalaya -c konto.toml account check` sprawdza konfigurację i połączenie z każdym backendem
  (np. `imap: FAIL (connect …: Connection refused)`).

## Przepisy

### Lista kopert, wyszukiwanie i odczyt

```bash przepis
"$SKILL_DIR/scripts/konto-proba.sh" > /dev/null
himalaya -c konto.toml --json envelope list -m INBOX | python3 -c 'import json, sys; print(sorted(e["subject"] for e in json.load(sys.stdin)["envelopes"]))'
himalaya -c konto.toml --json envelope search -m INBOX subject faktura | python3 -c 'import json, sys; e = json.load(sys.stdin)["envelopes"]; print(len(e), e[0]["id"], e[0]["from"][0]["name"])'
himalaya -c konto.toml message read -m INBOX 1.eml | tail -1
# oczekiwane: ['Faktura FV/1/2026', 'Zamówienie 1024']
# oczekiwane: 1 2.eml Księgowość
# oczekiwane: Proszę o fakturę za zamówienie 1024.
```

Składnia wyszukiwania (`envelope search`): `subject`, `from`, `to`, `body`, `date`, `after`,
`flag seen|answered|flagged|draft`, łączone `and`, `or`, `not`, nawiasy, `order by date desc`.
`envelope list` nie przyjmuje zapytania (`unexpected argument`). Identyfikator wiadomości dla
Maildir to nazwa pliku, dla IMAP numer UID.

### Załącznik z wiadomości

```bash przepis
"$SKILL_DIR/scripts/konto-proba.sh" > /dev/null
mkdir -p zalaczniki
himalaya -c konto.toml attachment download -m INBOX 2.eml --dir zalaczniki > /dev/null
ls zalaczniki
head -c 8 zalaczniki/faktura.pdf; echo
# oczekiwane: faktura.pdf
# oczekiwane: %PDF-1.4
```

### Wysyłka przez SMTP

```bash przepis
mailpit --listen 127.0.0.1:38951 --smtp 127.0.0.1:38952 --database "$PWD/mp.db" --disable-version-check > mp.log 2>&1 & m=$!
trap 'kill $m 2>/dev/null; wait $m 2>/dev/null || true' EXIT
for _ in $(seq 50); do curl -s --noproxy '*' -o /dev/null http://127.0.0.1:38951/readyz && break; sleep 0.1; done
"$SKILL_DIR/scripts/konto-proba.sh" 38952 > /dev/null
printf 'From: Biuro Danaco <biuro@example.com>\r\nTo: jan@example.com\r\nSubject: Faktura FV/2/2026\r\n\r\nW załączeniu faktura.\r\n' | himalaya -c konto.toml message send
curl -s --noproxy '*' http://127.0.0.1:38951/api/v1/messages | python3 -c 'import json, sys; print(json.load(sys.stdin)["messages"][0]["Subject"])'
# oczekiwane: Message successfully sent
# oczekiwane: Faktura FV/2/2026
```

`message send` wysyła gotową wiadomość RFC 5322 ze standardowego wejścia; do budowy z treścią
i załącznikami wygodniej użyć `email.message.EmailMessage` w Pythonie i przekazać wynik.
Wysyłka do prawdziwych adresów tylko na polecenie — próby kieruj na `mailpit`.

### Brak skrzynki i błędny zapis backendu

```bash przepis
"$SKILL_DIR/scripts/konto-proba.sh" > /dev/null
himalaya -c konto.toml envelope list > blad1.txt 2>&1 || grep -o 'Mailbox is required' blad1.txt
sed 's/^\[accounts.biuro.maildir\]$/[accounts.biuro]\nbackend.type = "maildir"/' konto.toml > zle.toml
himalaya -c zle.toml envelope list -m INBOX > blad2.txt 2>&1 || grep -o 'Parse TOML config error' blad2.txt
# oczekiwane: Mailbox is required
# oczekiwane: Parse TOML config error
```

Skrzynkę podaje `-m INBOX` (opcja, nie argument) albo `mailbox.alias.inbox` w konfiguracji.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Mailbox is required` | brak `-m` | `-m INBOX` albo alias w konfiguracji |
| `unexpected argument 'subject'` | zapytanie w `envelope list` | `envelope search` |
| `Parse TOML config error`, `unknown field` | `backend.type`, `auth.cmd`, `host`/`port` w IMAP | podtabela backendu, `server` i `sasl.login` |
| wysyłka odrzucona przy samym `host:port` | SMTP bez schematu | `smtp://` albo `smtps://` |
| `--output json` nie istnieje | flaga globalna | `--json` przed poleceniem |
| hasło w repozytorium | `password.raw` w TOML | `password.cmd` z pliku 0600 |

## Pliki paczki

- `scripts/konto-proba.sh` — sięgaj po niego, gdy trzeba sprawdzić polecenie na lokalnym Maildir
  (dwie wiadomości, załącznik PDF) z wysyłką na podany port SMTP.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `himalaya` · danaco-id-0279 · plik `SKILL.md`
