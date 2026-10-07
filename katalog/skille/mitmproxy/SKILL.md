---
name: mitmproxy
description: "mitmproxy 12.2 (mitmdump, mitmproxy, mitmweb) — pośrednik HTTP(S) do podglądu, nagrywania i modyfikacji ruchu: przechwytywanie HTTPS z własnym CA, tryb odwrotnego proxy, odtwarzanie nagranych odpowiedzi jako atrapa serwera (server replay), podmiana plików i nagłówków bez kodu (--map-local, --modify-headers), addony Pythona do awarii i opóźnień, eksport HAR, maskowanie sekretów w nagraniach. Użyj, gdy pada „podejrzyj, co aplikacja wysyła do API”, „nagraj ruch do testów”, „atrapa API offline”, „zasymuluj błąd 503/wolną sieć”, „HAR dla klienta”. Wyłącznie na własnym ruchu i celach lokalnych. Uczy: zaufanie CA po stronie klienta i weryfikacja certyfikatu celu, wybór trybu (regular/reverse), filtry jako argument pozycyjny, składnia --map-local, nagrania jako dane wrażliwe. Skan podatności: zap; konfiguracja TLS serwera: testssl.sh; stałe proxy produkcyjne: caddy."
license: MIT — bez ograniczeń użycia komercyjnego.
---

# mitmproxy — podgląd, nagrywanie i modyfikacja ruchu HTTP(S)

## 1. Do czego służy, kiedy sięgać, a kiedy nie

mitmproxy staje między klientem a serwerem: klient łączy się z nim (jako zwykłym proxy albo jako
z „serwerem” w trybie odwrotnym), mitmproxy przekazuje ruch dalej i widzi każde żądanie i odpowiedź.
HTTPS odszyfrowuje, podając klientowi certyfikat wystawiony przez **własne CA** — działa tylko wtedy,
gdy klient temu CA ufa (świadoma decyzja operatora). Trzy polecenia, jeden silnik: `mitmdump`
(bez interfejsu — do automatyzacji), `mitmproxy` (TUI), `mitmweb` (panel WWW z tokenem).

Kiedy sięgać:
- diagnoza integracji: co dokładnie wysyła aplikacja/SDK (nagłówki, treść, kolejność wywołań);
- nagranie prawdziwych odpowiedzi i **odtwarzanie ich jako atrapy serwera** w testach offline;
- testy odporności klienta: błędy 5xx, opóźnienia, podmienione odpowiedzi — bez zmiany serwera;
- materiał dla klienta lub zespołu: HAR z sesji, z zamaskowanymi sekretami.

Zakres: **tylko własny ruch i własne cele lokalne (127.0.0.1)** — przechwytywanie cudzego ruchu bez
zgody jest niedopuszczalne.

Kiedy NIE — i czym:

| Sytuacja | Narzędzie | Dlaczego |
|---|---|---|
| skan podatności aplikacji WWW | `zap` | aktywne testy, raport ryzyk |
| konfiguracja TLS serwera (protokoły, szyfry) | `testssl.sh` | mitmproxy kończy TLS po swojej stronie |
| jednorazowe żądanie | `curl`, `httpx` | bez pośrednika |
| produkcyjne odwrotne proxy | `caddy` | mitmproxy to narzędzie diagnostyczne |
| testy obciążeniowe | `locust`, `k6` | mitmproxy dodaje narzut |

## 2. Uruchamianie na serwerze

| Element | Wartość (sprawdzone 02.10.2026) |
|---|---|
| Polecenia | `mitmdump`, `mitmproxy`, `mitmweb` (nakładki) → `/danaco/programy/kod/mitmproxy/srodowisko/bin/` |
| Wersja | `mitmdump --version` → `Mitmproxy: 12.2.3, Python: 3.13.15` |
| Katalog CA | nakładka ustawia `--set confdir=$XDG_CONFIG_HOME/mitmproxy` (domyślne `~/.mitmproxy` jest niezapisywalne); w zadaniach podawaj własny `--set confdir=KATALOG` |
| Pliki CA | `mitmproxy-ca-cert.pem` (do zaufania przez klienta), `mitmproxy-ca.pem` (**klucz prywatny CA**) — powstają przy pierwszym starcie |
| Start | ok. 0,9 s (interpreter Pythona) |

W automatyzacji używaj `mitmdump` (bez TTY i przeglądarki). Zawsze `--listen-host 127.0.0.1` —
domyślnie mitmproxy nasłuchuje na wszystkich interfejsach, a otwarty pośrednik to furtka. Każdy
uruchomiony proces zatrzymaj po PID (`ss -ltnp | grep :PORT`).

## 3. Wiedza dziedzinowa

**Dwa zaufania przy HTTPS** (sprawdzone na lokalnym celu z certyfikatem samopodpisanym):
1. *klient → mitmproxy*: klient musi ufać CA mitmproxy (`curl --cacert $K/mitmproxy-ca-cert.pem`,
   w Pythonie `REQUESTS_CA_BUNDLE`/`SSL_CERT_FILE`, w Node `NODE_EXTRA_CA_CERTS`). Bez tego `curl`
   kończy się kodem 60 (certyfikat niezaufany) — i dobrze: tak wygląda wykrycie podsłuchu.
2. *mitmproxy → serwer*: mitmproxy weryfikuje certyfikat celu. Cel z certyfikatem samopodpisanym →
   `Certificate verify failed: self-signed certificate`, klient dostaje **502**. Poprawnie: wskaż CA
   celu `--set ssl_verify_upstream_trusted_ca=cel.crt` (kod 200); `--ssl-insecure` wyłącza
   weryfikację — tylko dla własnych celów testowych.

Aplikacje z **przypinaniem certyfikatu** (pinning, część aplikacji mobilnych i SDK) odrzucą CA
mitmproxy niezależnie od zaufania systemowego — to nie błąd konfiguracji.

**Tryby:**

| Tryb | Klient łączy się z | Kiedy |
|---|---|---|
| `regular` (domyślny) | proxy (`curl -x`, `HTTPS_PROXY`) | klient obsługuje ustawienie proxy |
| `reverse:https://cel:port` | mitmproxy jak z serwerem | klient nie obsługuje proxy; podmiana adresu bazowego API; ten sam port przyjmuje HTTP i HTTPS (sprawdzone: oba 200) |
| `upstream:http://proxy:port` | proxy, które przekazuje do kolejnego proxy | łańcuch pośredników |
| `socks5`, `transparent` | — | specjalne przypadki (transparent wymaga reguł sieci systemu) |

**Nagranie to dane wrażliwe.** Plik `.flow` i HAR zawierają tokeny, ciasteczka, dane osobowe w
treści. Przed przekazaniem dalej zamaskuj je (przepis 7), przechowuj w katalogu zadania, usuń po
pracy. Klucz `mitmproxy-ca.pem` pozwala podszyć się pod dowolną stronę wobec klienta, który ufa temu
CA — nigdy nie instaluj tego CA w zaufanych systemowych i nie kopiuj poza zadanie.

**Kryteria dobrej pracy:** nasłuch tylko na 127.0.0.1; ruch tylko własny; nagrania zamaskowane;
atrapa (server replay) z jasną polityką dla nienagranych żądań (404/500, nie ciche przekazanie do
prawdziwego serwera); procesy zatrzymane.

## 4. Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `--listen-host 127.0.0.1 --listen-port N` | adres i port pośrednika |
| `--mode reverse:https://127.0.0.1:P` | odwrotne proxy do celu |
| `-w plik.flow` / `-r plik.flow` / `-n` | zapisz / czytaj nagranie / bez nasłuchu |
| `-s addon.py` | addon Pythona (hooki `request`, `response`, `error`; mogą być `async`) |
| `-S plik.flow`, `--server-replay-extra 404\|500\|forward\|kill`, `--server-replay-reuse` | odtwarzanie odpowiedzi z nagrania |
| `-C plik.flow` | ponowne wysłanie nagranych żądań (client replay) |
| `--map-local "\|regex-url\|ścieżka"` | odpowiedź z lokalnego pliku |
| `--modify-headers "/filtr/Nagłówek/wartość"` | dopisanie/zmiana nagłówka (`~s` odpowiedzi, `~q` żądania) |
| `--modify-body "/filtr/regex/zamiana"`, `--map-remote` | zmiana treści, przekierowanie adresu |
| `--ssl-insecure`, `--set ssl_verify_upstream_trusted_ca=plik` | weryfikacja certyfikatu celu |
| `--set hardump=plik.har` | zapis HAR przy zamknięciu |
| `--set flow_detail=0..4`, `-q` | szczegółowość logu, cisza |
| filtr jako **ostatni argument pozycyjny** | np. `"~u dane.json"`, `"~m POST & ~c 500"` |

Język filtrów: `~u` URL, `~d` domena, `~m` metoda, `~c` kod, `~h`/`~hq`/`~hs` nagłówki, `~b`/`~bq`/
`~bs` treść, `~t` typ treści, `~q` żądanie bez odpowiedzi, `~s` odpowiedź, `~a` zasób, `~e` błąd;
łączenie `&`, `|`, `!`, nawiasy. Więcej: `references/addony-i-jezyk-filtrow.md`.

## 5. Przepisy krok po kroku (sprawdzone 02.10.2026)

Cel próbny: lokalny serwer HTTPS z certyfikatem samopodpisanym (`openssl req -x509 … -subj
/CN=127.0.0.1 -addext subjectAltName=IP:127.0.0.1` + `ssl.SSLContext` w `http.server`) na
`127.0.0.1:10031`, plik `dane.json`. `K=$PWD/konf` — katalog CA zadania.

### Przepis 1. Podgląd i nagranie HTTPS

```bash
mitmdump --set confdir=$K --listen-host 127.0.0.1 --listen-port 10030 \
  --set ssl_verify_upstream_trusted_ca=$PWD/cel.crt -w nagranie.flow &
curl -s -x http://127.0.0.1:10030 --cacert $K/mitmproxy-ca-cert.pem https://127.0.0.1:10031/dane.json
# {"wiadomosc":"witaj z celu https","token_sesji":"abc"}
```

Log: `GET https://127.0.0.1:10031/dane.json HTTP/1.1  << HTTP/1.0 200 OK 55b`. Bez `--cacert`:
`curl` kod 60. Bez zaufania do certyfikatu celu: 502.

### Przepis 2. Odczyt nagrania i filtrowanie

```bash
mitmdump -nr nagranie.flow --set flow_detail=3            # pełne nagłówki i treść
mitmdump -nr nagranie.flow --set flow_detail=1 "~u dane.json"
mitmdump -nr nagranie.flow "~m POST"                       # tylko POST
```

`--filter` i `--view-filter` w tej wersji nie działają (nieznane flagi), mimo podpowiedzi w
komunikacie błędu — filtr podaje się na końcu jako argument pozycyjny.

### Przepis 3. Odwrotne proxy — gdy klient nie obsługuje ustawienia proxy

```bash
mitmdump --set confdir=$K --listen-host 127.0.0.1 --listen-port 10035 \
  --mode reverse:https://127.0.0.1:10031 --ssl-insecure -w rev.flow &
curl -s http://127.0.0.1:10035/dane.json                                  # 200
curl -s --cacert $K/mitmproxy-ca-cert.pem https://127.0.0.1:10035/dane.json   # 200
```

W aplikacji zmieniasz tylko adres bazowy API na `http://127.0.0.1:10035`.

### Przepis 4. Atrapa serwera z nagrania (testy offline)

```bash
mitmdump --set confdir=$K --listen-host 127.0.0.1 --listen-port 10036 \
  -S nagranie.flow --server-replay-extra 404 --server-replay-reuse &
curl -s -x http://127.0.0.1:10036 --cacert $K/mitmproxy-ca-cert.pem https://127.0.0.1:10031/dane.json   # 200, nagrana treść
curl -s -o /dev/null -w '%{http_code}' -x http://127.0.0.1:10036 --cacert $K/mitmproxy-ca-cert.pem https://127.0.0.1:10031/inny.json   # 404
```

Sprawdzone: podczas odtwarzania do prawdziwego celu nie poszło **ani jedno** żądanie (log celu bez
nowych wpisów). `--server-replay-reuse` pozwala użyć tej samej odpowiedzi wiele razy (bez niego każda
nagrana odpowiedź służy raz). `--server-replay-extra 404` dla nienagranych żądań — test od razu
pokaże brakujące nagrania, zamiast cicho wołać prawdziwe API (`forward`). Dopasowanie żądań: metoda,
adres, zapytanie i treść; zmienne parametry (znacznik czasu, nonce) pomiń
`--set server_replay_ignore_params=ts`.

### Przepis 5. Podmiana odpowiedzi plikiem i dopisanie nagłówka (bez kodu)

```bash
echo '{"wiadomosc":"atrapa z dysku"}' > atrapa.json
mitmdump --set confdir=$K --listen-host 127.0.0.1 --listen-port 10038 --ssl-insecure \
  --map-local "|dane\.json$|$PWD/atrapa.json" --modify-headers "/~s/X-Srodowisko/test" &
curl -s -D - -x http://127.0.0.1:10038 --cacert $K/mitmproxy-ca-cert.pem https://127.0.0.1:10031/dane.json
# X-Srodowisko: test … {"wiadomosc":"atrapa z dysku"}
```

Składnia `--map-local`: `|wyrażenie-regularne-URL|ścieżka` (pierwszy znak to separator; opcjonalnie
`|filtr|regex|ścieżka`). Sprawdzone: `"|~u /dane.json|…"` **nie działa** — `~u` w miejscu wyrażenia
URL nic nie dopasowuje i odpowiedź przychodzi z prawdziwego celu, bez błędu.

### Przepis 6. Awarie i opóźnienia (odporność klienta)

```bash
mitmdump --set confdir=$K --listen-host 127.0.0.1 --listen-port 10041 \
  --mode reverse:https://127.0.0.1:10031 --ssl-insecure \
  -s /danaco/programy/katalog/skille/mitmproxy/references/awarie.py &
curl -s -w ' [%{http_code}]' http://127.0.0.1:10041/awaria    # {"blad":"symulowana awaria"} [503], Retry-After: 5
curl -s -o /dev/null -w '%{time_total}' http://127.0.0.1:10041/wolno   # 2,01 s
```

`http.Response.make(...)` w hooku `request` odpowiada bez kontaktu z celem; `async def request` z
`asyncio.sleep` opóźnia jedno żądanie bez blokowania innych. Sprawdzaj w kliencie: ponawianie z
odstępem (`Retry-After`), limit czasu, komunikat dla użytkownika.

### Przepis 7. Maskowanie sekretów przed przekazaniem nagrania

```bash
mitmdump -nr surowe.flow -s /danaco/programy/katalog/skille/mitmproxy/references/maskuj.py -w czyste.flow
mitmdump -nr czyste.flow --set flow_detail=3 | grep -ciE 'Bearer tajne|"abc"'   # 0 (w surowym: 2)
```

Addon zamienia na `***` nagłówki `Authorization`, `Cookie`, `Set-Cookie`, `X-Api-Key` i pola JSON
`token*`, `password`, `haslo`, `secret*`. Maskuj **offline** na kopii — addon maskujący włączony na
żywo zmieniłby też odpowiedzi widziane przez klienta (sprawdzone: klient dostał `"token_sesji":"***"`).

### Przepis 8. HAR dla przeglądarki lub klienta

```bash
mitmdump --set confdir=$K --listen-host 127.0.0.1 --listen-port 10042 --set hardump=$PWD/sesja.har &
# … ruch …; HAR zapisuje się przy zamknięciu procesu (kill)
```

Sprawdzone wcześniej: HAR 1.2 (`log.creator.name: "mitmproxy"`), otwiera się w DevTools → Network →
Import. Zamaskuj sekrety przed wysłaniem (najpierw `.flow` → przepis 7 → `-nr czyste.flow --set
hardump=…`).

### Przepis 9. Panel WWW (`mitmweb`)

```bash
mitmweb --set confdir=$K --listen-host 127.0.0.1 --listen-port 10043 --web-host 127.0.0.1 --web-port 10044 --set web_open_browser=false
```

Panel wymaga tokenu z adresu wypisanego przy starcie — `curl` bez tokenu dostał 403. Przydatny dla
człowieka z przekierowaniem portu SSH; w automatyzacji zbędny.

## 6. Pułapki

- **Nasłuch na wszystkich interfejsach** bez `--listen-host 127.0.0.1`.
- **`--ssl-insecure` na stałe** — maskuje prawdziwe problemy z certyfikatem celu; dla stałych celów
  `ssl_verify_upstream_trusted_ca`.
- **`--map-local` z filtrem w miejscu URL** — cicho nie działa (przepis 5).
- **Filtr przez `--filter`/`--view-filter`** — nieznane flagi; filtr pozycyjny na końcu.
- **Server replay bez polityki dla nienagranych** — domyślnie żądania mogą trafić do prawdziwego
  serwera; ustaw `--server-replay-extra 404`.
- **Aplikacje z pinningiem certyfikatu** — nie przechwycisz bez modyfikacji aplikacji.
- **WebSocket**: wiadomości przechodzą przez osobny hook `websocket_message(flow)`, nie przez
  `request`/`response` — addon modyfikujący treść HTTP ich nie zobaczy (tu niesprawdzane).
- **Pozostawione procesy** — każdy `mitmdump &` zatrzymaj po PID.

## 7. Łączenie z innymi programami

- `curl`/`httpx` — klienci testowi; `jq` — analiza treści JSON z nagrań.
- `zap` — skan podatności tej samej aplikacji lokalnej (mitmproxy może stać przed nim jako upstream).
- `testssl.sh` — konfiguracja TLS prawdziwego serwera.
- Testy integracyjne (`pytest`, `newman`, `playwright`) — przeciw atrapie z przepisu 4 zamiast
  prawdziwego API.
- Kontrola końcowa: rozmiar i liczba przepływów (`mitmdump -nr plik --set flow_detail=1 | wc -l`),
  zamaskowane sekrety (przepis 7), brak procesów na portach zadania.

## 8. Licencja

mitmproxy — MIT. Wygenerowane CA (`confdir`) to materiał kluczowy instalacji — nie kopiuj go poza
zadanie i nie instaluj jako zaufanego w systemie.
