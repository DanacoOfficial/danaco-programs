---
skill: ghost
danaco-id: danaco-id-1081
program: ghost
plik: references/configuration.md
temat: "Konfiguracja instancji Ghost: adresy, porty, https za proxy, poczta, logi i polecenie ghost config"
---

# Konfiguracja instancji

## Kiedy czytać ten plik

Przy ustawianiu adresu publicznego, portu, poczty i logów instancji oraz gdy strona działa pod złym adresem albo przekierowuje w pętli.

## Plik konfiguracji

Instancja założona przez `ghost install local` ma `config.development.json` w katalogu głównym; instancja produkcyjna `config.production.json`. Zmieniaj go poleceniem w katalogu instancji: `ghost config get klucz`, `ghost config set klucz wartość` (albo skrót `ghost config klucz wartość`); ręczna edycja pliku działa, ale CLI sprawdza spójność przy `restart`. Po zmianie zrestartuj: `ghost restart` (w trybie lokalnym `ghost stop` i `ghost start`).

| Klucz | Znaczenie | Wartość po `install local` |
|---|---|---|
| `url` | adres publiczny serwisu (linki, `canonical`, RSS, mapa strony, e-maile) | `http://localhost:2368`, niezależnie od `--port` |
| `server.port` | port nasłuchu | wartość z `--port` |
| `server.host` | adres nasłuchu | `127.0.0.1` |
| `database.client` | `sqlite3` lokalnie, `mysql` produkcyjnie | `sqlite3` |
| `database.connection.filename` | plik bazy SQLite | `content/data/ghost-local.db` |
| `mail.transport` | `Direct`, `SMTP`, `Sendmail` | `Direct` |
| `logging.transports` | `file`, `stdout` | oba |
| `paths.contentPath` | katalog z motywami, obrazami i bazą | `content/` instancji |

## Adres publiczny i https

- `ghost config url https://blog.klient.pl` zmienia adres wszędzie, gdzie Ghost buduje linki; zmierzone: `canonical` i mapa strony przeszły na nowy adres od razu po restarcie.
- Gdy `url` zaczyna się od `https://`, Ghost odpowiada na zwykłe żądania `http` przekierowaniem 301 na `https` (zmierzone: `http://127.0.0.1:PORT/` dało 301 na `https://127.0.0.1:PORT/`). Serwer pośredniczący (Caddy, nginx) terminuje TLS i przekazuje nagłówek `X-Forwarded-Proto: https`; z nim Ghost odpowiada 200.
- Bezpośrednie sprawdzenie portu lokalnego przy adresie https: `curl -H 'X-Forwarded-Proto: https' http://127.0.0.1:PORT/`.
- Panel redakcji pod osobną domeną: `ghost config admin.url`.
- Port instancji nigdy nie jest wystawiony do internetu bezpośrednio; nasłuch zostaje na `127.0.0.1`, a Caddy z `reverse_proxy 127.0.0.1:PORT` kończy TLS.

## Poczta

Domyślny transport `Direct` nie nadaje się do dostarczania wiadomości do skrzynek odbiorców. Poczta transakcyjna Ghost (zaproszenia redaktorów, logowanie członków linkiem, resetowanie hasła) idzie przez sekcję `mail`:

```bash
ghost config set mail.transport SMTP
ghost config set mail.options.host smtp.dostawca.pl
ghost config set mail.options.port 587
ghost config set mail.options.auth.user adres@domena.pl
ghost config set mail.options.auth.pass "$HASLO_SMTP"
ghost config set mail.from "Pracownia Lipowa <redakcja@domena.pl>"
```

Hasło bierz ze zmiennej lub z pliku 600 klienta, nie z historii polecenia. Plik konfiguracji zawiera je potem jawnie, więc nadaj mu prawa 600 i nie dodawaj do repozytorium. Newsletter masowy wysyła wskazana w panelu usługa dostawcza (ustawienia „Newsletters”), nie transport `mail`.

## Logi

`ghost log` pokazuje 20 ostatnich wierszy dziennika instancji (start, harmonogram zadań, błędy); `-n` zmienia liczbę wierszy, `-f` śledzi dziennik na żywo, `-e` pokazuje tylko błędy. Dzienniki leżą w `content/logs/`. Przy podejrzeniu błędu konfiguracji czytaj dziennik przed zgadywaniem.

## Rejestr instancji CLI

`ghost ls` czyta rejestr z pamięci konta (nie z bieżącego katalogu) i pokazuje wszystkie instancje konta ze stanem i portem; kolumna `URL` to wartość `url`, nie port nasłuchu. Polecenia cyklu życia (`start`, `stop`, `restart`, `backup`, `update`) działają w katalogu bieżącym; podaj `--dir KATALOG`, gdy jest ich kilka. Usunięcie katalogu bez `ghost uninstall` zostawia wpis w rejestrze.

## Diagnostyka

| Objaw | Co sprawdzić |
|---|---|
| pętla przekierowań | `url` https bez nagłówka `X-Forwarded-Proto` w proxy |
| linki do `localhost:2368` | `ghost config get url` |
| port zajęty | `ghost config get server.port`, inny proces na porcie |
| `ghost start` bez odpowiedzi | `ghost log`, `content/logs`, wolne miejsce na dysku |
| niezgodna wersja Node | wywołanie spoza nakładki `ghost`; Ghost 6 wymaga Node 24 |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ghost` · danaco-id-1081 · plik `references/configuration.md`
