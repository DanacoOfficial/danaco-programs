---
skill: goaccess
danaco-id: danaco-id-1218
program: goaccess
plik: references/caddy-logs.md
temat: "Dzienniki dostępu Caddy na danaco-nexus i danaco-kvm-gra2: położenie, prawa, rotacja, struktura JSON, łączenie plików i odczyt przez SSH"
---

# Dzienniki dostępu Caddy na serwerach Danaco

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy szukasz dziennika konkretnej witryny, gdy raport ma objąć okres sprzed rotacji
(pliki `*-przed-*.log`, `*.log.gz`), gdy dziennik leży na danaco-kvm-gra2, albo gdy trzeba zrozumieć pola
rekordu JSON Caddy, z których `goaccess` buduje raport.

## 1. Skąd wiadomo, gdzie jest dziennik

Położenie wyznacza dyrektywa `log` w bloku witryny konfiguracji Caddy:

```caddyfile
log {
	output file /danaco-nexus/danaco-services/logs/danaco-nexus-1.0/nexus/produkcja/caddy/danaco-nexus-app.access.log {
		roll_size 50MiB
		roll_keep 60
		roll_keep_for 720h
	}
}
```

Wyszukanie wszystkich plików: `grep -h "output file" /etc/caddy/witryny/*.caddy` (na danaco-kvm-gra2 tak
samo, przez `ssh`). Blok `log` w opcjach globalnych `Caddyfile` (`/…/logs/caddy/caddy.log`) to dziennik
pracy Caddy — start, certyfikaty, błędy proxy — a nie dziennik dostępu; `goaccess` go nie odczyta.

## 2. danaco-nexus

| Rzecz | Wartość (09.10.2026) |
|---|---|
| Usługa | `danaco-caddy` (konto `caddy`), `/danaco-nexus/danaco-services/caddy/caddy run --environ --config /etc/caddy/Caddyfile` |
| Konfiguracja | `/etc/caddy/Caddyfile`, witryny w `/etc/caddy/witryny/*.caddy` (6 plików z dyrektywą `output file`) |
| Wzór ścieżki | `/danaco-nexus/danaco-services/logs/danaco-nexus-1.0/<produkt>/<środowisko>/caddy/<witryna>.access.log` |
| Produkty | `nexus`, `nexus-home`, `nexus-mail`; środowiska `produkcja` i `przedsionek` |
| Liczba plików dostępu | 31 (bieżące, po rotacji, archiwa `.gz`) |
| Prawa | `caddy:caddy` 0600; ACL katalogu przewiduje `danaco-official`, ale maska `---` go wyłącza |
| Odczyt | `sudo cat PLIK \| goaccess - …` |
| Rotacja | przez Caddy: `roll_size` 20 lub 50 MiB, `roll_keep` 5–60, `roll_keep_for 720h` (30 dni) |
| `/etc/danaco/caddy` | sekrety serwera Caddy (`root:caddy` 0750), nie dzienniki |

Przykładowe pliki bieżące: `nexus/produkcja/caddy/danaco-nexus-app.access.log`,
`nexus/produkcja/caddy/danaco-nexus-api.access.log`, `nexus-home/produkcja/caddy/danaco-nexus.access.log`,
`nexus-mail/produkcja/caddy/nexus-mail-pl.access.log`.

## 3. danaco-kvm-gra2

| Rzecz | Wartość (09.10.2026) |
|---|---|
| Usługa | `danaco-caddy` (konto `caddy`), program w `/danaco-kvm-gra2/danaco-services/caddy/app/caddy`; polecenia `caddy` w PATH brak |
| Konfiguracja | `/etc/caddy/Caddyfile`, witryny `/etc/caddy/witryny/*.caddy` |
| Wzór ścieżki | `/danaco-kvm-gra2/danaco-services/logs/<projekt>/<środowisko>/caddy/<witryna>.access.log` |
| Projekty | m.in. `danaco-group`, `danaco-aio`, `danaco-console`, `danaco-core`, `danaco-lex`, `danaco-mail`, `danaco-pilot`, `e-kancelaria-app`; środowiska `production`, `staging`, `test` |
| Prawa | `caddy:caddy` 0640 (większość) albo 0600 (poczta, logowanie) |
| Odczyt | konto `danaco-official` jest w grupie `caddy`: pliki 0640 bez sudo, 0600 przez `sudo -n cat` |
| Program `goaccess` | brak — analiza na danaco-nexus z potoku SSH |
| Proxy | ruch przechodzi przez Cloudflare; `client_ip` to adres z `Cf-Connecting-Ip`, `remote_ip` to adres Cloudflare |

Odczyt przez SSH (tylko odczyt, bez kopiowania pliku na dysk):

```bash
ssh -o BatchMode=yes danaco-kvm-gra2 cat /danaco-kvm-gra2/danaco-services/logs/danaco-group/production/caddy/danaco-group.access.log \
  | goaccess - --log-format=CADDY --no-progress -o json
ssh -o BatchMode=yes danaco-kvm-gra2 sudo -n cat /danaco-kvm-gra2/danaco-services/logs/danaco-mail/production/caddy/mail-danaco-group.access.log \
  | bash $SKILL_DIR/scripts/raport-caddy.sh - raport.json --od 2026-10-08
```

## 4. Rekord JSON Caddy

```json
{"level":"info","ts":1790841900.0,"logger":"http.log.access.log0","msg":"handled request",
 "request":{"remote_ip":"192.0.2.10","remote_port":"50000","client_ip":"192.0.2.10","proto":"HTTP/2.0",
 "method":"GET","host":"www.example.com","uri":"/","headers":{"User-Agent":["…"]},"tls":{…}},
 "bytes_read":0,"user_id":"","duration":0.012,"size":5120,"status":200,"resp_headers":{…}}
```

| Pole | Specyfikator `goaccess` | Uwagi |
|---|---|---|
| `ts` | `%x` z `--date-format=%s` | czas uniksowy z ułamkiem |
| `request.client_ip` | `%h` | po zaufanych proxy (Cloudflare) adres klienta |
| `request.host` | `%v` | host wirtualny; panel `vhosts` |
| `request.method`, `request.uri`, `request.proto` | `%m`, `%U`, `%H` | |
| `request.headers.User-Agent[0]` | `%u` | podstawa rozpoznania robotów |
| `request.headers.Referer[0]` | `%R` | często brak (polityka `no-referrer`) |
| `status`, `size` | `%s`, `%b` | |
| `duration` | `%T` w formacie wbudowanym | sekundy z ułamkiem; 1.12 obcina ułamek — skrypt paczki przelicza na `%D` |
| `tls.cipher_suite`, `tls.version` | `%k`, `%K` | panel `tls_type` |

Dziennik Caddy zawiera też nagłówki żądania (np. `Cookie`, `Authorization` są przez Caddy maskowane,
ale inne nagłówki nie). Do raportów przenoś wyłącznie wyniki `goaccess`, nie surowe wiersze.

## 5. Łączenie plików po rotacji

Caddy po przekroczeniu `roll_size` przenosi plik pod nazwę z czasem rotacji i domyślnie go kompresuje,
np. `danaco-nexus.access-2026-10-01T04-23-49.810-size.log.gz`. Pliki `*-przed-<data>.log` i `*-z-serwera-przed-<data>.log.gz` powstały przy ręcznych
porządkach i migracji. Pełny okres:

```bash
{ sudo gzip -dc KATALOG/*-z-serwera-przed-*.log.gz; sudo cat KATALOG/*-przed-*.log KATALOG/witryna.access.log; } \
  | bash $SKILL_DIR/scripts/raport-caddy.sh - raport.html
```

Kolejność plików nie ma znaczenia dla liczb; `goaccess` sortuje panele sam. Dla okna dat dodaj `--od` i
`--do` — skrypt odrzuci wiersze spoza okna niezależnie od pliku źródłowego.

## 6. Rozmiary i czas

Bieżące pliki mają od kilku do kilkudziesięciu MB (największy na danaco-kvm-gra2 ok. 52 MB). Dziennik
5138 wierszy z danaco-nexus `goaccess` przetworzył w 0,11 s. Dla plików powyżej kilkuset MB dodaj
`-j 4` i `-q` (bez parametrów zapytania), co zmniejsza zużycie pamięci.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `goaccess` · danaco-id-1218 · plik `references/caddy-logs.md`
