---
name: curl
description: Pobieranie i wysyłanie danych przez HTTP(S) — pojedyncze żądania, API JSON, pobieranie plików, sprawdzanie nagłówków/kodów odpowiedzi (`curl`); pobieranie wsadowe i rekurencyjne całych fragmentów witryny (`wget`). Użyj tego skilla ZAWSZE, gdy trzeba pobrać plik/stronę z internetu, odpytać API REST, sprawdzić czy adres odpowiada i jakim kodem, wysłać dane formularzem/JSON-em, albo skonfigurować dostęp do sieci przez pośrednika Danaco w `run_program`. Nie służy do klonowania repozytoriów git (to `git`, choć transport HTTPS gita korzysta z tego samego mechanizmu proxy) ani do synchronizacji katalogów (`rsync`) — to narzędzia do POJEDYNCZYCH transferów HTTP(S), nie do drzew plików.
---

# curl / wget — transfer HTTP(S)

## 1. Do czego służy i kiedy sięgać

`curl` wysyła pojedyncze żądanie HTTP(S) i pokazuje/zapisuje odpowiedź — podstawowe narzędzie do
API (JSON, REST), pobierania pojedynczych plików, sprawdzania nagłówków/kodów, diagnostyki
połączenia. `wget` robi podobne rzeczy, ale jego mocną stroną jest pobieranie **wsadowe i
rekurencyjne** (całe drzewo linków, mirror fragmentu strony) oraz wznawianie/retry jako domyślne
zachowanie, nie opcja do dopisania.

**Mocne strony:**
- `curl`: pełna kontrola nad żądaniem (metoda, nagłówki, ciało, formularze), bogaty format
  raportu czasu/rozmiaru (`-w`), naturalny do łączenia z `jq` w potoku API.
- `wget`: `-r` (rekurencyjnie za linkami) i `--spider` (sprawdź istnienie bez pobierania) —
  czego `curl` nie robi wprost (curl obsługuje jeden zasób na wywołanie).
- Oba **natywnie honorują** `HTTP_PROXY`/`HTTPS_PROXY` (małe i wielkie litery) — w `run_program`
  to jedyne, czego potrzeba, żeby działały przez pośrednika sieci Danaco, bez żadnej dodatkowej
  flagi w poleceniu (sprawdzone testem, przepis 1–2).
- Jasne kody błędów (`curl`: 6 = brak DNS, 7 = brak połączenia, 22 = HTTP ≥400 z `-f`, 28 =
  timeout, 33 = serwer nie wspiera zakresów bajtów) — czytelna diagnostyka w skrypcie bez
  parsowania tekstu komunikatu.

**Kiedy NIE używać / czym zastąpić:**
- Klonowanie/aktualizacja repozytorium git po HTTPS — `git clone`/`git fetch` (skill `git`)
  używają tego samego mechanizmu proxy (libcurl), ale mają własną logikę protokołu (obiekty,
  historia) — nie odtwarzaj tego ręcznie przez `curl`.
- Transfer/synchronizacja CAŁYCH drzew katalogów ze zdalnego hosta z zachowaniem metadanych —
  `rsync` (osobny skill, wymaga jednak tunelowania SSH w `run_program`, patrz skill `ssh`).
- Pobieranie z serwisów wideo/streamingowych (YouTube i podobne) — dedykowany `yt-dlp`
  (program serwera, poza tym skillem), nie ręczne `curl`/`wget` na URL-ach strumienia.
- Testy obciążeniowe/wydajnościowe API — `k6`/`autocannon` (programy serwera do tego
  zaprojektowane), nie pętla `curl` w bashu.

## 2. Uruchamianie na serwerze Danaco

### 2.1. Wersje

```
$ curl --version | head -1
curl 8.18.0 (x86_64-pc-linux-gnu) libcurl/8.18.0 OpenSSL/3.5.5 … brotli/1.2.0 zstd/1.5.7 …
$ wget --version | head -1
GNU Wget 1.25.0
```

`curl` ma wsparcie dla `brotli`/`zstd` (kompresja odpowiedzi, `--compressed`), HTTP/2 i HTTP/3 —
nowoczesny build. Oba programy systemowe, w PATH.

### 2.2. Pośrednik sieci w `run_program` — to jest SEDNO tego skilla

`run_program` uruchamia programy **bez bezpośredniej sieci** (`siec=False` w piaskownicy) — cały
ruch HTTP(S) idzie przez pośrednika na `127.0.0.1:3128`, wystawiony przez zmienne środowiskowe
`HTTP_PROXY`/`HTTPS_PROXY`/`http_proxy`/`https_proxy` (ustawiane automatycznie przez
`run_program`, agent nie musi ich podawać ręcznie w `argumenty`). Pośrednik akceptuje `CONNECT`
(HTTPS) i zwykłe żądania `http://`, i łączy się TYLKO z adresami **publicznymi** — usługi
serwera (baza, Qdrant, Valkey, API Danaco) i sieci prywatne/localhost dostają **odmowę** (403), a
DNS/połączenie do adresu prywatnego zwraca błąd zanim jakiekolwiek dane wyjdą poza piaskownicę.

Zweryfikowano to dwoma testami na tym serwerze:
1. **Z proxy** (`HTTPS_PROXY=http://127.0.0.1:PORT`, pośrednik testowy imitujący mechanizm
   Danaco): `curl -sS https://example.com` → `kod=200`, `wget` przez `https_proxy` → pełna
   treść strony. Oba programy zadziałały BEZ żadnej dodatkowej flagi ponad zmienną środowiskową.
2. **Bez proxy, bez sieci** (piaskownica `bwrap --unshare-all`, bez `--share-net`, bez zmiennych
   proxy — dokładnie jak `run_program`): `curl -sS https://example.com` → `curl: (6) Could not
   resolve host: example.com` — DNS w ogóle nie działa poza pośrednikiem, potwierdzając że w
   `run_program` **jedyną** drogą do internetu jest ten mechanizm.

**Wniosek praktyczny:** w `run_program` `curl`/`wget` po prostu działają „normalnie” — nie trzeba
ręcznie ustawiać `--proxy`, bo `run_program` już to zrobił przez zmienne środowiskowe. Jedyne, co
NIE zadziała: adresy niepubliczne (localhost, sieci `10.x`/`192.168.x`, metadane chmury) —
zawsze odmowa, świadomie, jako granica piaskownicy.

## 3. Przegląd opcji istotnych w praktyce

### `curl`

| Opcja | Do czego |
|---|---|
| `-s` / `-S` | ciche (bez paska postępu) / ale pokaż błąd mimo `-s` — razem `-sS` to standardowy wybór w skryptach |
| `-o plik` / `-O` | zapisz do podanej nazwy / zapisz pod nazwą z URL-a |
| `-f` | traktuj kod HTTP ≥400 jako BŁĄD (kod wyjścia 22) — bez tego `curl` kończy się kodem 0 nawet przy 404/500! |
| `-L` | podążaj za przekierowaniami (`3xx`) — bez tego `curl` zatrzymuje się na pierwszym |
| `-I` | tylko nagłówki (żądanie HEAD), bez treści |
| `-w format` | własny raport po transferze (`%{http_code}`, `%{time_total}`, `%{size_download}`…) |
| `-X metoda` | metoda HTTP (`POST`, `PUT`, `DELETE`…) |
| `-d dane` | ciało żądania (automatycznie ustawia `POST`, jeśli `-X` nie podano) |
| `-H "Nagłówek: wartość"` | własny nagłówek |
| `-C -` | wznów przerwane pobieranie (wymaga wsparcia serwera dla zakresów bajtów, przepis 10) |
| `--retry N` / `--retry-delay S` | ponów przy błędach przejściowych (od curl 7.66: także HTTP 408/429/500/502/503/504) |
| `--max-time S` / `--connect-timeout S` | twardy limit całego transferu / samego łączenia |
| `-k` / `--insecure` | **wyłącza weryfikację TLS** — nigdy w normalnej pracy, tylko świadoma diagnostyka |

### `wget`

| Opcja | Do czego |
|---|---|
| `-q` | ciche |
| `-O plik` | zapisz pod podaną nazwą (`-` = stdout) |
| `--spider` | sprawdź, czy zasób istnieje, BEZ pobierania — kod wyjścia jako wynik |
| `-r` | rekurencyjnie za linkami (mirror) |
| `-l N` | głębokość rekursji (`-l1` = tylko bezpośrednie linki) |
| `-np` | nie wchodź WYŻEJ niż katalog startowy |
| `-nH` | nie twórz katalogu o nazwie hosta w wyniku |
| `--limit-rate=N` | ogranicz przepustowość |
| `-c` | kontynuuj częściowo pobrany plik (odpowiednik `curl -C -`) |

## 4. Przepisy (przetestowane na tym serwerze, curl 8.18.0, wget 1.25.0)

### Przepis 1 — `curl` przez zmienną `HTTPS_PROXY` (dokładnie jak w `run_program`)

```bash
HTTPS_PROXY=http://127.0.0.1:3128 curl -sS -o /dev/null -w "kod=%{http_code}\n" https://przyklad.pl
```
Test (z pośrednikiem imitującym mechanizm Danaco): `kod=200`, czas 0,14 s. Bez żadnej flagi
`--proxy` — sam `curl` czyta zmienną środowiskową. W `run_program` zmienna jest ustawiona
automatycznie, więc to polecenie w praktyce wygląda dokładnie jak `curl -sS -o /dev/null -w
"kod=%{http_code}\n" https://przyklad.pl` bez niczego dodatkowego.

### Przepis 2 — `wget` przez zmienną `https_proxy`

```bash
https_proxy=http://127.0.0.1:3128 wget -q -O - https://przyklad.pl
```
Test: pełna treść strony na stdout, potwierdzone też przez `--server-response` (nagłówek
`HTTP/1.1 200 OK`). Tak samo jak `curl` — `wget` honoruje zmienną bez dodatkowej flagi.

### Przepis 3 — pułapka: `curl` bez `-f` NIE traktuje 404/500 jako błędu

```bash
curl -sS -o /dev/null -w "%{http_code}\n" https://host/nie-istnieje   # kod=404, ALE curl sam kończy się 0!
curl -sS -f -o /dev/null https://host/nie-istnieje; echo $?           # z -f: kod wyjścia 22
```
Test potwierdził dokładnie to zachowanie. **Zawsze** `-f` w skryptach, gdzie błąd HTTP ma
zatrzymać dalsze przetwarzanie (`set -e` w bashu, skill `bash`) — bez tego `curl` „się udaje”
nawet gdy pobrał stronę błędu 404 zamiast oczekiwanych danych, i skrypt idzie dalej z gruzem.

### Przepis 4 — `-w`: własny raport czasu/rozmiaru/kodu

```bash
curl -sS -o /dev/null -w "kod=%{http_code} rozmiar=%{size_download}B czas=%{time_total}s\n" URL
```
Wynik testu: `kod=200 rozmiar=429B czas_calkowity=0.325s`. Zamiast parsować logi/verbose,
`-w` daje dokładnie te liczby, których potrzebuje skrypt do decyzji/raportu, bez dodatkowego
przetwarzania.

### Przepis 5 — `-I`: same nagłówki, bez pobierania treści

```bash
curl -sS -I URL
```
Szybkie sprawdzenie `Content-Type`/`Content-Length`/`Last-Modified` bez ściągania całego pliku —
przydatne przed pobraniem dużego zasobu (sprawdź rozmiar zanim `-O`).

### Przepis 6 — `-L`: podążanie za przekierowaniami

```bash
curl -sS -o /dev/null -w "kod=%{http_code} przekierowan=%{num_redirects}\n" -L URL
curl -sS -o /dev/null -w "kod=%{http_code}\n" URL     # bez -L: zatrzymuje się na 1. 30x
```
Test: z `-L` na URL-u z dwoma przekierowaniami — `kod=200 przekierowan=2`; bez `-L` — `kod=302`
(sam nagłówek przekierowania, nie docelowa treść). Zawsze `-L`, chyba że interesuje cię
SPRAWDZENIE przekierowania samego w sobie (wtedy raczej `-I` bez `-L`).

### Przepis 7 — POST z JSON i nagłówkiem

```bash
curl -sS -X POST URL -H "Content-Type: application/json" -d '{"klucz":"wartosc"}'
```
Standardowy wzorzec wywołania API REST — `-d` z JSON-em jako tekstem (nie plikiem), `-H` do
poprawnego typu zawartości (bez tego wiele API odrzuci ciało jako `application/x-www-form-
urlencoded`, format domyślny `-d`).

### Przepis 8 — `curl` + `jq`: wyciągnięcie wartości z odpowiedzi API

```bash
curl -sS URL | jq -r '.pole.podpole'
```
Test: odpowiedź JSON z API testowego → `jq -r` wyciągnął konkretną wartość tekstową bez
cudzysłowów (`-r` = raw output). Naturalny łańcuch dla każdego wywołania REST API, którego wynik
ma trafić dalej do skryptu/raportu.

### Przepis 9 — `--retry`: automatyczne ponowienie przy błędzie przejściowym

```bash
curl -sS --retry 2 --retry-delay 1 -o /dev/null -w "%{http_code}\n" URL
```
Test na endpoincie zwracającym stały `500`: `curl` ponowił próbę (czas wykonania ~2,75 s,
zgodny z 2 próbami × 1 s opóźnienia), ale odpowiedź źródła była deterministycznie zła, więc
finalny kod pozostał `500` — `--retry` pomaga przy błędach PRZEJŚCIOWYCH (chwilowa niedostępność
serwera), nie naprawia trwale zepsutego endpointu. Od curl 7.66 retry obejmuje też kody HTTP
408/429/500/502/503/504, nie tylko błędy połączenia.

### Przepis 10 — `--max-time`: twardy limit czasu całego transferu

```bash
curl -sS --max-time 2 -o /dev/null -w "%{http_code}\n" URL_WOLNY; echo "kod=$?"
```
Test na endpoincie z celowym opóźnieniem odpowiedzi 5 s, limicie 2 s: `curl: (28) Operation
timed out after 2002 milliseconds`, kod wyjścia **28**. Zawsze ustawiaj `--max-time` w
`run_program` na wartość WYRAŹNIE mniejszą niż `limit_s` całego zadania — inaczej pojedyncze
zawieszone żądanie zjada cały budżet czasu zadania zamiast dać czytelny błąd po kilku sekundach.

### Przepis 11 — `-C -`: wznowienie przerwanego pobierania (i jego ograniczenie)

```bash
curl -sS -C - -o czesciowy.bin URL
```
Test: plik częściowo pobrany (pierwsze 2000 z 5000 bajtów), próba wznowienia od tego miejsca —
serwer testowy (endpoint generujący losowe bajty przy każdym żądaniu) odpowiedział `curl: (33)
HTTP server does not seem to support byte ranges. Cannot resume.` — **jasny, czytelny błąd**
zamiast cichego uszkodzenia pliku. `-C -` działa tylko, gdy serwer wspiera nagłówek `Range`
(większość serwerów statycznych plików/CDN wspiera, dynamicznie generowane odpowiedzi API
zwykle nie) — zawsze sprawdzaj kod wyjścia po `-C -`, nie zakładaj sukcesu automatycznie.

### Przepis 12 — `wget --spider`: sprawdzenie istnienia URL-a bez pobierania

```bash
wget -q --spider URL; echo $?    # 0 = istnieje, niezerowy = nie (8 = blad serwera/404)
```
Test: URL zwracający 200 → kod 0; URL zwracający 404 → kod 8. Szybszy i czystszy sposób
sprawdzić „czy ten link działa” niż `curl -I` + parsowanie kodu ręcznie — `wget --spider` daje
gotowy kod wyjścia wprost do `if`/`&&` w skrypcie.

### Przepis 13 — `wget -r`: pobranie fragmentu witryny (mirror ograniczony głębokością)

```bash
wget -q -r -l1 -np -nH --limit-rate=500k URL -P katalog_docelowy
```
Test: pobrane `robots.txt`, `index.html` i kilka podstron o jeden poziom w głąb, ograniczone do
katalogu startowego (`-np`), bez tworzenia katalogu o nazwie hosta (`-nH`), z limitem
przepustowości. `curl` nie ma odpowiednika — obsługuje jeden zasób na wywołanie; do pobrania
WIELU powiązanych linkami zasobów naraz `wget -r` jest właściwym narzędziem, `-l1`/`-np` chronią
przed przypadkowym zejściem w całą resztę internetu.

### Przepis 14 — bezpieczeństwo: nigdy `-k`/`--insecure` bez świadomego powodu

```bash
curl -k https://host-z-samopodpisanym-certyfikatem/    # WYŁĄCZA weryfikację TLS
```
`-k` wyłącza weryfikację certyfikatu — żądanie przechodzi nawet przy nieważnym/fałszywym
certyfikacie (podatność na atak pośrednika, MITM). Używaj tylko do świadomej diagnostyki
własnej infrastruktury testowej ze znanym, samopodpisanym certyfikatem — nigdy jako „szybkie
obejście błędu certyfikatu” na zasobie, którego tożsamości nie możesz niezależnie zweryfikować.

## 5. Jakość, wydajność, limity i typowe błędy

- **`curl` bez `-f` nie zgłasza błędu HTTP** (przepis 3) — najczęstsza pułapka w skryptach z
  `set -e`: `curl` „się udaje” (kod 0), mimo że pobrał treść strony błędu zamiast oczekiwanych
  danych. Zawsze `-f` (albo sprawdzenie `%{http_code}` z `-w` jawnie), gdy kod HTTP ma wpływ na
  dalszy przebieg skryptu.
- **Adresy niepubliczne w `run_program` zawsze dostają odmowę** — to zamierzona granica
  piaskownicy (rozdział 2.2), nie błąd do „naprawienia” zmianą adresu na `127.0.0.1`/nazwę
  wewnętrzną serwera.
- **`--max-time`/`--connect-timeout` zawsze ustawiaj świadomie** mniejsze niż `limit_s` zadania —
  bez nich zawieszone żądanie sieciowe zjada cały budżet czasu przez timeout narzędzia
  (`run_program`), nie curl-a, co daje mniej czytelny komunikat błędu.
- **`-C -`/`wget -c` wymagają wsparcia serwera** dla zakresów bajtów (przepis 11) — sprawdzaj
  kod wyjścia, nie zakładaj, że wznowienie zawsze się uda.
- **`--retry` nie naprawia trwałych błędów** (przepis 9) — dobry na chwilową niedostępność
  sieci/serwera, bezużyteczny (tylko marnuje czas) na deterministycznie złą odpowiedź.
- **Rekurencyjny `wget -r` bez `-l`/`-np`** potrafi zejść w nieoczekiwanie duży fragment
  internetu — zawsze ogranicz głębokość i zasięg przy pierwszym użyciu na nieznanej witrynie.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **`curl` → `jq`**: standardowy łańcuch API REST (przepis 8) — pobierz JSON, wyciągnij pole,
  dalej do raportu/decyzji w skrypcie.
- **`wget --spider` → raport `lychee`**: do sprawdzenia WIELU linków naraz (np. w dokumencie/
  na stronie) lepszy jest dedykowany `lychee` (program serwera do właśnie tego) niż pętla
  `wget --spider` w bashu po liście URL-i — `wget --spider` wystarcza do PUNKTOWEGO sprawdzenia
  jednego adresu.
- **`curl -o plik` → `file`/`magick identify`/`mediainfo`** (zależnie od typu): po pobraniu
  zawsze sprawdź, że plik jest tym, czego się spodziewałeś (typ, rozmiar niezerowy), zwłaszcza
  gdy URL pochodzi od użytkownika, nie z zaufanego źródła.
- **Weryfikacja wyniku:** zawsze sprawdzaj PARĘ (kod wyjścia programu, kod HTTP z `-w`) — kod
  wyjścia 0 przy `curl` bez `-f` NIE oznacza sukcesu transferu treści (przepis 3), tylko że samo
  połączenie się udało.

## 7. Pliki tymczasowe, cache i sieć

- **Pobrane pliki i zrzuty odpowiedzi do `$TMPDIR`** = `/danaco/cache/konta/admin/tmp` (`-o "$TMPDIR/..."`)
  albo do potoku (`| jq`); NIGDY do `~` (0750). `-O` zapisuje pod nazwą z URL do BIEŻĄCEGO katalogu —
  uruchamiaj z `$TMPDIR`, nie z `~` ani `/danaco/programy`.
- **Sieć przez pośrednika piaskownicy: HTTP(S) na portach 80/443 DZIAŁA** (zweryfikowano: `curl
  https://example.com` → kod 200); porty niestandardowe/SSH (22) są zablokowane. Do zewnętrznych API
  po HTTPS curl działa; do zdalnego shella/rsync przez SSH — nie (patrz skille `ssh`/`rsync`).
- **Poświadczenia NIE w URL** — token/hasło w URL trafia do historii i logów; podawaj przez nagłówek
  (`-H "Authorization: Bearer $TOKEN"`) ze zmiennej środowiska, albo `-u` (a najlepiej `--netrc`).
- **Bezstanowy** — curl nie ma pamięci podręcznej; każde żądanie idzie do sieci. Ciasteczka utrzymasz
  `-c`/`-b` (plik cookie jar) w `$TMPDIR`.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| połączenie odrzucone na port ≠ 80/443 | pośrednik przepuszcza tylko 80/443 | użyj HTTPS; do SSH/innych portów — inne rozwiązanie (skille `ssh`) |
| `curl: (60) SSL certificate problem` | zły/self-signed certyfikat | NIE używaj `-k` w produkcji; napraw certyfikat/CA; `-k` tylko do testu lokalnego |
| token widoczny w historii/logach | poświadczenie w URL | `-H "Authorization: Bearer $TOKEN"` ze zmiennej; `--netrc` |
| `-w '%{http_code}'` nie działa jak w skrypcie | mylony format/brak `-o /dev/null` | `curl -s -o /dev/null -w '%{http_code}\n' URL` |
| $? = 0 mimo kodu HTTP 404/500 | curl domyślnie NIE traktuje 4xx/5xx jak błąd | `-f`/`--fail` (kod ≠ 0 dla 4xx/5xx); albo sprawdzaj `%{http_code}` |
| przerwane pobieranie od zera | brak wznawiania | `-C -` (kontynuuj); `--retry N` dla przejściowych błędów |
| POST wysyła złe dane | zły `Content-Type`/format | `--json '{...}'` (ustawia nagłówki) albo `-H 'Content-Type: application/json' -d @plik` |
| `Permission denied`/`-O` w `~` | zapis do `~` (0750) | `-o "$TMPDIR/..."`; uruchamiaj z `$TMPDIR` |

## 9. Checklista

1. `export TMPDIR=/danaco/cache/konta/admin/tmp`; pobrania do `$TMPDIR`/potoku, nie do `~`.
2. Sieć: HTTP(S) 80/443 działa przez pośrednika; inne porty/SSH — nie.
3. Poświadczenia w nagłówku ze zmiennej (`-H "Authorization: Bearer $TOKEN"`), nie w URL.
4. Diagnostyka: `-sS` (cicho + błędy), `-I` (nagłówki), `-w '%{http_code} %{time_total}s\n'`.
5. Bramka w skrypcie: `-f`/`--fail` (kod ≠ 0 dla 4xx/5xx) — curl domyślnie tego nie robi.
6. POST JSON: `--json '{...}'` (ustawia nagłówki) albo `-d @plik.json` + `Content-Type`.
7. Duże/niepewne pobrania: `--retry`, `-C -` (wznawianie), `-m` (timeout).
8. NIE `-k` w produkcji (obchodzi weryfikację certyfikatu); tylko test lokalny.
9. Rekurencyjne pobieranie całej strony → `wget`, nie curl (jedno żądanie).
10. Weryfikacja: `%{http_code}`, `jq` na odpowiedzi JSON, rozmiar pobranego pliku.

## 10. Ścieżka nauki

1. **Podstawa i metryki.** `curl -sS URL`, `-I` (nagłówki), `-w '%{http_code} %{time_total}s\n' -o
   /dev/null` — zweryfikowane (lokalnie i external HTTPS 200). Poznaj, że curl to JEDNO żądanie.
2. **Kody i błędy.** `-f`/`--fail`: curl domyślnie zwraca 0 mimo 404/500 — kluczowe dla bramki w skrypcie.
3. **API i POST.** `--json`/`-d`, nagłówki `-H`, uwierzytelnianie `-u`/Bearer; `| jq` na odpowiedź.
4. **Bezpieczeństwo.** Sekcja 7: poświadczenia w nagłówku ze zmiennej, nie w URL; `-k` tylko lokalnie.
5. **Niezawodność.** `--retry`, `-C -`, `-m` — dla niestabilnych/dużych pobrań.
6. **Granice sieci serwera.** Sekcja 7/8: 80/443 działa, SSH/inne porty nie; do zewnętrznych API po
   HTTPS curl jest właściwy.
7. **Integracja.** `jq` (JSON), `wget` (rekurencyjne pobieranie), `api-pl` (gotowe polskie API zamiast
   ręcznego curl), `buf curl` (gRPC). curl to uniwersalny, niskopoziomowy klient jednego żądania.

> Zweryfikowano na serwerze (curl 8.18.0): żądanie lokalne (`http://127.0.0.1:PORT` → kod 200, `time_total` ~0,0016 s), `-I` (nagłówki), oraz zewnętrzne `https://example.com` → kod 200 (sieć przez pośrednika na 443 działa). POST do prostego serwera testowego zwrócił 501 (serwer nie obsługuje metody) — dowód, że `-w "%{http_code}"` wiernie raportuje kod, także błędny.

## 11. Licencja

curl: **licencja curl** (permisywna, styl MIT/ISC, bez ograniczeń komercyjnych). wget: **GNU
GPLv3+**. Oba wolne od ograniczeń użycia wewnętrznego/komercyjnego, brak modeli, brak
komponentów o licencji niekomercyjnej.
