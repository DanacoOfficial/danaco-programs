---
name: mitmdump
description: "mitmdump (mitmproxy 12.2.3) to pośrednik HTTP(S) bez interfejsu do podglądu, nagrywania i modyfikacji własnego ruchu: zapis przepływów do pliku, odczyt z filtrem, odwrotne proxy, odtwarzanie nagrań jako atrapa serwera, podmiana odpowiedzi i nagłówków bez kodu (--map-local, --modify-headers), addony Pythona do awarii, opóźnień i maskowania sekretów, eksport HAR. Sięgaj po ten skill przy zleceniach: podejrzyj, co aplikacja wysyła do API, nagraj ruch do testów, atrapa API offline, zasymuluj błąd 503 lub wolną sieć, HAR dla klienta. Wyłącznie własny ruch i cele lokalne. Interfejs w terminalu to mitmproxy, panel w przeglądarce to mitmweb."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program mitmdump (mitmproxy): MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0071
  program: mitmdump
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "12.2.3"
---

# mitmdump

Skill programu `mitmdump`: pośrednik HTTP(S) bez interfejsu, do automatyzacji. Ten plik jest rdzeniem i mapą
paczki; szczegóły tematyczne leżą w plikach `references/` i `scripts/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `mitmdump`

`mitmdump` staje między klientem a serwerem. Klient łączy się z nim jako ze zwykłym proxy albo, w trybie
odwrotnym, jak z serwerem. `mitmdump` przekazuje ruch dalej i widzi każde żądanie oraz odpowiedź. HTTPS
odszyfrowuje, podając klientowi certyfikat wystawiony przez własne CA; działa to tylko wtedy, gdy klient temu
CA ufa, co jest świadomą decyzją operatora.

Rodzina ma trzy polecenia i jeden silnik: `mitmdump` (bez interfejsu, do skryptów i CI), `mitmproxy`
(interfejs tekstowy w terminalu) i `mitmweb` (panel w przeglądarce z tokenem).

Kiedy sięgnąć po `mitmdump`:

- diagnoza integracji: co dokładnie wysyła aplikacja lub SDK (nagłówki, treść, kolejność wywołań),
- nagranie prawdziwych odpowiedzi i odtwarzanie ich jako atrapy serwera w testach offline,
- test odporności klienta: błędy 5xx, opóźnienia, podmienione odpowiedzi, bez zmiany serwera,
- materiał dla klienta lub zespołu: HAR z sesji z zamaskowanymi sekretami.

Zakres: wyłącznie własny ruch i cele lokalne (`127.0.0.1`). Przechwytywanie cudzego ruchu bez zgody jest
niedopuszczalne.

## 2. Kiedy użyć `mitmdump`, a kiedy innego programu

| Sytuacja | Wybór |
|---|---|
| automatyzacja, CI, skrypt bez człowieka | `mitmdump` |
| interaktywny przegląd w terminalu, edycja żądania na żywo | `mitmproxy` |
| pokazanie ruchu człowiekowi w przeglądarce | `mitmweb` |
| skan podatności aplikacji WWW | `zap` |
| konfiguracja TLS serwera (protokoły, szyfry) | `testssl.sh` |
| jednorazowe żądanie | `curl`, `httpx` |
| stałe produkcyjne odwrotne proxy | `caddy` |
| testy obciążeniowe | `locust`, `k6` |

`mitmdump` jest narzędziem diagnostycznym i dodaje narzut, dlatego nie zostawiaj go uruchomionego na stałe.

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `mitmdump` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/mitmdump` |
| środowisko | `/danaco-nexus/danaco-programs/kod/mitmproxy/srodowisko/bin/` |
| wersja | `mitmdump --version` wypisuje `Mitmproxy: 12.2.3, Python: 3.13.15` |
| dziedzina w rejestrze | bezpieczenstwo |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| powiązane programy | `mitmproxy`, `mitmweb` |
| czas startu | około 0,9 s |

Katalog CA: nakładka ustawia `--set confdir=$XDG_CONFIG_HOME/mitmproxy`, bo domyślny `~/.mitmproxy` jest
niezapisywalny. W zadaniach podawaj własny katalog: `--set confdir=KATALOG`. W katalogu powstają pliki
`mitmproxy-ca-cert.pem` (certyfikat do zaufania po stronie klienta) i `mitmproxy-ca.pem` (klucz prywatny CA).

Gdzie działa:

- na `danaco-nexus` polecenie `mitmdump` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

## 4. Zasady bezpiecznej pracy

1. Zawsze `--listen-host 127.0.0.1`. Domyślnie `mitmdump` nasłuchuje na wszystkich interfejsach, a otwarty
   pośrednik to furtka.
2. Ruch tylko własny, cele lokalne.
3. Nagrania (`.flow`, HAR) zawierają tokeny, ciasteczka i dane osobowe. Przed przekazaniem zamaskuj je,
   trzymaj w katalogu zadania i usuń po pracy.
4. Klucz `mitmproxy-ca.pem` pozwala podszyć się pod dowolną stronę wobec klienta, który ufa temu CA. Nie
   instaluj CA jako zaufanego w systemie i nie kopiuj poza zadanie.
5. Każdy uruchomiony proces zatrzymaj po PID (`ss -ltnp | grep :PORT`).
6. Atrapa serwera z jasną polityką dla żądań nienagranych (404 lub 500), a nie ciche przekazanie do
   prawdziwego serwera.

## 5. Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `--listen-host 127.0.0.1`, `--listen-port N` | adres i port pośrednika |
| `--mode reverse:https://127.0.0.1:P` | odwrotne proxy do celu |
| `-w plik.flow` | zapis nagrania |
| `-r plik.flow` | odczyt nagrania |
| `-n` | bez nasłuchu (z `-r` odczyt offline) |
| `-s addon.py` | addon Pythona; flagę można powtórzyć |
| `-S plik.flow` | odtwarzanie odpowiedzi z nagrania (server replay) |
| `--server-replay-extra 404` | odpowiedź dla żądań nienagranych (`404`, `500`, `forward`, `kill`) |
| `--server-replay-reuse` | ta sama odpowiedź wiele razy |
| `-C plik.flow` | ponowne wysłanie nagranych żądań (client replay) |
| `--map-local "|regex-url|ścieżka"` | odpowiedź z lokalnego pliku |
| `--modify-headers "/filtr/Nagłówek/wartość"` | dopisanie lub zmiana nagłówka (`~s` odpowiedzi, `~q` żądania) |
| `--modify-body "/filtr/regex/zamiana"` | zmiana treści |
| `--map-remote` | przekierowanie adresu |
| `--ssl-insecure` | wyłącza weryfikację certyfikatu celu, tylko cele testowe |
| `--set ssl_verify_upstream_trusted_ca=plik` | CA celu do weryfikacji |
| `--set hardump=plik.har` | zapis HAR przy zamknięciu |
| `--set flow_detail=0..4` | szczegółowość logu |
| `-q` | cisza |
| filtr jako ostatni argument pozycyjny | na przykład `"~u dane.json"`, `"~m POST & ~c 500"` |

Pełny język filtrów i addony: `references/addony-i-jezyk-filtrow.md`. Tryby, certyfikaty i diagnoza braku
ruchu: `references/tryby-i-certyfikaty.md`.

## 6. Dwa zaufania przy HTTPS (skrót)

1. Klient wobec `mitmdump`: klient musi ufać CA `mitmdump` (`curl --cacert`). Bez tego `curl` kończy się
   kodem 60.
2. `mitmdump` wobec celu: cel z certyfikatem samopodpisanym daje 502, dopóki nie wskażesz jego CA opcją
   `--set ssl_verify_upstream_trusted_ca=cel.crt`.

Aplikacje z przypinaniem certyfikatu odrzucą CA `mitmdump` niezależnie od konfiguracji.

## 7. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki. Skrypt
`przygotuj-cel.sh` tworzy certyfikat samopodpisany, plik `dane.json` i lokalny cel HTTPS na zadanym porcie;
zapisuje `cel.pid`.

### Przepis 1: wersja programu

```bash przepis
mitmdump --version
# oczekiwane: Mitmproxy: 12.2.3
```

### Przepis 2: podgląd i nagranie HTTPS

```bash przepis
sh $SKILL_DIR/scripts/nagraj-przeplyw.sh 10030 10031 nagranie.flow
cat odpowiedz.json
test -s nagranie.flow && echo nagranie-zapisane
# limit: 300
# oczekiwane: witaj z celu https
# oczekiwane: nagranie-zapisane
```

Skrypt `nagraj-przeplyw.sh` uruchamia cel HTTPS i `mitmdump` z zapisem `-w`, wykonuje jedno żądanie przez
pośrednika (z `--cacert` do CA `mitmdump` i weryfikacją certyfikatu celu przez
`ssl_verify_upstream_trusted_ca`) i zatrzymuje oba procesy.

Bez `--cacert` `curl` kończy się kodem 60, a bez zaufania do certyfikatu celu klient dostaje 502.

### Przepis 3: odczyt nagrania z filtrem

```bash przepis
sh $SKILL_DIR/scripts/nagraj-przeplyw.sh 10032 10033 nagranie.flow
mitmdump -nr nagranie.flow --set flow_detail=1 "~u dane.json"
# limit: 300
# oczekiwane: dane.json
```

Filtr podajesz na końcu jako argument pozycyjny. Flagi `--filter` i `--view-filter` w tej wersji nie działają.

### Przepis 4: odwrotne proxy

```bash przepis
K=$PWD/konf
sh $SKILL_DIR/scripts/przygotuj-cel.sh 10034
mitmdump --set confdir=$K --listen-host 127.0.0.1 --listen-port 10035 \
  --mode reverse:https://127.0.0.1:10034 --ssl-insecure > mitm.log 2>&1 &
echo $! > mitm.pid
sh $SKILL_DIR/scripts/czekaj-na-port.sh 10035
echo http=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:10035/dane.json)
echo https=$(curl -s -o /dev/null -w '%{http_code}' --cacert $K/mitmproxy-ca-cert.pem https://127.0.0.1:10035/dane.json)
kill $(cat mitm.pid) $(cat cel.pid)
# limit: 300
# oczekiwane: http=200
# oczekiwane: https=200
```

W aplikacji zmieniasz tylko adres bazowy API na adres `mitmdump`, bez ustawiania proxy po stronie klienta.

### Przepis 5: atrapa serwera z nagrania

```bash przepis
K=$PWD/konf
sh $SKILL_DIR/scripts/nagraj-przeplyw.sh 10036 10037 nagranie.flow
sh $SKILL_DIR/scripts/przygotuj-cel.sh 10037
mitmdump --set confdir=$K --listen-host 127.0.0.1 --listen-port 10039 \
  -S nagranie.flow --server-replay-extra 404 --server-replay-reuse > atrapa.log 2>&1 &
echo $! > mitm.pid
sh $SKILL_DIR/scripts/czekaj-na-port.sh 10039
echo nagrane=$(curl -s -o /dev/null -w '%{http_code}' -x http://127.0.0.1:10039 --cacert $K/mitmproxy-ca-cert.pem https://127.0.0.1:10037/dane.json)
echo nienagrane=$(curl -s -o /dev/null -w '%{http_code}' -x http://127.0.0.1:10039 --cacert $K/mitmproxy-ca-cert.pem https://127.0.0.1:10037/inny.json)
kill $(cat mitm.pid) $(cat cel.pid)
# limit: 300
# oczekiwane: nagrane=200
# oczekiwane: nienagrane=404
```

Podczas odtwarzania żądania nie trafiają do prawdziwego celu. Opcja `--server-replay-extra 404` sprawia, że
brakujące nagrania wychodzą w testach od razu jako 404, zamiast cicho wołać prawdziwe API. Dopasowanie żądań
obejmuje metodę, adres, zapytanie i treść; zmienne parametry (znacznik czasu, nonce) pomiń przez
`--set server_replay_ignore_params=ts`.

### Przepis 6: podmiana odpowiedzi plikiem i nagłówek bez kodu

```bash przepis
K=$PWD/konf
sh $SKILL_DIR/scripts/przygotuj-cel.sh 10040
echo '{"wiadomosc":"atrapa z dysku"}' > atrapa.json
mitmdump --set confdir=$K --listen-host 127.0.0.1 --listen-port 10038 --ssl-insecure \
  --map-local "|dane\.json$|$PWD/atrapa.json" --modify-headers "/~s/X-Srodowisko/test" > mitm.log 2>&1 &
echo $! > mitm.pid
sh $SKILL_DIR/scripts/czekaj-na-port.sh 10038
curl -s -D - -x http://127.0.0.1:10038 --cacert $K/mitmproxy-ca-cert.pem https://127.0.0.1:10040/dane.json
kill $(cat mitm.pid) $(cat cel.pid)
# limit: 300
# oczekiwane: X-Srodowisko: test
# oczekiwane: atrapa z dysku
```

Składnia `--map-local`: `|wyrażenie-regularne-URL|ścieżka`; pierwszy znak to separator, opcjonalnie
`|filtr|regex|ścieżka`. Zapis `"|~u /dane.json|..."` nie działa: `~u` w miejscu wyrażenia URL nic nie
dopasowuje, a odpowiedź przychodzi z prawdziwego celu, bez błędu.

### Przepis 7: awarie i opóźnienia

```bash przepis
K=$PWD/konf
sh $SKILL_DIR/scripts/przygotuj-cel.sh 10044
mitmdump --set confdir=$K --listen-host 127.0.0.1 --listen-port 10041 \
  --mode reverse:https://127.0.0.1:10044 --ssl-insecure -s $SKILL_DIR/scripts/awarie.py > mitm.log 2>&1 &
echo $! > mitm.pid
sh $SKILL_DIR/scripts/czekaj-na-port.sh 10041
curl -s -w ' [%{http_code}]' http://127.0.0.1:10041/awaria
kill $(cat mitm.pid) $(cat cel.pid)
# limit: 300
# oczekiwane: symulowana awaria
# oczekiwane: [503]
```

Addon `scripts/awarie.py` odpowiada na `/awaria` kodem 503 z nagłówkiem `Retry-After: 5`, bez kontaktu z celem,
a `/wolno` opóźnia o 2 s. W kliencie sprawdzaj ponawianie z odstępem, limit czasu i komunikat dla użytkownika.

### Przepis 8: maskowanie sekretów w nagraniu

```bash przepis
sh $SKILL_DIR/scripts/nagraj-przeplyw.sh 10045 10046 surowe.flow
mitmdump -nr surowe.flow -s $SKILL_DIR/scripts/maskuj.py -w czyste.flow
echo po-masce=$(mitmdump -nr czyste.flow --set flow_detail=3 | grep -c '"abc"' || true)
# limit: 300
# oczekiwane: po-masce=0
```

Maskuj offline na kopii. Addon maskujący włączony na żywo zmieniłby też odpowiedzi widziane przez klienta.

### Przepis 9: HAR dla przeglądarki lub klienta

```bash przepis-bez-uruchomienia
# powód: zapis HAR następuje przy zamknięciu procesu, więc wynik zależy od sygnału zatrzymania
mitmdump --set confdir=$PWD/konf --listen-host 127.0.0.1 --listen-port 10042 --set hardump=$PWD/sesja.har
```

HAR 1.2 otwiera się w DevTools (karta Network, import). Zamaskuj sekrety przed wysłaniem: najpierw nagranie
`.flow`, potem maskowanie, na końcu `mitmdump -nr czyste.flow --set hardump=sesja.har`.

## 8. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pośrednik dostępny z sieci | brak `--listen-host 127.0.0.1` | zawsze podawaj adres |
| `curl` kod 60 | klient nie ufa CA `mitmdump` | `--cacert .../mitmproxy-ca-cert.pem` |
| klient dostaje 502 | certyfikat celu niezaufany | `ssl_verify_upstream_trusted_ca` |
| `--ssl-insecure` na stałe | maskuje prawdziwe problemy | tylko cele testowe |
| `--map-local` nic nie podmienia | filtr `~u` w miejscu wyrażenia URL | wyrażenie regularne URL |
| `--filter` zgłasza nieznaną flagę | w tej wersji nie istnieje | filtr jako argument pozycyjny |
| atrapa woła prawdziwy serwer | brak polityki dla nienagranych | `--server-replay-extra 404` |
| aplikacja odrzuca CA | przypinanie certyfikatu | nie do obejścia konfiguracją |
| addon nie widzi wiadomości WebSocket | osobny hook | `websocket_message(flow)` |
| port zajęty | pozostały proces | `ss -ltnp`, zatrzymaj po PID |
| sekrety w nagraniu | `.flow` i HAR zawierają nagłówki | maskowanie offline |
| `~/.mitmproxy` niezapisywalny | ograniczenie konta | `--set confdir=KATALOG` |

## 9. Weryfikacja wyniku

1. `mitmdump --version` wypisuje wersję 12.2.3.
2. Port nasłuchu otwarty: `ss -ltn | grep :PORT`.
3. Liczba przepływów w nagraniu: `mitmdump -nr plik --set flow_detail=1 | wc -l`.
4. Kody odpowiedzi zgodne z oczekiwaniem (200, 404 dla nienagranych, 503 dla awarii).
5. Sekrety zamaskowane w każdym nagraniu, które opuszcza zadanie.
6. Brak procesów na portach zadania po zakończeniu pracy.

## 10. Scenariusze zleceń

### Scenariusz A: co aplikacja wysyła do API

1. Uruchom `mitmdump` w trybie odwrotnym albo zwykłym na `127.0.0.1` z `-w nagranie.flow`.
2. Skieruj aplikację na pośrednika i zaufaj CA tylko w procesie klienta.
3. Odczytaj: `mitmdump -nr nagranie.flow --set flow_detail=3`.
4. Zatrzymaj proces, zamaskuj nagranie, usuń je po pracy.

### Scenariusz B: atrapa API do testów offline

1. Nagraj prawdziwy ruch (przepis 2).
2. Uruchom `mitmdump -S nagranie.flow --server-replay-extra 404 --server-replay-reuse`.
3. Skieruj testy na pośrednika. Brakujące nagrania pojawią się jako 404.

### Scenariusz C: odporność klienta na błędy

1. Uruchom odwrotne proxy z `-s scripts/awarie.py`.
2. Sprawdź w kliencie ponawianie z odstępem, limit czasu i komunikat dla użytkownika.

### Scenariusz D: podmiana odpowiedzi bez kodu

1. `--map-local "|regex-url|ścieżka"` dla treści z pliku.
2. `--modify-headers "/~s/Nagłówek/wartość"` dla nagłówka odpowiedzi.

### Scenariusz E: materiał dla klienta

1. Nagraj sesję do `.flow`.
2. Zamaskuj kopię addonem `scripts/maskuj.py`.
3. Wyeksportuj HAR z zamaskowanego nagrania.

## 11. Lista kontrolna

Przed uruchomieniem:

- [ ] `--listen-host 127.0.0.1`,
- [ ] własny `--set confdir=KATALOG`,
- [ ] cel lokalny albo własny,
- [ ] klient zna CA tylko w swoim procesie,
- [ ] polityka dla żądań nienagranych (`--server-replay-extra 404`).

Po pracy:

- [ ] procesy zatrzymane po PID,
- [ ] nagrania zamaskowane lub usunięte,
- [ ] klucz `mitmproxy-ca.pem` nie opuścił zadania,
- [ ] wynik zweryfikowany kodami odpowiedzi.

## 12. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| przepływ (flow) | para żądanie i odpowiedź zapisana przez pośrednika |
| `.flow` | plik nagrania przepływów, format binarny |
| HAR | format zapisu sesji HTTP czytany przez przeglądarki |
| CA | urząd certyfikacji; tu własne CA pośrednika |
| pinning | przypinanie certyfikatu, odrzucanie obcego CA |
| tryb odwrotny | pośrednik udaje serwer docelowy |
| server replay | odtwarzanie nagranych odpowiedzi jako atrapa |
| client replay | ponowne wysłanie nagranych żądań |
| addon | moduł Pythona z hookami `request`, `response` i innymi |
| filtr | wyrażenie `~u`, `~m`, `~c` wybierające przepływy |

## 13. Łączenie z innymi programami

- `curl`, `httpx`: klienci testowi; `jq`: analiza treści JSON z nagrań.
- `zap`: skan podatności tej samej aplikacji lokalnej (`mitmdump` może stać przed nim jako upstream).
- `testssl.sh`: konfiguracja TLS prawdziwego serwera.
- `pytest`, `newman`, `playwright`: testy przeciw atrapie z przepisu 5 zamiast prawdziwego API.
- `mitmproxy`, `mitmweb`: ten sam silnik z interfejsem tekstowym i przeglądarkowym.

## 14. Mapa: cel i opcja

| Cel | Opcja lub polecenie |
|---|---|
| zapisać ruch do analizy | `-w plik.flow` |
| przeczytać zapis bez nasłuchu | `-nr plik.flow --set flow_detail=3` |
| wybrać przepływy z zapisu | filtr pozycyjny na końcu, na przykład `"~m POST"` |
| udawać serwer docelowy | `--mode reverse:https://cel:port` |
| odtworzyć nagrane odpowiedzi | `-S plik.flow --server-replay-extra 404 --server-replay-reuse` |
| ponownie wysłać nagrane żądania | `-C plik.flow` |
| podmienić odpowiedź plikiem | `--map-local "\|regex-url\|ścieżka"` |
| dopisać nagłówek odpowiedzi | `--modify-headers "/~s/Nagłówek/wartość"` |
| dopisać nagłówek żądania | `--modify-headers "/~q/Nagłówek/wartość"` |
| zasymulować błąd lub opóźnienie | `-s scripts/awarie.py` |
| zamaskować sekrety w nagraniu | `-nr surowe.flow -s scripts/maskuj.py -w czyste.flow` |
| zapisać HAR | `--set hardump=plik.har` |
| ograniczyć log | `-q` albo `--set flow_detail=0` |
| zaufać CA celu | `--set ssl_verify_upstream_trusted_ca=cel.crt` |

## 15. Parametry addonów z paczki

Addon `scripts/awarie.py` rejestruje trzy opcje, ustawiane przez `--set`:

| Opcja | Znaczenie | Domyślnie |
|---|---|---|
| `awaria_prefiks` | ścieżki od tego prefiksu dostają 503 z `Retry-After: 5` | `/awaria` |
| `wolno_prefiks` | ścieżki od tego prefiksu są opóźniane | `/wolno` |
| `opoznienie_s` | opóźnienie w sekundach | 2 |

Przykład: `mitmdump -s scripts/awarie.py --set opoznienie_s=5 --set wolno_prefiks=/raport`.

Addon `scripts/maskuj.py` zastępuje maską `***`:

- nagłówki `Authorization`, `Proxy-Authorization`, `Cookie`, `Set-Cookie`, `X-Api-Key`,
- parametry adresu `token`, `access_token`, `api_key`, `apikey`, `password`, `haslo`,
- pola JSON `token*`, `access_token`, `refresh_token`, `haslo`, `password`, `secret*`.

Maskuj zawsze offline na kopii. Po maskowaniu sprawdź nagranie: `mitmdump -nr czyste.flow --set flow_detail=3`.

## 16. Wzorce wywołań

Podgląd na żywo w logu, bez zapisu:

```bash
mitmdump --set confdir=$PWD/konf --listen-host 127.0.0.1 --listen-port 10050 --set flow_detail=2
```

Zapis do pliku z cichym logiem:

```bash
mitmdump --set confdir=$PWD/konf --listen-host 127.0.0.1 --listen-port 10050 -q -w ruch.flow
```

Odwrotne proxy przed lokalną aplikacją z zapisem:

```bash
mitmdump --set confdir=$PWD/konf --listen-host 127.0.0.1 --listen-port 8080 --mode reverse:http://127.0.0.1:3000 -w ruch.flow
```

Atrapa z nagrania, nienagrane żądania jako 404:

```bash
mitmdump --set confdir=$PWD/konf --listen-host 127.0.0.1 --listen-port 10051 -S ruch.flow --server-replay-extra 404 --server-replay-reuse
```

Odczyt tylko żądań POST z zapisu:

```bash
mitmdump -nr ruch.flow --set flow_detail=3 "~m POST"
```

Dwa addony po kolei:

```bash
mitmdump -s scripts/awarie.py -s scripts/maskuj.py --listen-host 127.0.0.1 --listen-port 10052
```

## 17. Pomiary

Sprawdzone 02.10.2026:

| Element | Wynik |
|---|---|
| start `mitmdump` | około 0,9 s |
| odwrotne proxy, HTTP i HTTPS na tym samym porcie | oba 200 |
| odtwarzanie z nagrania | żadne żądanie nie trafiło do prawdziwego celu |
| awaria `/awaria` | 503 z `Retry-After: 5` bez kontaktu z celem |
| opóźnienie `/wolno` | około 2,01 s |
| panel `mitmweb` bez tokenu | 403 |
| HAR | format 1.2, `log.creator.name` równe `mitmproxy` |

## 18. Licencja programu

`mitmdump` jako część mitmproxy: MIT, bez ograniczeń użycia komercyjnego. Wygenerowane CA (`confdir`) to
materiał kluczowy instalacji: nie kopiuj go poza zadanie i nie instaluj jako zaufanego w systemie.

## 19. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/nagraj-przeplyw.sh` | gdy potrzebujesz jednego nagranego przepływu HTTPS do próby (przepisy 2, 3, 5 i 8) |
| `references/addony-i-jezyk-filtrow.md` | gdy trzeba napisać addon, złożyć filtr przepływów albo wyeksportować nagranie do tekstu |
| `references/tryby-i-certyfikaty.md` | gdy klient nie przechodzi przez pośrednika, kończy się błędem certyfikatu albo trzeba wybrać tryb |
| `scripts/przygotuj-cel.sh` | gdy potrzebujesz lokalnego celu HTTPS z certyfikatem samopodpisanym do próby |
| `scripts/cel-https.py` | gdy `przygotuj-cel.sh` ma uruchomić serwer celu (wywołuje go automatycznie) |
| `scripts/czekaj-na-port.sh` | gdy po starcie procesu w tle trzeba poczekać na otwarcie portu |
| `scripts/awarie.py` | gdy klient ma być sprawdzony na błąd 503 i opóźnienie |
| `scripts/maskuj.py` | gdy nagranie ma opuścić zadanie bez sekretów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mitmdump` · danaco-id-0071 · plik `SKILL.md`
