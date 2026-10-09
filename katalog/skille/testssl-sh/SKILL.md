---
name: testssl-sh
description: "testssl.sh — audyt konfiguracji TLS/SSL dowolnego serwera HTTPS (i innych usług przez STARTTLS): protokoły, zestawy szyfrów, certyfikat, znane podatności (Heartbleed, POODLE, ROBOT i inne), nagłówki bezpieczeństwa. Sięgaj po ten skill przed uruchomieniem strony klienta na produkcji, przy audycie bezpieczeństwa infrastruktury, albo gdy trzeba sprawdzić, czy certyfikat/konfiguracja TLS serwera są poprawne i aktualne. Skanuj WYŁĄCZNIE cele, do których masz prawo/zgodę — serwer własny, klienta z jego wiedzą, albo lokalny cel testowy przygotowany samodzielnie."
license: GPLv2 — bez ograniczeń użycia komercyjnego (narzędzie wiersza poleceń, nie biblioteka wbudowywana w inny produkt).
---

# testssl.sh — audyt konfiguracji TLS/SSL

## 1. Do czego służy i kiedy sięgać

`testssl.sh` (skrypt bash, korzysta bezpośrednio z gniazd i z lokalnego OpenSSL) sprawdza, jak
serwer HTTPS (albo usługa z STARTTLS — SMTP, IMAP, FTP, PostgreSQL, MySQL i inne) neguje połączenie
TLS: które protokoły oferuje (i czy oferuje przestarzałe SSLv2/v3/TLS 1.0/1.1), które zestawy
szyfrów, jakość/ważność certyfikatu, oraz testuje znane, historyczne podatności protokołu
(Heartbleed, POODLE, ROBOT, CRIME, BREACH, renegocjacja i inne). To narzędzie REFERENCYJNE w branży
do tego zadania — dokładniejsze i bardziej wyczerpujące niż pojedyncze polecenie `openssl s_client`.

**Mocne strony:**
- Pojedynczy przebieg (`testssl.sh URI`) wykonuje kompletny zestaw testów naraz — protokoły, szyfry,
  certyfikat, podatności, nagłówki.
- Testy pojedyncze (`-p`, `-S`, `-E`, `-H` itd.) do szybkiego sprawdzenia JEDNEGO aspektu bez pełnego,
  wolniejszego przebiegu.
- Wiele formatów wyjścia jednocześnie (`--logfile`, `--jsonfile`, `--csvfile`, `--htmlfile`) — gotowe
  do raportu i do przetwarzania programowego równolegle.
- Nie wymaga żadnych uprawnień specjalnych ani instalacji po stronie serwera testowanego — czysto
  zewnętrzny, pasywny z punktu widzenia serwera test (poza próbami wykrywania podatności, które
  same w sobie są nieszkodliwymi sondami, nie exploitami).

**Kiedy NIE używać i czym zastąpić:**
- Skan CAŁEJ powierzchni bezpieczeństwa aplikacji webowej (nie tylko warstwy TLS) — `zap`/`semgrep`/
  `trivy`, `testssl.sh` sprawdza WYŁĄCZNIE warstwę transportową TLS, nie logikę aplikacji.
- Szybkie, jednorazowe sprawdzenie "czy certyfikat jeszcze ważny" bez pełnego audytu — `openssl
  s_client -connect host:443 -servername host </dev/null 2>/dev/null | openssl x509 -noout -dates`
  jest szybsze dla tego wąskiego pytania.
- Skanowanie celu BEZ zgody właściciela — nigdy nie używaj tego narzędzia (ani żadnego innego skanera
  bezpieczeństwa) przeciwko infrastrukturze, do której nie masz wyraźnego upoważnienia.

## 2. Uruchamianie na serwerze Nexusa i warunki pracy agenta

```
testssl.sh --version
# testssl version 3.2.2 from https://testssl.sh/
```

Polecenie `testssl.sh` jest w `PATH` przez `/danaco-nexus/danaco-programs/bin/testssl.sh`, korzysta z systemowego
`/usr/bin/openssl` (na tym serwerze: OpenSSL 3.5.5, ~96 dostępnych szyfrów). Agent Nexusa uruchamia
go przez `run_program` w piaskownicy zadania. **Sieć przez pośrednik `127.0.0.1:3128` na portach
80/443 — dla PRAWDZIWEGO zewnętrznego celu HTTPS to działa** (443 jest w dozwolonym zakresie), ALE
`testssl.sh` łączy się przez SUROWE gniazda TCP do negocjacji TLS, nie przez semantykę HTTP proxy —
zgodność z pośrednikiem HTTP typu forward proxy (jak na 3128) wymaga jego wsparcia dla metody
CONNECT i jest kontrolowana flagą `--proxy` (nie testowane wprost w tej sesji, bo ns341156 nie ma
takiego pośrednika — patrz uwaga niżej).

**Zasada bezpieczeństwa i metodologii testowania w tym skillu:** wszystkie przepisy niżej skanują
**własny, lokalny serwer TLS uruchomiony na chwilę specjalnie do testu** (`openssl s_server` z
samopodpisanym certyfikatem na porcie >1024, `127.0.0.1`), **nigdy żaden prawdziwy, zewnętrzny
host** — to w pełni odzwierciedla realne zadanie agenta (klient dostarcza WŁASNY serwer do
przetestowania) i jest zgodne zarówno z polityką sieciową piaskownicy, jak i z ogólną zasadą, żeby
nie skanować celów bez wyraźnego upoważnienia.

## 3. Przegląd opcji istotnych w praktyce

| Opcja | Działanie |
|---|---|
| `URI` | `host`, `host:port` albo `URL` (tylko HTTPS), port 443 domyślny |
| `-p`/`--protocols` | testuje same protokoły TLS/SSL (SSLv2…TLS 1.3, ALPN/HTTP2) |
| `-S`/`--server-defaults` | domyślne wybory serwera i pełne info o certyfikacie |
| `-E`/`--cipher-per-proto` | lista szyfrów per protokół (szybszy odpowiednik `-e`) |
| `-e`/`--each-cipher` | sprawdza KAŻDY lokalny szyfr osobno zdalnie (najdokładniejszy, ale wolny) |
| `-f`/`--fs` | ustawienia forward secrecy |
| `-h`/`--header` | nagłówki bezpieczeństwa (HSTS, HPKP), banner serwera, ciasteczka |
| `-U`/`--vulnerable` | wszystkie testy podatności naraz (Heartbleed, POODLE, ROBOT, CRIME, BREACH, renegocjacja, ticketbleed itd.) |
| `-t protokol` | test usługi ze STARTTLS (`smtp`, `imap`, `ftp`, `postgres`, `mysql` i inne) |
| `--jsonfile`/`-oj`, `--htmlfile`/`-oH`, `--csvfile`/`-oC` | zapis wyniku do pliku w danym formacie, obok wyjścia na ekran |
| `--severity POZIOM` | filtruje ustalenia w CSV/JSON wg progu (`LOW`/`MEDIUM`/`HIGH`/`CRITICAL`) |
| `--connect-timeout`, `--openssl-timeout` | limity czasu, ważne żeby nie "zawiesić" zadania na nieodpowiadającym celu |
| `--warnings batch` | tryb nieinteraktywny — nie zatrzymuje się na błędach/ostrzeżeniach do potwierdzenia (włączane automatycznie z `--file`) |

**Potwierdzona pułapka:** flaga `--fast` (skrót wielu testów) wyświetla ostrzeżenie `'--fast' can
have some undesired side effects thus it is not recommended to use anymore` — traktuj ją jako
przestarzałą; dla przyspieszenia wybieraj pojedyncze, celowane testy (`-p`, `-S`, `-E`) zamiast
pełnego `testssl.sh URI` (który i tak wykonuje prawie wszystko poza `-e`/`-g`), zamiast polegać na
`--fast`.

## 4. Przepisy krok po kroku (przetestowane na ns341156)

Próby w `~/tmp/skille-proby/testssl-sh/` — własny serwer TLS: `openssl req -x509 -newkey rsa:2048
... -subj "/CN=127.0.0.1/O=Danaco Test"` + `openssl s_server -accept 18443 -cert ... -key ... -www`.

### 4.1 Wersja i pomoc
```
testssl.sh --version
testssl.sh --help
```
**Wynik próby:** `testssl version 3.2.2`, OpenSSL 3.5.5 z ~96 szyframi wykryte poprawnie, 0,54 s;
pełna lista opcji (tabela w sekcji 3) potwierdzona.

### 4.2 Test protokołów
```
testssl.sh -p 127.0.0.1:18443
```
**Wynik próby:** 6,05 s, poprawnie wykryte: `SSLv2 not offered (OK)`, `SSLv3 not offered (OK)`,
`TLS 1`/`TLS 1.1 not offered`, **`TLS 1.2 offered (OK)`**, **`TLS 1.3 offered (OK): final`** — zgodne
z rzeczywistą konfiguracją systemowego OpenSSL testowego serwera. Dobry pierwszy, szybki test przy
audycie nowego serwera klienta.

### 4.3 Domyślne ustawienia serwera i certyfikat
```
testssl.sh -S 127.0.0.1:18443
```
**Wynik próby:** 6,84 s, poprawnie wypisany `Signature Algorithm: SHA256 with RSA`, `Common Name
(CN): 127.0.0.1` — zgodne z parametrami wygenerowanego certyfikatu testowego. Ten sam test na
prawdziwym certyfikacie klienta pokazałby dodatkowo wystawcę, ważność, SAN-y, łańcuch zaufania.

### 4.4 Lista szyfrów per protokół
```
testssl.sh -E 127.0.0.1:18443
```
**Wynik próby:** 6,55 s, pełna, czytelna tabela szyfrów per protokół — dla TLS 1.3 trzy nowoczesne
zestawy (`TLS_AES_256_GCM_SHA384`, `TLS_CHACHA20_POLY1305_SHA256`, `TLS_AES_128_GCM_SHA256`, w tym
grupa wymiany kluczy `ECDH/MLKEM` — post-kwantowa hybryda już obsługiwana przez ten OpenSSL), dla
TLS 1.2 kilkanaście zestawów starszych, w tym słabsze (bez PFS, `RSA` zamiast `ECDHE`/`DHE`) — dobry
materiał do rekomendacji klientowi wyłączenia najsłabszych z nich po stronie serwera.

### 4.5 Pełny skan z wyjściem JSON — realny czas i ocena
```
testssl.sh --jsonfile wynik.json 127.0.0.1:18443
```
**Wynik próby:** **56 s** (znacznie dłużej niż pojedyncze testy — pełny domyślny zestaw sprawdzeń),
kod wyjścia 1 (nie 0!), plik JSON **50 666 B** z ustrukturyzowanymi wpisami (`id`, `ip`, `port`,
`severity`, `finding`). Kod wyjścia 1 i ocena `Grade capped to T. Issues with chain of trust (self
signed)` to POPRAWNE, oczekiwane zachowanie dla certyfikatu samopodpisanego testowego — testssl.sh
świadomie obniża ocenę końcową dla braku zaufanego łańcucha certyfikatu, to nie błąd narzędzia.
**Dla realnego audytu certyfikatu klienta z prawdziwym, zaufanym CA ta konkretna przyczyna obniżenia
oceny nie wystąpi.**

### 4.6 Obsługa nieodpowiadającego celu
```
testssl.sh --fast 127.0.0.1:18999
```
**Wynik próby:** 2,47 s, kod wyjścia **246**, czytelny błąd (w polskiej lokalizacji systemowej
serwera): `Połączenie odrzucone` / `Unable to open a socket to 127.0.0.1:18999` / `Fatal error:
Can't connect`. Używaj `--connect-timeout`/`--openssl-timeout` przy audycie wielu adresów naraz
(`--file`), żeby jeden nieodpowiadający cel nie zdominował całego czasu zadania.

### 4.7 Test podatności — dlaczego na świeżym, minimalnym serwerze testowym wynik jest "nudny"

```
testssl.sh -U 127.0.0.1:18443
```
Na `openssl s_server` z nowoczesnym OpenSSL 3.5.5 i domyślnymi ustawieniami wszystkie klasyczne
podatności (Heartbleed, POODLE, CRIME, BREACH, ROBOT, renegocjacja) wykrywane są jako "not
vulnerable" — to POPRAWNY, oczekiwany wynik dla współczesnego stosu TLS, nie oznacza, że test nic nie
wnosi: na starszym/źle skonfigurowanym serwerze klienta (starszy OpenSSL, świadomie włączone stare
protokoły dla zgodności wstecznej) te same testy realnie wychwytują problemy. Wartość tego testu
ujawnia się przy audycie PRAWDZIWEJ, potencjalnie zaniedbanej infrastruktury, nie przy nowym,
domyślnie skonfigurowanym serwerze — traktuj "same OK" na świeżym serwerze testowym jako potwierdzenie
poprawnego działania narzędzia, nie jako dowód, że test jest zbędny.

### 4.8 `-h` — nagłówki bezpieczeństwa HTTP, i uczciwy wynik gdy cel nie mówi HTTP
```bash
testssl.sh --warnings off -h 127.0.0.1:PORT_TLS
```
**Wynik próby:** `Service detected: Couldn't determine what's running on port ... assuming no HTTP
service => skipping all HTTP checks` — na minimalnym `openssl s_server` (goły TLS bez prawdziwej
implementacji HTTP za nim) testssl POPRAWNIE wykrywa brak protokołu HTTP i **pomija** sensownie całą
grupę testów nagłówków (HSTS, CSP, X-Frame-Options) zamiast zwracać mylące puste/błędne wyniki —
zachowanie obronne warte znajomości: `-h` na realnym serwerze WWW klienta wymaga, by cel faktycznie
odpowiadał na żądania HTTP/HTTPS, nie tylko miał otwarty port TLS.

### 4.9 `--csvfile` — wynik do dalszego przetwarzania programowego
```bash
testssl.sh --warnings off --csvfile wynik.csv -e 127.0.0.1:PORT_TLS
```
**Wynik próby:** plik CSV z nagłówkiem `"id","fqdn/ip","port","severity","finding","cve","cwe"` i
wierszem per znalezisko (np. `"pre_128cipher",...,"INFO","No 128 cipher limit bug",...`) — format
gotowy do wczytania przez `pandas`/`csvkit`/arkusz kalkulacyjny bez parsowania kolorowego tekstu
konsoli; obok `--jsonfile`/`--htmlfile` (sekcja 3) trzecia, tabelaryczna alternatywa formatu wyjścia.

### 4.10 Cel bez TLS wcale — zachowanie na zwykłym porcie HTTP
```bash
testssl.sh --warnings off 127.0.0.1:PORT_HTTP_ZWYKLY
```
**Wynik próby:** `doesn't seem to be a TLS/SSL enabled server` — testssl NIE przerywa natychmiast z
błędem krytycznym, tylko kontynuuje próbę testowania protokołów przez surowe gniazda (sekcja
"Testing protocols via sockets"), zgodnie zwracając "nie oferowane" dla każdego z nich — zachowanie
odporne na pomyłkę operatora (podanie złego portu), nie twardy crash.

### 4.11 `-S` — pełne ustawienia serwera i certyfikatu w jednym wywołaniu
```bash
testssl.sh --warnings off -S 127.0.0.1:PORT_TLS
```
**Wynik próby:** sekcja `Server Default`: `OCSP URI --`, `OCSP stapling not offered`, `DNS CAA RR
not offered`, `Certificates provided 1`, `Issuer localhost` — zbiorczy raport ustawień serwera
(certyfikat, OCSP, transparency) w JEDNYM wywołaniu, szerszy niż samo `-S` ograniczone do
protokołów/cipherów — dobry, szybki punkt startowy audytu certyfikatu bez rozbijania na osobne flagi.

### 4.12 `-f` — forward secrecy, krzywe eliptyczne i mechanizmy postkwantowe
```bash
testssl.sh --warnings off -f 127.0.0.1:PORT_TLS
```
**Wynik próby:** `KEMs offered X25519MLKEM768` (mechanizm postkwantowej wymiany kluczy — potwierdza,
że współczesny OpenSSL 3.5.5 testowanego serwera już go obsługuje), `Elliptic curves offered:
prime256v1 secp384r1 secp521r1 X25519 X448`, `Finite field group: ffdhe2048 ffdhe3072` — istotne przy
audycie długoterminowego bezpieczeństwa klienta (odporność na "harvest now, decrypt later"), nie
tylko klasycznej listy cipherów z przepisu 4.4.

### 4.13 `-e` — każdy cipher testowany osobnym, realnym połączeniem
```bash
testssl.sh --warnings off -e 127.0.0.1:PORT_TLS
```
**Wynik próby:** lista cipherów z DODATKOWĄ kolumną siły wymiany kluczy per pozycja (`DH 2048`,
`ECDH 253`) kolorowaną wg oceny bezpieczeństwa — różni się od `-E` (przepis 4.4, cipherlist per
protokół zbiorczo) tym, że `-e` faktycznie NAWIĄZUJE osobne połączenie TLS dla każdego cipheru z
osobna (wolniejsze, ale wykrywa cipher rzeczywiście zaakceptowany przez serwer w praktyce, nie tylko
zadeklarowany jako obsługiwany).

### 4.14 Audyt własnej domeny produkcyjnej i interpretacja (sprawdzone 01.10.2026)

```bash
testssl.sh --quiet --color 0 --jsonfile pelny.json https://danaco-nexus.pl   # 56 s, kod 0
jq -r '.[] | select(.severity|test("LOW|MEDIUM|HIGH|CRITICAL|WARN")) | "\(.id) \(.severity) \(.finding)"' pelny.json
jq -r '.[] | select(.id=="overall_grade" or .id=="cert_expirationStatus") | "\(.id) \(.finding)"' pelny.json
```

Wynik dla bramy Caddy danaco-nexus: 179 pozycji (113 INFO, 62 OK, 2 LOW, 1 MEDIUM, 1 WARN), ocena
**A+**; TLS 1.2 i 1.3 (1.0/1.1/SSLv3 wyłączone), forward secrecy, wymiana kluczy postkwantowa
`X25519MLKEM768`, certyfikat ECDSA P-256 / SHA-384 od Let's Encrypt, ważny jeszcze 77 dni
(`2026-12-18`), łańcuch zaufania poprawny. Ustalenia do oceny:

| Ustalenie | Waga | Ocena i decyzja |
|---|---|---|
| `BREACH` — „potentially VULNERABLE, gzip HTTP compression detected” | MEDIUM | Realne tylko, gdy odpowiedź skompresowana zawiera jednocześnie sekret (token CSRF) i dane od użytkownika. Strona statyczna/aplikacja SPA z tokenami w nagłówkach — akceptowalne; formularze z tokenem w HTML — wyłączyć kompresję dla tych ścieżek albo maskować token. Test sprawdza tylko `/`. |
| `DNS_CAArecord` — brak | LOW | Dodać `CAA 0 issue "letsencrypt.org"` (domena firmowa `danacogroup.com.pl` już go ma) — ogranicza, kto może wystawić certyfikat. |
| `TLS_session_ticket` — ważny 604800 s | LOW | Domyślne Caddy (rotacja kluczy biletów); akceptowalne. |
| `OCSP_stapling` — not offered | INFO | Let's Encrypt wycofał OCSP w 2025 — brak staplingu jest oczekiwany, nie błąd. |
| `engine_problem` | WARN | Dotyczy lokalnego `openssl` (brak GOST) — ostrzeżenie narzędzia, nie serwera. |

**Kod wyjścia nie jest oceną:** przy ustaleniu MEDIUM skan zakończył się kodem 0. Bramkę buduj na
JSON (`severity` i `overall_grade`), nie na `$?`. `--severity LOW` ogranicza JSON do ustaleń ≥ LOW
(4 pozycje zamiast 179) — wygodne do raportu, ale gubi ocenę i daty certyfikatu.

**Kryteria „gotowe do produkcji”:** ocena A lub A+; brak SSLv3/TLS 1.0/1.1; brak HIGH/CRITICAL;
certyfikat ważny ≥ 30 dni (Let's Encrypt odnawia ~30 dni przed końcem — mniej oznacza zepsute
odnawianie); HSTS z `max-age` ≥ 1 rok; CAA ustawione; każde MEDIUM opisane decyzją jak w tabeli.
Testuj wyłącznie domeny własne albo z pisemną zgodą właściciela.

## 5. Jakość, wydajność, limity, pułapki

- **`--fast` przestarzałe** (sekcja 3) — nie używaj, wybieraj pojedyncze testy celowane zamiast tego
  skrótu.
- **Pełny skan trwa rzędu minuty nawet na minimalnym, lokalnym celu** (przepis 4.5, 56 s) — dla
  wielu hostów naraz rozważ `--file`/`--mode parallel` i jawne, krótsze timeouty, żeby zmieścić się w
  limicie czasu `run_program`.
- **Kod wyjścia nie odzwierciedla wagi ustaleń** (przepis 4.14: MEDIUM przy kodzie 0; przepis 4.5: kod niezerowy przy niskiej ocenie) — to
  narzędzie sygnalizuje ZNALEZIONE problemy przez kod wyjścia, podobnie jak wiele innych skanerów
  tej klasy (patrz analogiczna zasada w skillu `detekt`); zawsze czytaj TREŚĆ wyniku (JSON/log), nie
  tylko kod wyjścia.
- **Locale systemowe wpływa na komunikaty błędów** (przepis 4.6 — komunikat po polsku) — jeśli
  parsujesz komunikaty błędów programowo, nie zakładaj angielskiego tekstu bez sprawdzenia
  `LC_ALL`/`LANG` środowiska wywołania.
- **Testuj wyłącznie cele, do których masz prawo** — zasada nadrzędna nad wszystkimi innymi w tym
  skillu.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **`openssl s_client`/`s_server`** — budowa własnego, kontrolowanego celu testowego (jak w tej
  sesji) do bezpiecznej nauki/weryfikacji narzędzia bez dotykania realnej infrastruktury.
- **`lighthouse`** — audyt WARSTWY APLIKACJI (wydajność, dostępność, SEO, częściowo bezpieczeństwo
  nagłówków) jako uzupełnienie audytu WARSTWY TRANSPORTOWEJ TLS wykonywanego przez `testssl.sh` —
  razem dają szerszy obraz gotowości produkcyjnej strony klienta.
- **`zap`** — skan bezpieczeństwa logiki aplikacji (XSS, SQLi) jako kolejna, odrębna warstwa audytu
  ponad samym TLS.
- **Weryfikacja wyniku:** parsowanie `--jsonfile` przez `jq '.[] | select(.severity == "CRITICAL" or
  .severity == "HIGH")'` do wyciągnięcia tylko poważnych ustaleń w automatycznej bramce jakości przed
  rekomendacją "gotowe do produkcji" dla infrastruktury klienta.

## 7. Licencja

testssl.sh jest na licencji **GPLv2** (potwierdzone w banerze programu: "free software. Distribution
and modification under GPLv2 permitted. USAGE w/o ANY WARRANTY. USE IT AT YOUR OWN RISK!") — użycie
jako narzędzie audytu jest bez ograniczeń komercyjnych; licencja dotyczy dystrybucji/modyfikacji
kodu źródłowego samego skryptu.
