---
name: goaccess
description: "goaccess: analizator dzienników dostępu serwerów WWW (GoAccess 1.12, zbudowany ze źródeł, bez GeoIP i TLS) tworzący raporty HTML, JSON i CSV z dzienników Caddy w formacie JSON (--log-format=CADDY) oraz COMBINED: ruch według dni, adresów, kodów odpowiedzi, błędów 404, klientów, przeglądarek i robotów, z filtrem okna dat, wykluczaniem robotów (--ignore-crawlers) i anonimizacją adresów IP. Sięgaj po ten skill przy zleceniach: raport ruchu witryny z dziennika Caddy, ile było żądań i błędów 5xx wczoraj, które adresy dają 404, kto skanuje serwer, ile ruchu to roboty, wolne odpowiedzi według adresu, raport HTML dla Właściciela. Dzienniki zawierają adresy IP (dane osobowe) — raporty są poufne; na danaco-server programu nie ma, dziennik czyta się przez SSH."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program goaccess (GoAccess): MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie goaccess (bez roota; dzienniki Caddy czyta się przez sudo cat); danaco-server: brak programu, dziennik przesyła się przez ssh na wejście goaccess; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1218
  program: goaccess
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "1.12"
---

# goaccess — raporty z dzienników dostępu WWW

Polecenie `goaccess` czyta dziennik dostępu serwera WWW i liczy z niego statystyki: żądania i
odwiedzających według dni, najczęstsze adresy, błędy 404, kody odpowiedzi, adresy klientów, przeglądarki,
systemy, roboty, hosty wirtualne, rodzaje treści i wersje TLS. Wynik zapisuje jako samodzielną stronę
HTML, JSON albo CSV. Asystent diagnostyki używa go do pytań: co działo się na witrynie, ile było błędów,
kto skanuje serwer i które adresy są wolne.

Najważniejsza wiedza: na serwerach Danaco bramą WWW jest Caddy, który pisze dzienniki dostępu w formacie
JSON — do nich służy `--log-format=CADDY`. Wbudowany format CADDY w wersji 1.12 obcina ułamki sekund pola
`duration`, więc czas obsługi wychodzi 0; poprawny czas daje skrypt paczki `scripts/raport-caddy.sh`.
W sesji agenta zawsze podawaj `-o` (plik albo `json`/`csv` na wyjście) i `--no-progress`: bez `-o`
program wypisuje na wyjście cały raport HTML (prawie 2 MB), a `-o -` nie wypisuje nic.
Dzienniki zawierają adresy IP, czyli dane osobowe: raporty są poufne i nie opuszczają serwera bez
polecenia Właściciela.

Ten plik jest rdzeniem paczki: mówi, kiedy użyć `goaccess`, jak go uruchamiać, gdzie leżą dzienniki,
jakie są pułapki i gdzie są szczegóły. Pliki tematyczne, skrypty i próbne dzienniki są wymienione w
sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `goaccess`

- Raport ruchu witryny z dziennika Caddy albo serwera w formacie COMBINED.
- Liczba żądań, błędów 4xx i 5xx w zadanym oknie dat.
- Lista adresów kończących się 404 (często ślady skanerów: `/wp-login.php`, `/.env`, `/.git/config`).
- Najaktywniejsze adresy klientów i udział robotów (`Crawlers`).
- Średni i maksymalny czas obsługi według adresu (z dziennika Caddy przez skrypt paczki).
- Raport HTML do przekazania Właścicielowi, JSON do dalszej analizy, CSV do arkusza.

## 2. Kiedy inny program zamiast `goaccess`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Pojedyncze żądania, konkretne pola JSON | `jq`, `python3` | `goaccess` agreguje, nie pokazuje wierszy |
| Dziennik systemowy, dziennik usługi | `journalctl` | to nie są dzienniki dostępu WWW |
| Blokady zapory i skany portów | `ufw`, `journalctl -k` | `goaccess` widzi tylko ruch, który dotarł do Caddy |
| Zablokowane adresy SSH | `fail2ban-client` (danaco-server) | osobny mechanizm |
| Dziennik kontenera | `docker logs` | format aplikacji, nie dostępu |
| Raport na żywo w przeglądarce | nie stosować | `--real-time-html` otwiera port i działa bez końca |

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość (sprawdzone 09.10.2026) |
|---|---|
| Polecenie | `goaccess`, plik `/danaco-nexus/danaco-programs/bin/goaccess` |
| Instalacja | `/danaco-nexus/danaco-programs/devops/goaccess` (`bin/`, `etc/goaccess/`, `share/man/`, `LICENSE`, `WERSJA`) |
| Wersja | GoAccess 1.12, zbudowany z `--enable-utf8 --with-getline --disable-nls` (bez GeoIP, bez TLS, bez zlib) |
| Konfiguracja globalna | `/danaco-nexus/danaco-programs/devops/goaccess/etc/goaccess/goaccess.conf` (`goaccess --dcf`) |
| Ustawienia z konfiguracji | `ignore-panel REFERRERS`, `real-os true`, lista rozszerzeń statycznych |
| Podręcznik | `man -M /danaco-nexus/danaco-programs/devops/goaccess/share/man goaccess` |
| Uprawnienia | program działa bez roota; root potrzebny tylko do odczytu dzienników Caddy na danaco-nexus |
| Dział katalogu | devops |
| danaco-server | brak programu; dziennik przesyła się przez `ssh` na wejście `goaccess -` na danaco-nexus |

Raporty zapisuj w katalogu projektu albo w `$TMPDIR`. Katalog domowy konta jest zamknięty do zapisu, a
`/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 4. Gdzie leżą dzienniki Caddy

| Host | Dzienniki dostępu | Prawa | Odczyt |
|---|---|---|---|
| danaco-nexus | `/danaco-nexus/danaco-services/logs/danaco-nexus-1.0/<produkt>/<środowisko>/caddy/<witryna>.access.log` | `caddy:caddy` 0600 | `sudo cat` |
| danaco-server | `/danaco-server/danaco-services/logs/<projekt>/<środowisko>/caddy/<witryna>.access.log` | `caddy:caddy` 0640 lub 0600 | 0640 bez sudo (admin w grupie `caddy`), 0600 przez `sudo` |

Ścieżki ustala konfiguracja Caddy: `/etc/caddy/Caddyfile` i `/etc/caddy/witryny/*.caddy` (dyrektywa
`log { output file … }` w bloku witryny). Plik `caddy.log` w `…/logs/caddy/` to dziennik pracy samego
Caddy (start, certyfikaty, błędy), nie dziennik dostępu. Katalog `/etc/danaco/caddy` na danaco-nexus
zawiera tylko sekrety bramy, nie dzienniki. Pełna lista i obsługa rotacji:
`references/dzienniki-caddy.md`.

## 5. Szybki start

```bash
goaccess $SKILL_DIR/assets/caddy-proba.log --log-format=CADDY --no-progress -o raport.html
goaccess $SKILL_DIR/assets/caddy-proba.log --log-format=CADDY --no-progress -o json | python3 -I $SKILL_DIR/scripts/podsumuj-raport.py -
bash $SKILL_DIR/scripts/raport-caddy.sh $SKILL_DIR/assets/caddy-proba.log raport.json --od 2026-10-02 --do 2026-10-02
sudo cat /danaco-nexus/danaco-services/logs/danaco-nexus-1.0/nexus-home/produkcja/caddy/danaco-nexus.access.log | goaccess - --log-format=CADDY --no-progress -o json
```

Pierwsze polecenie tworzy raport HTML z próbnego dziennika, drugie wypisuje podsumowanie tekstowe, trzecie
liczy raport z jednego dnia z poprawnym czasem obsługi, czwarte czyta prawdziwy dziennik przez `sudo cat`
(program `goaccess` działa wtedy bez roota).

## 6. Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `--log-format=CADDY` | dziennik Caddy JSON (`ts`, `request.client_ip`, `request.host`, `request.uri`, `status`, `size`, `duration`) |
| `--log-format=COMBINED` | NCSA combined (Apache, nginx, Caddy w formacie tekstowym) |
| `-o raport.html` / `.json` / `.csv` | zapis raportu do pliku; typ po rozszerzeniu |
| `-o json`, `-o csv` | raport na standardowe wyjście |
| `--no-progress` | bez licznika postępu — obowiązkowe w sesji agenta |
| `-` (zamiast pliku) | dziennik ze standardowego wejścia (potok z `sudo cat`, `gzip -dc`, `ssh`) |
| `--ignore-crawlers` | pomija roboty rozpoznane po nagłówku User-Agent |
| `--crawlers-only` | tylko roboty |
| `-e ADRES`, `--exclude-ip=ADRES` | wyklucza adres albo zakres (`192.0.2.1-192.0.2.50`) |
| `--anonymize-ip` | zeruje ostatni oktet (IPv4) w raporcie; `--anonymize-level` 1–3 |
| `--keep-last=N` | zachowuje dane z ostatnich N dni (w panelach) |
| `--date-spec=hr` | panel odwiedzających według godzin zamiast dni |
| `--json-pretty-print` | czytelny JSON |
| `--html-report-title=TYTUŁ` | tytuł raportu HTML |
| `--invalid-requests=PLIK` | zapis wierszy, których nie udało się odczytać |
| `-j N`, `--jobs=N` | wątki parsowania (1–6) dla dużych dzienników |
| `--no-global-config` | bez pliku konfiguracji instalacji (wraca panel REFERRERS) |
| `--dcf` | ścieżka domyślnej konfiguracji |

Pełny opis opcji, paneli i formatów: `references/opcje-i-formaty.md`.

## 7. Zmierzone zachowania

| Sytuacja | Wynik |
|---|---|
| `goaccess plik` bez `--log-format` | `No time format was found on your conf file.`, kod 1 |
| dziennik Caddy z `--log-format=COMBINED` | `Format Errors - Verify your log/date/time format`, kod 1 |
| `-o -` bez terminala | brak wyjścia, kod 0 — nie używać |
| bez `-o`, wyjście do pliku lub potoku | raport HTML na standardowe wyjście, kod 0 |
| plik `.gz` podany wprost | `Token for '%h' specifier is NULL` — brak obsługi zlib; czytaj przez `gzip -dc plik.gz \| goaccess -` |
| wiersze zaczynające się od `#` | pomijane, nie liczą się jako błędne |
| format CADDY, pole `duration` 0,85 s | `avgts` 0 (ułamek obcięty); skrypt `raport-caddy.sh` daje 850000 µs |
| `--ignore-crawlers` na próbnym dzienniku | 30 żądań, 25 poprawnych (5 Googlebot i bingbot pominięte) |
| klient `curl/8.5.0` | nie jest robotem; trafia do „Others” |
| raport HTML z 30 wierszy | ok. 1,9 MB (style i skrypty w pliku) |
| daty w raporcie | nazwy miesięcy według `LC_TIME` (`01/paź/2026` przy `pl_PL.UTF-8`) |
| prawdziwy dziennik 5138 wierszy | 0,11 s, 0 błędnych wierszy |

## 8. Pułapki

1. **Bez `-o`** i bez terminala `goaccess` wypisuje na wyjście cały raport HTML; w terminalu otwiera
   interfejs interaktywny, który zawiesza sesję agenta. Zawsze `-o PLIK` albo `-o json` i `--no-progress`.
2. **Czas obsługi z formatu CADDY jest zerowy** dla odpowiedzi krótszych niż sekunda. Do analizy
   wolnych adresów używaj `scripts/raport-caddy.sh` (format z `%D` i przeliczeniem na mikrosekundy).
3. **Nie ma filtra okna dat w programie.** `--keep-last` ogranicza panele, ale `total_requests` liczy cały
   plik. Okno dat wycina `scripts/filtr-dziennika.py` przed `goaccess`.
4. **Dzienniki na danaco-nexus mają prawa 0600 `caddy`.** Nie uruchamiaj `goaccess` przez `sudo`; czytaj
   plik `sudo cat` i podawaj na wejście (`-`).
5. **Pliki po rotacji** (`*.access-przed-….log`, `*.log.gz`) są osobne; pełny okres wymaga połączenia
   (`cat` i `gzip -dc` w jednym potoku).
6. **Panel REFERRERS jest wyłączony w konfiguracji globalnej.** `--enable-panel=REFERRERS` albo
   `--no-global-config`, gdy potrzebne są strony odsyłające.
7. **Adresy IP to dane osobowe.** Raport do przekazania dalej: `--anonymize-ip`; raporty w katalogu
   projektu, nie w miejscach publicznych; po zakończeniu usuń przez `rm` (kosz).
8. **`--real-time-html` i `--daemonize`** otwierają port WebSocket i działają bez końca — nie w sesji
   agenta.
9. **`--persist` i `--db-path`** zapisują bazę na dysku (domyślnie `/tmp`); bez potrzeby nie używać.

## 9. Skrypty paczki

| Skrypt | Argumenty | Działanie |
|---|---|---|
| `scripts/filtr-dziennika.py` | `caddy\|combined [PLIK] [--od D] [--do D] [--host H] [--czas-us]` | wycina okno dat (UTC) i host; dla Caddy opcjonalnie zamienia `duration` na mikrosekundy; liczniki na stderr |
| `scripts/raport-caddy.sh` | `WEJŚCIE WYNIK [--od D] [--do D] [--host H] [-- opcje goaccess]` | raport z dziennika Caddy (plik, `.gz` albo `-`) z poprawnym czasem obsługi |
| `scripts/podsumuj-raport.py` | `[RAPORT.json\|-] [--ile N] [--bez-adresow]` | podsumowanie tekstowe raportu JSON: okres, liczby, kody, adresy, 404, klienci, przeglądarki, dni |

## 10. Przepisy

Przepisy działają na próbnych dziennikach z `assets/` (dane sztuczne, adresy z zakresów
dokumentacyjnych). Zmienna `SKILL_DIR` wskazuje katalog tej paczki.

### Przepis 1: wersja programu

```bash przepis
goaccess --version | head -n 1
# oczekiwane: GoAccess - 1.12
```

### Przepis 2: plik konfiguracji globalnej

```bash przepis
goaccess --dcf
# oczekiwane: /danaco-nexus/danaco-programs/devops/goaccess/etc/goaccess/goaccess.conf
```

### Przepis 3: dziennik Caddy JSON, podsumowanie tekstowe

```bash przepis
goaccess $SKILL_DIR/assets/caddy-proba.log --log-format=CADDY --no-progress -o json \
  | python3 -I $SKILL_DIR/scripts/podsumuj-raport.py - --ile 3
# oczekiwane: żądania: 30, poprawne: 30, błędne wiersze: 0
# oczekiwane: 5xx Server Errors
```

### Przepis 4: dziennik COMBINED

```bash przepis
goaccess $SKILL_DIR/assets/combined-proba.log --log-format=COMBINED --no-progress -o json \
  | python3 -I $SKILL_DIR/scripts/podsumuj-raport.py - --ile 2 --bez-adresow
# oczekiwane: żądania: 30
# oczekiwane: /wp-login.php
```

### Przepis 5: raport HTML do pliku

```bash przepis
goaccess $SKILL_DIR/assets/caddy-proba.log --log-format=CADDY --no-progress \
  --html-report-title="Ruch witryny próbnej" -o raport.html
grep -q 'Ruch witryny próbnej' raport.html && echo "raport html gotowy: $(wc -c < raport.html) bajtów"
# oczekiwane: raport html gotowy:
```

### Przepis 6: ruch bez robotów

```bash przepis
goaccess $SKILL_DIR/assets/caddy-proba.log --log-format=CADDY --no-progress --ignore-crawlers -o json \
  | python3 -I $SKILL_DIR/scripts/podsumuj-raport.py - --ile 1
# oczekiwane: poprawne: 25
```

### Przepis 7: tylko roboty

```bash przepis
goaccess $SKILL_DIR/assets/combined-proba.log --log-format=COMBINED --no-progress --crawlers-only -o json \
  | python3 -I -c 'import json,sys; print("żądań robotów:", json.load(sys.stdin)["general"]["valid_requests"])'
# oczekiwane: żądań robotów: 5
```

### Przepis 8: jeden dzień z dziennika Caddy

```bash przepis
python3 -I $SKILL_DIR/scripts/filtr-dziennika.py caddy $SKILL_DIR/assets/caddy-proba.log --od 2026-10-03 --do 2026-10-03 \
  | goaccess - --log-format=CADDY --no-progress -o json \
  | python3 -I $SKILL_DIR/scripts/podsumuj-raport.py - --ile 1
# oczekiwane: filtr: przyjęte 10, pominięte 20
# oczekiwane: żądania: 10
```

### Przepis 9: okno dat w dzienniku COMBINED

```bash przepis
python3 -I $SKILL_DIR/scripts/filtr-dziennika.py combined $SKILL_DIR/assets/combined-proba.log \
  --od 2026-10-01T12:00:00 --do 2026-10-02T09:00:00 > okno.log
goaccess okno.log --log-format=COMBINED --no-progress -o json | python3 -I -c 'import json,sys; print("w oknie:", json.load(sys.stdin)["general"]["total_requests"])'
# oczekiwane: filtr: przyjęte 6, pominięte 24
# oczekiwane: w oknie: 6
```

### Przepis 10: czas obsługi — format wbudowany i skrypt paczki

```bash przepis
goaccess $SKILL_DIR/assets/caddy-proba.log --log-format=CADDY --no-progress -o json \
  | python3 -I -c 'import json,sys; r=json.load(sys.stdin)["requests"]["data"]; print("format CADDY avgts=" + str(max(x["avgts"] for x in r)))'
bash $SKILL_DIR/scripts/raport-caddy.sh $SKILL_DIR/assets/caddy-proba.log json | python3 -I $SKILL_DIR/scripts/podsumuj-raport.py - --ile 4 | grep formularz
# oczekiwane: format CADDY avgts=0
# oczekiwane: średnio 723.3 ms
```

### Przepis 11: CSV na standardowe wyjście

```bash przepis
goaccess $SKILL_DIR/assets/combined-proba.log --log-format=COMBINED --no-progress -o csv | grep -E 'total_requests|failed_requests'
# oczekiwane: "30","total_requests"
```

### Przepis 12: dziennik po rotacji (.gz) przez potok

```bash przepis
gzip -c < $SKILL_DIR/assets/combined-proba.log > stary.log.gz
gzip -dc stary.log.gz | cat - $SKILL_DIR/assets/combined-proba.log \
  | goaccess - --log-format=COMBINED --no-progress -o json \
  | python3 -I -c 'import json,sys; print("razem z rotacją:", json.load(sys.stdin)["general"]["total_requests"])'
# oczekiwane: razem z rotacją: 60
```

### Przepis 13: zły format kończy się kodem 1

```bash przepis
goaccess $SKILL_DIR/assets/caddy-proba.log --log-format=COMBINED --no-progress -o json > /dev/null 2> bledy.txt || echo "kod=$?"
grep -m1 -o 'Format Errors' bledy.txt
# oczekiwane: kod=1
# oczekiwane: Format Errors
```

### Przepis 14: anonimizacja i wykluczenie adresu

```bash przepis
goaccess $SKILL_DIR/assets/combined-proba.log --log-format=COMBINED --no-progress --anonymize-ip -e 198.51.100.23 -o json \
  | python3 -I -c 'import json,sys; d=json.load(sys.stdin); print("wykluczone:", d["general"]["excluded_hits"]); print("pierwszy klient:", d["hosts"]["data"][0]["data"])'
# oczekiwane: wykluczone: 5
# oczekiwane: pierwszy klient: 192.0.2.0
```

### Przepis 15: dziennik produkcyjny z danaco-nexus

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo) — dzienniki Caddy mają prawa 0600 konta caddy
sudo cat /danaco-nexus/danaco-services/logs/danaco-nexus-1.0/nexus-home/produkcja/caddy/danaco-nexus.access.log \
  | goaccess - --log-format=CADDY --no-progress --anonymize-ip -o json | python3 -I $SKILL_DIR/scripts/podsumuj-raport.py -
```

### Przepis 16: dziennik z danaco-server przez SSH

```bash przepis-bez-uruchomienia
# powód: wymaga połączenia SSH z danaco-server; na danaco-server nie ma programu goaccess
ssh -o BatchMode=yes danaco-server cat /danaco-server/danaco-services/logs/danaco-lex/production/caddy/danaco-lex.access.log \
  | bash $SKILL_DIR/scripts/raport-caddy.sh - raport-lex.html --od 2026-10-08
```

## 11. Wzorce użycia

| Chcę | Zapis |
|---|---|
| raport HTML z dziennika Caddy | `goaccess PLIK --log-format=CADDY --no-progress -o raport.html` |
| podsumowanie w tekście | `… -o json \| python3 -I $SKILL_DIR/scripts/podsumuj-raport.py -` |
| poprawny czas obsługi | `bash $SKILL_DIR/scripts/raport-caddy.sh PLIK raport.json` |
| wczorajszy dzień | `raport-caddy.sh PLIK raport.json --od 2026-10-08 --do 2026-10-08` |
| jedna witryna z dziennika wielu hostów | `raport-caddy.sh PLIK json --host www.example.com` |
| bez robotów | `--ignore-crawlers` |
| bez własnych adresów | `-e 192.0.2.10 -e 192.0.2.11` |
| raport do przekazania | `--anonymize-ip` i `--html-report-title` |
| ruch według godzin | `--date-spec=hr` |
| wiersze nieczytelne | `--invalid-requests=bledne.log` |
| dziennik po rotacji | `gzip -dc stary.log.gz \| goaccess - …` |
| dziennik z danaco-server | `ssh danaco-server cat PLIK \| goaccess - …` |

## 12. Najczęstsze objawy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `No time format was found` | brak `--log-format` | `--log-format=CADDY` albo `COMBINED` |
| `Format Errors - Verify your log/date/time format` | format nie pasuje do pliku | sprawdź pierwszy wiersz (`head -c 300`) |
| `Token for '%h' specifier is NULL` na `.gz` | program bez obsługi zlib | `gzip -dc plik.gz \| goaccess -` |
| wszystkie czasy 0 | format CADDY obcina ułamki | `scripts/raport-caddy.sh` |
| brak wyjścia, kod 0 | `-o -` bez terminala | `-o json` albo `-o plik.html` |
| `Permission denied` na pliku | dziennik 0600 `caddy` | `sudo cat PLIK \| goaccess -` |
| brak panelu stron odsyłających | `ignore-panel REFERRERS` w konfiguracji | `--enable-panel=REFERRERS` |
| `total_requests` większe niż okno | `--keep-last` nie filtruje wejścia | `filtr-dziennika.py --od --do` |
| polskie skróty miesięcy w raporcie | `LC_TIME=pl_PL.UTF-8` | `LC_ALL=C` przed `goaccess`, jeśli potrzebny zapis angielski |
| polecenie wisi | interfejs terminalowy albo `--real-time-html` | `--no-progress -o …`, bez trybu na żywo |
| na wyjściu kod HTML zamiast liczb | brak `-o` | `-o json` albo `-o csv` |

## 13. Poufność danych

- Dziennik dostępu zawiera adres IP klienta, adres strony, czas i nagłówek User-Agent: to dane osobowe
  w rozumieniu RODO. Odczyt tylko w celu diagnozy zleconej przez Właściciela.
- Raporty zapisuj w katalogu projektu (prawa 0600 albo katalog niedostępny dla innych kont) albo w
  `$TMPDIR`; nie publikuj ich i nie wysyłaj poza serwer.
- Raport przekazywany dalej: `--anonymize-ip`, a w podsumowaniu tekstowym `--bez-adresow`.
- Pełnych adresów IP z prawdziwych dzienników nie przepisuj do dokumentacji, skilli ani notatek.
- Po pracy usuń kopie dzienników i raporty robocze przez `rm` (kosz).

## 14. Weryfikacja wyniku

1. `failed_requests` równe 0 albo wyjaśnione (`--invalid-requests`).
2. Okres w raporcie (`start_date`, `end_date`) zgadza się z oknem zlecenia.
3. `total_requests` zgadza się z liczbą wierszy wejścia (bez komentarzy).
4. Przy analizie czasu obsługi użyto `raport-caddy.sh`, a nie wbudowanego formatu CADDY.
5. Wiadomo, czy roboty są w liczbach (`--ignore-crawlers` zapisane w raporcie).
6. Raport przekazywany dalej ma zanonimizowane adresy.

## 15. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Raport ruchu witryny za wczoraj” | `sudo cat` dziennika, `raport-caddy.sh - raport.html --od D --do D` |
| „Ile było błędów 5xx?” | `-o json`, panel `status_codes`; adresy z 5xx z `jq` na dzienniku |
| „Kto skanuje serwer?” | panel `not_found` i `hosts`; porównanie z blokadami w skillu `ufw` |
| „Ile ruchu to roboty?” | raz z `--crawlers-only`, raz z `--ignore-crawlers` |
| „Które adresy są wolne?” | `raport-caddy.sh`, panel `requests` posortowany po `avgts` |
| „Raport dla klienta” | HTML z `--anonymize-ip` i tytułem |
| „To samo na danaco-server” | `ssh danaco-server cat PLIK \| goaccess - …` na danaco-nexus |

## 16. Raport z analizy

Raport dla Właściciela zawiera: witrynę i plik dziennika, okno czasu (UTC), liczbę żądań i odwiedzających,
udział robotów, kody odpowiedzi, najczęstsze adresy 404 i 5xx, adresy z najdłuższym czasem obsługi,
wnioski i ścieżkę raportu HTML lub JSON. Adresy IP w raporcie tylko wtedy, gdy są potrzebne do wniosku
(np. skaner), i bez kopiowania całych list.

## 17. Czego nie robić

- Nie uruchamiaj `goaccess` przez `sudo`; root jest potrzebny tylko do odczytu pliku.
- Nie używaj `--real-time-html`, `--daemonize`, `--port`, `--addr` w sesji agenta.
- Nie zapisuj raportów do `/var/www`, katalogów witryn ani miejsc dostępnych publicznie.
- Nie przepisuj adresów IP z prawdziwych dzienników do dokumentów i skilli.
- Nie zmieniaj konfiguracji Caddy (`/etc/caddy`) ani rotacji dzienników.
- Nie podawaj pliku `.gz` wprost — program go nie rozpakuje.

## 18. Kolejność działań przy każdym zleceniu

1. Ustal witrynę, host (danaco-nexus albo danaco-server) i okno czasu.
2. Znajdź plik dziennika w konfiguracji Caddy (`grep -rh "output file" /etc/caddy/`).
3. Sprawdź format pierwszego wiersza (JSON Caddy czy COMBINED).
4. Przygotuj potok wejścia (`sudo cat`, `gzip -dc`, `ssh … cat`) i okno dat (`filtr-dziennika.py`).
5. Uruchom `goaccess` z `--no-progress -o …` albo `raport-caddy.sh`.
6. Sprawdź `failed_requests` i okres, potem podsumuj (`podsumuj-raport.py`).
7. Zapisz wnioski i ścieżkę raportu; usuń pliki robocze.

## 19. Panele raportu JSON

| Klucz | Zawartość |
|---|---|
| `general` | okres, liczby żądań (wszystkie, poprawne, błędne, wykluczone), odwiedzający, bajty, pliki wejścia |
| `visitors` | dni (albo godziny przy `--date-spec=hr`) |
| `requests`, `static_requests` | adresy stron i plików statycznych z metodą, protokołem, czasem obsługi |
| `not_found` | adresy z odpowiedzią 404 |
| `hosts` | adresy klientów (`request.client_ip` w Caddy) |
| `os`, `browsers` | systemy i przeglądarki; roboty jako `Crawlers` |
| `visit_time` | rozkład godzinowy |
| `vhosts` | hosty wirtualne (`request.host` w Caddy) |
| `status_codes` | grupy kodów (`2xx Success`, `4xx Client Errors`, `5xx Server Errors`) z kodami szczegółowymi |
| `mime_type`, `tls_type` | rodzaje treści i wersje TLS |
| `referring_sites`, `utm_campaigns` | witryny odsyłające i kampanie UTM |

Każda pozycja panelu ma `hits`, `visitors`, `bytes` oraz `avgts`, `cumts`, `maxts` (mikrosekundy) i
`data` (wartość, np. adres strony).

## 20. Pytania i odpowiedzi

**Czy `goaccess` zmienia dziennik?** Nie. Tylko czyta; zapisuje wyłącznie plik wskazany w `-o`.

**Czy można przeanalizować kilka witryn naraz?** Tak — kilka plików w argumentach albo `cat` w potoku;
panel `vhosts` rozdzieli ruch według `request.host`.

**Dlaczego liczba odwiedzających jest mniejsza od liczby adresów IP?** Odwiedzający to unikalne trójki
adres, dzień i User-Agent, a nie adresy.

**Czy roboty są liczone domyślnie?** Tak. Rozpoznane roboty trafiają do `Crawlers`; `curl` i skanery
bez nagłówka robota trafiają do `Others`.

**Czy raport HTML działa bez internetu?** Tak, style i skrypty są w pliku (opcja `--external-assets`
wydziela je do osobnych plików).

## 21. Licencja programu

- GoAccess: licencja MIT (`/danaco-nexus/danaco-programs/devops/goaccess/LICENSE`), © Gerardo Orellana.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 22. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/opcje-i-formaty.md](references/opcje-i-formaty.md) | gdy potrzebujesz pełnej listy opcji, paneli, formatów dziennika albo własnego `--log-format` |
| [references/dzienniki-caddy.md](references/dzienniki-caddy.md) | gdy szukasz dziennika witryny na danaco-nexus lub danaco-server, łączysz pliki po rotacji albo czytasz JSON Caddy |
| [scripts/filtr-dziennika.py](scripts/filtr-dziennika.py) | gdy trzeba wyciąć okno dat albo jeden host przed raportem |
| [scripts/raport-caddy.sh](scripts/raport-caddy.sh) | gdy raport z dziennika Caddy ma mieć poprawny czas obsługi żądań |
| [scripts/podsumuj-raport.py](scripts/podsumuj-raport.py) | gdy z raportu JSON potrzebne jest krótkie podsumowanie tekstowe |
| [assets/caddy-proba.log](assets/caddy-proba.log) | gdy sprawdzasz polecenie na próbnym dzienniku Caddy JSON |
| [assets/combined-proba.log](assets/combined-proba.log) | gdy sprawdzasz polecenie na próbnym dzienniku COMBINED |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `goaccess` · danaco-id-1218 · plik `SKILL.md`
