---
skill: caddy
danaco-id: danaco-id-0254
program: caddy
plik: references/instancje-proby-i-api.md
temat: "Dwie instancje Caddy na serwerze, uruchamianie prób, sprawdzanie konfiguracji przed wdrożeniem, API administracyjne, reload, porty i pułapka portu 80"
---

# Instancje, próby i API administracyjne Caddy

**Kiedy czytać ten plik.** Sięgnij po niego, gdy uruchamiasz własną instancję Caddy do próby, sprawdzasz Caddyfile przed wdrożeniem, przeładowujesz konfigurację bez przerwy, napotykasz błąd `permission denied` na porcie 80 albo konflikt API na porcie 2019. Fakty z rejestru (Caddy 2.11.4, zweryfikowano 2026-10-01) i prób z 01.10.2026 (porty 16030–16033).

## Dwa różne Caddy na danaco-nexus

| | Produkcyjny serwer Caddy | Narzędzie do prób |
|---|---|---|
| program | `/danaco-nexus/danaco-services/caddy/caddy` (usługa `danaco-caddy`, użytkownik `caddy`) | `caddy` = `/danaco-nexus/danaco-programs/bin/caddy` → `/danaco-nexus/danaco-programs/servers/caddy/caddy` |
| wersja | 2.11.4 | 2.11.4 |
| konfiguracja | `/etc/caddy/Caddyfile` i `import /etc/caddy/witryny/*.caddy` | własny Caddyfile w katalogu próby |
| API administracyjne | gniazdo `unix//run/caddy/admin.sock` | własne gniazdo w katalogu próby |
| dziennik | `/var/log/caddy/caddy.log`, JSON, rotacja 50 MiB razy 10, 720 h | plik w katalogu próby |

Zasady:

- Produkcyjny serwer Caddy obsługuje witryny Nexusa (`danaco-nexus.pl`, `api.`, `cloud.`, `test.`, poczta); każda domena w osobnym pliku.
- Zmiany w `/etc/caddy` i przeładowanie produkcyjnego serwera Caddy to decyzja właściciela. Agent nie edytuje `/etc/caddy` i nie restartuje `danaco-caddy`.
- Nowa domena wymaga zgody Operatora.
- Agent przygotowuje treść pliku witryny i dowód, że działa (`fmt`, `validate`, `adapt`, próba na własnej instancji).

## Uruchamianie prób

```
caddy version
caddy file-server --root www --listen 127.0.0.1:16030
caddy run --config Caddyfile
caddy reload --config Caddyfile --address unix/$PWD/admin.sock
caddy stop --address unix/$PWD/admin.sock
```

- `file-server` podgląda katalog bez pliku konfiguracji; start trwa poniżej sekundy.
- `run` uruchamia pełną konfigurację na pierwszym planie; w skryptach uruchamiaj w tle i zatrzymuj po numerze procesu.
- W `run_program` serwer uruchamiaj w tle w tym samym skrypcie i zatrzymuj przed jego końcem.

### Blok globalny pliku próbnego

```
{
	admin unix/{$PWD}/admin.sock
	auto_https off
}
```

- `admin` na gnieździe w katalogu próby nie koliduje z innymi instancjami.
- `auto_https off` pozwala na próby po `http` na `127.0.0.1`.

### Porty i stan

- Nasłuchuj tylko na `127.0.0.1` (`bind 127.0.0.1`) i na portach z przydzielonego zakresu.
- Porty poniżej 1024 są niedostępne bez roota.
- Domyślne API `localhost:2019` dwóch prób naraz koliduje; ustaw `admin localhost:PORT`, `admin off` albo gniazdo.
- `caddy run` zapisuje `autosave.json` w `~/.config/caddy`, a certyfikaty w `~/.local/share/caddy`.
- Przy wielu projektach ustaw `XDG_DATA_HOME` (i `XDG_CONFIG_HOME`) na katalog projektu lub próby.
- W `run_program` stan trafia do katalogu zadania i znika razem z nim.

## Sprawdzenie przed wdrożeniem, bez uruchamiania

```
caddy fmt Caddyfile
caddy validate --config Caddyfile
caddy adapt --config Caddyfile --adapter caddyfile
```

| Polecenie | Efekt |
|---|---|
| `caddy fmt` | wypisuje wersję kanoniczną; `--overwrite` zapisuje, `--diff` pokazuje różnice |
| `caddy validate` | `Valid configuration`; ładuje moduły, nie otwiera portów |
| `caddy adapt` | zamienia Caddyfile na JSON; `jq '.apps.http.servers'` pokazuje, co Caddy naprawdę zrobi |

## Przeładowanie bez przerwy i API

```
curl -s --unix-socket admin.sock http://localhost/config/apps/http/servers | jq 'keys'
caddy reload --config Caddyfile --address unix/$PWD/admin.sock
caddy stop --address unix/$PWD/admin.sock
```

- Po `reload` nowa reguła działa od następnego żądania, a połączenia nie są zrywane (kod 0).
- Błędny plik przy `reload` jest odrzucany, a stara konfiguracja zostaje.
- Zawsze wykonaj `validate` przed `reload`.
- Zmiana JSON: `POST /load` z całą konfiguracją albo `PATCH /config/…` dla fragmentu.

## Odwrotne proxy i pułapka portu 80

```
caddy reverse-proxy --from 127.0.0.1:16033 --to 127.0.0.1:16031
caddy reverse-proxy --from http://127.0.0.1:16033 --to 127.0.0.1:16031
```

- Pierwsze polecenie kończy się błędem `listening on :80: listen tcp :80: bind: permission denied`.
- Adres bez schematu Caddy traktuje jako HTTPS i dokłada przekierowanie z portu 80; bez roota cały start pada.
- Drugie polecenie, ze schematem `http://`, działa.
- W Caddyfile ten sam efekt dają bloki z `tls` albo nazwą domeny.
- Rozwiązanie: schemat `http://`, adres `:PORT`, `auto_https off` albo `auto_https disable_redirects`.
- `tls internal` pozwala próbować HTTPS na wysokim porcie (`curl -k`); komunikat `failed to execute sudo` przy instalacji lokalnego CA jest nieszkodliwy.

## Szybki punkt kontrolny

```
caddy respond --listen 127.0.0.1:16032 "OK" --status 200
```

Status podaj tylko przez `--status`. Pozycyjne `"OK" 200` kończy się błędem `too many unflagged arguments`.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| start pada: `listening on :80 … permission denied` | automatyczne HTTPS i przekierowanie z :80 | `http://` w adresie, `auto_https off` lub `disable_redirects` |
| `admin endpoint … address already in use` | dwie instancje na `localhost:2019` | `admin unix/…/admin.sock` albo `admin off` |
| `too many unflagged arguments` | status podany pozycyjnie w `caddy respond` | `--status 200` |
| zmiana nie działa po edycji | brak `reload` albo błąd w pliku | `validate`, `reload`, dziennik |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `caddy` · danaco-id-0254 · plik `references/instancje-proby-i-api.md`
