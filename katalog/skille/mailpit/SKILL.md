---
name: mailpit
description: "Przechwytuje pocztę wysyłaną przez aplikację na testowym serwerze SMTP (Mailpit 1.31.3): nic nie wychodzi na prawdziwe adresy, a wiadomości są w panelu WWW i REST API — wyszukiwanie, surowe źródło, ocena zgodności HTML z klientami poczty, kontrola linków, nagłówki List-Unsubscribe, zastępczy sendmail. Używaj zawsze, gdy trzeba przetestować e-maile rejestracji, resetu hasła, zamówień albo newslettera aplikacji klienta, sprawdzić polskie znaki, treść i nagłówki wiadomości w teście automatycznym albo ocenić, czy e-mail nie trafi do spamu, zanim aplikacja pójdzie na produkcję."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0301
  program: mailpit
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "1.31.3"
---

# mailpit

Serwer SMTP „pułapka”: przyjmuje każdą wiadomość, zapisuje w bazie SQLite i nigdzie jej nie
wysyła. Panel WWW i REST API pokazują treść, źródło, załączniki oraz oceny jakości.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `mailpit` → `/danaco-nexus/danaco-programs/bin/mailpit` |
| wersja | v1.31.3 (`mailpit version --no-release-check`; `--version` nie istnieje) |
| domyślne porty | SMTP `[::]:1025`, WWW `[::]:8025` — **wszystkie interfejsy**; zawsze `127.0.0.1:PORT` |
| baza | `--database plik.db` (bez niej plik tymczasowy znikający po zatrzymaniu) |
| stała usługa | brak — uruchamiany na czas testów |

Kiedy co innego: prawdziwa wysyłka — `msmtp` albo serwer SMTP klienta; odczyt prawdziwej skrzynki
— `himalaya`; masowa wysyłka newslettera — `listmonk` (z Mailpitem jako SMTP w testach);
kontrola SPF, DKIM i DMARC domeny — `checkdmarc`.

## Uruchomienie

```bash
mailpit --listen 127.0.0.1:PORT_WWW --smtp 127.0.0.1:PORT_SMTP --database "$PWD/mailpit.db" \
  --disable-version-check > mailpit.log 2>&1 &
echo $! > mailpit.pid
```

Aplikację kieruj na `127.0.0.1:PORT_SMTP` bez TLS. `--smtp-auth-accept-any
--smtp-auth-allow-insecure` przyjmuje dowolne logowanie; `--smtp-auth-file plik` (`login:hasło`,
plik 0600) sprawdza prawdziwe. `--max 500` (domyślnie) usuwa starsze wiadomości. Gotowość:
`GET /readyz`. Zatrzymanie: `kill $(cat mailpit.pid)`.

## API

| Endpoint | Do czego |
|---|---|
| `GET /api/v1/messages?limit=N` | lista (`ID`, `Subject`, `From`, `To`), pole `total` |
| `GET /api/v1/search?query=…` | `subject:"zamówienia"`, `to:jan@example.com`, `from:`, słowa z treści |
| `GET /api/v1/message/ID` | `Text`, `HTML`, `Size`, załączniki, `ListUnsubscribe` |
| `GET /api/v1/message/ID/raw` | źródło dokładnie jak wysłane |
| `GET /api/v1/message/ID/html-check` | zgodność HTML i CSS z klientami poczty (`Total.Supported` %) |
| `GET /api/v1/message/ID/link-check` | status każdego linku i obrazu |
| `DELETE /api/v1/messages` | czyszczenie między scenariuszami |

Pole `Text` jest generowane z HTML, gdy wiadomość nie ma części `text/plain` — obecność części
tekstowej i nagłówków sprawdzaj w `/raw`. Klient HTTP musi omijać pośrednika (`curl --noproxy '*'`).

## Przepisy

### Przechwycenie i odczyt przez API

```bash przepis
mailpit --listen 127.0.0.1:38911 --smtp 127.0.0.1:38912 --database "$PWD/mp.db" --disable-version-check > mp.log 2>&1 & m=$!
trap 'kill $m 2>/dev/null; wait $m 2>/dev/null || true' EXIT
for _ in $(seq 50); do curl -s --noproxy '*' -o /dev/null http://127.0.0.1:38911/readyz && break; sleep 0.1; done
python3 "$SKILL_DIR/scripts/wyslij_probne.py" 38912 dobra
curl -s --noproxy '*' 'http://127.0.0.1:38911/api/v1/search?query=subject:"zamówienia"' | python3 -c 'import json, sys; d = json.load(sys.stdin); print(d["messages_count"], d["messages"][0]["Subject"])'
# oczekiwane: wyslano: 1
# oczekiwane: 1 Potwierdzenie zamówienia nr 1024
```

### Ocena jakości: wiadomość dobra i słaba

```bash przepis
mailpit --listen 127.0.0.1:38921 --smtp 127.0.0.1:38922 --database "$PWD/mp.db" --disable-version-check > mp.log 2>&1 & m=$!
trap 'kill $m 2>/dev/null; wait $m 2>/dev/null || true' EXIT
for _ in $(seq 50); do curl -s --noproxy '*' -o /dev/null http://127.0.0.1:38921/readyz && break; sleep 0.1; done
python3 "$SKILL_DIR/scripts/wyslij_probne.py" 38922 obie > /dev/null
python3 "$SKILL_DIR/scripts/sprawdz_mail.py" http://127.0.0.1:38921 'subject:"Potwierdzenie"' --marketing --bez-linkow | tail -1
python3 "$SKILL_DIR/scripts/sprawdz_mail.py" http://127.0.0.1:38921 'subject:"Newsletter"' --marketing --bez-linkow > slaba.txt || echo "kod=$?"
grep -c 'BŁĄD' slaba.txt
# oczekiwane: błędów: 0, uwag: 1
# oczekiwane: kod=1
# oczekiwane: 4
```

Dobra wiadomość (tekst i HTML, `Date`, `Message-ID`, `lang`, `alt`, `List-Unsubscribe` z One-Click)
ma zgodność HTML 92,3 % i jedną uwagę. Słaba (tylko HTML z `display:flex`, `position`, `<video>`,
bez `Date`) ma 82,1 % i cztery błędy. Bez `--bez-linkow` skrypt sprawdza też każdy link.

### Zastępczy sendmail dla skryptów i crona

```bash przepis
mailpit --listen 127.0.0.1:38931 --smtp 127.0.0.1:38932 --database "$PWD/mp.db" --disable-version-check > mp.log 2>&1 & m=$!
trap 'kill $m 2>/dev/null; wait $m 2>/dev/null || true' EXIT
for _ in $(seq 50); do curl -s --noproxy '*' -o /dev/null http://127.0.0.1:38931/readyz && break; sleep 0.1; done
printf 'From: Cron <cron@example.com>\nSubject: Raport nocny\n\nKopia zakonczona\n' | mailpit sendmail -S 127.0.0.1:38932 -f cron@example.com admin@example.com
curl -s --noproxy '*' 'http://127.0.0.1:38931/api/v1/search?query=subject:Raport' | python3 -c 'import json, sys; print(json.load(sys.stdin)["messages"][0]["From"]["Name"])'
# oczekiwane: Cron
```

`mailpit sendmail` przyjmuje składnię `sendmail` (`-f`, adresaci jako argumenty) — wystarczy
ustawić go jako `sendmail_path` w PHP albo program poczty w aplikacji.

## Kryteria dobrej wiadomości transakcyjnej

- `From` z nazwą i domeną z SPF, DKIM, DMARC; nagłówki `Date` i `Message-ID` z własną domeną.
- `multipart/alternative`: część tekstowa i HTML.
- HTML: `lang="pl"`, układ tabelami, bez `display:flex`, `position`, `<video>`; obrazy z `alt`
  i szerokością; rozmiar poniżej 102 kB (Gmail obcina dłuższe).
- Linki bezwzględne `https://`, działające.
- Marketing: `List-Unsubscribe` (mailto i https) oraz `List-Unsubscribe-Post:
  List-Unsubscribe=One-Click` — wymagane przez Gmail i Yahoo dla nadawców masowych.
- Polskie znaki w temacie i treści poprawne w API (bez `Ã`, `Å`) — nagłówki koduje biblioteka.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Mailpit słucha na wszystkich interfejsach | domyślne porty | `--listen` i `--smtp` z 127.0.0.1 |
| wiadomości znikają po restarcie | brak `--database` | plik bazy w katalogu projektu |
| najstarsze wiadomości zniknęły | `--max 500` | zwiększ przy testach masowych |
| `Text` w API mimo braku części tekstowej | generowany z HTML | sprawdzaj `/raw` |
| `curl` do API zwraca błąd pośrednika | zmienne proxy | `--noproxy '*'` |
| `mailpit --version` błąd | wersja to podpolecenie | `mailpit version --no-release-check` |

## Pliki paczki

- `scripts/wyslij_probne.py` — sięgaj po niego, gdy potrzebne są wiadomości wzorcowe (dobra
  i słaba) do sprawdzenia instancji albo skryptu oceny.
- `scripts/sprawdz_mail.py` — ocena wiadomości przechwyconej przez Mailpit: nagłówki, część
  tekstowa, zgodność HTML, rozmiar, linki, `List-Unsubscribe`; kod 1 przy błędach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mailpit` · danaco-id-0301 · plik `SKILL.md`
