---
name: mitmweb
description: "mitmweb 12.2.3 to pośrednik HTTP(S) z panelem w przeglądarce (domyślnie 127.0.0.1:8081, dostęp z tokenem): lista przepływów, podgląd, edycja i ponawianie żądań, eksport żądania jako curl, tryb zwykły i odwrotny, odszyfrowanie HTTPS własnym CA. Sięgaj po ten skill przy zleceniach: pokaż człowiekowi w przeglądarce, co aplikacja wysyła do API, zdiagnuj zapytania frontendu przez odwrotne proxy, uruchom interaktywny podgląd ruchu HTTP, udostępnij panel przez tunel SSH. Wyłącznie własny ruch i cele lokalne, proxy tylko na czas diagnozy. Praca w skrypcie bez człowieka to mitmdump, interfejs w terminalu to mitmproxy."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program mitmweb (mitmproxy): MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0073
  program: mitmweb
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "12.2.3"
---

# mitmweb

Skill programu `mitmweb`: pośrednik HTTP(S) z panelem w przeglądarce. Ten plik jest rdzeniem i mapą paczki;
szczegóły tematyczne leżą w plikach `references/` i `scripts/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `mitmweb`

`mitmweb` staje między klientem a serwerem. Klient łączy się z nim jako ze zwykłym proxy albo, w trybie
odwrotnym, jak z serwerem. Pośrednik przekazuje ruch dalej, a przechwycone przepływy pokazuje w panelu
otwieranym w przeglądarce. HTTPS odszyfrowuje, podając klientowi certyfikat wystawiony przez własne CA;
działa to tylko wtedy, gdy klient temu CA ufa, co jest świadomą decyzją operatora.

Co robi `mitmweb`:

- pokazuje listę przepływów i ich szczegóły w przeglądarce,
- pozwala edytować i ponawiać żądania,
- eksportuje żądanie jako polecenie `curl`,
- działa jako zwykłe proxy albo odwrotne proxy,
- chroni panel tokenem dostępu.

Rodzina ma trzy polecenia i jeden silnik: `mitmweb` (panel w przeglądarce), `mitmproxy` (interfejs tekstowy w
terminalu) i `mitmdump` (bez interfejsu, do skryptów i CI).

Zakres: wyłącznie własny ruch i cele lokalne (`127.0.0.1`). Przechwytywanie cudzego ruchu bez zgody jest
niedopuszczalne. Pośrednik uruchamiaj tylko na czas diagnozy.

## 2. Kiedy użyć `mitmweb`, a kiedy innego programu

| Sytuacja | Wybór |
|---|---|
| interaktywny podgląd ruchu w przeglądarce | `mitmweb` |
| pokazanie użytkownikowi zapytań aplikacji do API | `mitmweb` |
| diagnoza zapytań frontendu przez odwrotne proxy | `mitmweb` |
| praca w skrypcie bez człowieka | `mitmdump` |
| podgląd w terminalu tmux | `mitmproxy` |
| skan podatności aplikacji WWW | `zap` |
| konfiguracja TLS serwera | `testssl.sh` |
| jednorazowe żądanie | `curl`, `httpx` |

Panel jest przeznaczony dla człowieka. W automatyzacji i CI wybierz `mitmdump`.

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `mitmweb` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/mitmweb` |
| środowisko | `/danaco-nexus/danaco-programs/kod/mitmproxy/srodowisko/bin/` |
| wersja | 12.2.3 |
| panel (domyślnie) | `127.0.0.1:8081` |
| dziedzina w rejestrze | bezpieczenstwo |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| test działania | `mitmweb --version` |
| powiązane programy | `mitmproxy`, `mitmdump` |

Katalog CA: nakładka ustawia `--set confdir=$XDG_CONFIG_HOME/mitmproxy`, bo domyślny `~/.mitmproxy` jest
niezapisywalny. W zadaniach podawaj własny katalog: `--set confdir=KATALOG`. W katalogu powstają pliki
`mitmproxy-ca-cert.pem` (certyfikat do zaufania po stronie klienta) i `mitmproxy-ca.pem` (klucz prywatny CA).

Gdzie działa:

- na `danaco-nexus` polecenie `mitmweb` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

## 4. Składnia

```bash
mitmweb --mode reverse:http://127.0.0.1:3000 -p 8080 --web-host 127.0.0.1 --web-port 8081 --no-web-open-browser
```

Wywołanie z rejestru uruchamia odwrotne proxy do aplikacji na porcie 3000, nasłuchuje klienta na porcie 8080 i
wystawia panel na `127.0.0.1:8081` bez próby otwarcia przeglądarki na serwerze.

### Dwa porty

| Port | Opcja | Rola |
|---|---|---|
| port pośrednika | `--listen-port N` lub `-p N` | tu łączy się klient, którego ruch jest przechwytywany |
| port panelu | `--web-port N` | tu łączy się przeglądarka człowieka |

Klient łączący się z portem panelu zamiast z portem pośrednika nie przejdzie przez pośrednika.

### Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `--listen-host 127.0.0.1` | adres pośrednika; zawsze podawaj |
| `--web-host 127.0.0.1` | adres panelu |
| `--no-web-open-browser` | nie otwiera przeglądarki na serwerze |
| `--mode reverse:URL` | odwrotne proxy do celu |
| `--set confdir=KATALOG` | katalog CA |
| `--ssl-insecure` | wyłącza weryfikację certyfikatu celu, tylko cele testowe |
| `--set ssl_verify_upstream_trusted_ca=plik` | CA celu do weryfikacji |
| `--map-local "|regex-url|ścieżka"` | odpowiedź z lokalnego pliku |
| `--modify-headers "/filtr/Nagłówek/wartość"` | dopisanie lub zmiana nagłówka |
| `-s addon.py` | addon Pythona |

Dostęp do panelu, token, tunel SSH i porządek procesów: `references/panel-i-dostep.md`. Filtry, tryby i
certyfikaty: `references/filtry-tryby-i-certyfikaty.md`.

## 5. Zasady bezpiecznej pracy

1. Zawsze `--listen-host 127.0.0.1` i `--web-host 127.0.0.1`. Otwarty pośrednik albo otwarty panel to furtka.
2. Dostęp do panelu z zewnątrz serwera wyłącznie tunelem SSH.
3. Panel ma token dostępu. Nie udostępniaj adresu z tokenem: kto go zna, widzi cały przechwycony ruch.
4. Ruch tylko własny, cele lokalne.
5. Przepływy zawierają dane logowania, ciasteczka i dane osobowe. Chroń logi i zapisy, usuń je po pracy.
6. Klucz `mitmproxy-ca.pem` pozwala podszyć się pod dowolną stronę wobec klienta, który ufa temu CA. Nie
   instaluj CA jako zaufanego w systemie i nie kopiuj poza zadanie.
7. Nie zostawiaj `mitmweb` uruchomionego na stałe. Zatrzymaj proces po PID po zakończeniu diagnozy.

## 6. Dwa zaufania przy HTTPS (skrót)

1. Klient wobec `mitmweb`: klient musi ufać CA pośrednika (`curl --cacert`). Bez tego `curl` kończy się
   kodem 60.
2. Pośrednik wobec celu: cel z certyfikatem samopodpisanym daje 502, dopóki nie wskażesz jego CA opcją
   `--set ssl_verify_upstream_trusted_ca=cel.crt`.

Aplikacje z przypinaniem certyfikatu odrzucą CA pośrednika niezależnie od konfiguracji.

## 7. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki. Skrypt
`przygotuj-cel.sh` tworzy certyfikat samopodpisany, plik `dane.json` i lokalny cel HTTPS na zadanym porcie
(zapisuje `cel.pid`). Skrypt `uruchom-panel.sh` startuje `mitmweb` w tle na `127.0.0.1` (zapisuje
`mitmweb.pid`) i czeka na port panelu.

### Przepis 1: wersja programu

```bash przepis
mitmweb --version
# oczekiwane: 12.2.3
```

### Przepis 2: pomoc opisuje porty panelu

```bash przepis
mitmweb --help 2>&1 | grep -q -- '--web-port' && echo opcja-web-port
mitmweb --help 2>&1 | grep -q -- '--web-host' && echo opcja-web-host
# oczekiwane: opcja-web-port
# oczekiwane: opcja-web-host
```

### Przepis 3: panel bez tokenu zwraca 403

```bash przepis
sh $SKILL_DIR/scripts/uruchom-panel.sh 10090 10091
echo panel-bez-tokenu=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:10091/)
kill $(cat mitmweb.pid)
# limit: 300
# oczekiwane: panel-bez-tokenu=403
```

Panel wymaga tokenu z adresu wypisanego w logu `mitmweb.log` przy starcie.

### Przepis 4: panel nasłuchuje tylko na 127.0.0.1

```bash przepis
sh $SKILL_DIR/scripts/uruchom-panel.sh 10092 10093
ss -ltn | grep -o '127.0.0.1:10093'
kill $(cat mitmweb.pid)
# limit: 300
# oczekiwane: 127.0.0.1:10093
```

### Przepis 5: ruch HTTPS przez pośrednika z panelem

```bash przepis
sh $SKILL_DIR/scripts/przygotuj-cel.sh 10095
sh $SKILL_DIR/scripts/uruchom-panel.sh 10094 10096 --set ssl_verify_upstream_trusted_ca=$PWD/cel.crt
curl -s -x http://127.0.0.1:10094 --cacert $PWD/konf/mitmproxy-ca-cert.pem https://127.0.0.1:10095/dane.json
kill $(cat mitmweb.pid) $(cat cel.pid)
# limit: 300
# oczekiwane: witaj z celu https
```

Przepływ widać w panelu pod adresem z tokenem. Bez `--cacert` `curl` kończy się kodem 60, a bez wskazania CA
celu klient dostaje 502.

### Przepis 6: odwrotne proxy, HTTP i HTTPS na tym samym porcie

```bash przepis
sh $SKILL_DIR/scripts/przygotuj-cel.sh 10098
sh $SKILL_DIR/scripts/uruchom-panel.sh 10097 10099 --mode reverse:https://127.0.0.1:10098 --ssl-insecure
echo http=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:10097/dane.json)
echo https=$(curl -s -o /dev/null -w '%{http_code}' --cacert $PWD/konf/mitmproxy-ca-cert.pem https://127.0.0.1:10097/dane.json)
kill $(cat mitmweb.pid) $(cat cel.pid)
# limit: 300
# oczekiwane: http=200
# oczekiwane: https=200
```

W aplikacji zmieniasz tylko adres bazowy API na adres pośrednika, bez ustawiania proxy po stronie klienta.

### Przepis 7: tunel SSH do panelu

```bash przepis-bez-uruchomienia
# powód: wymaga sesji SSH z komputera operatora do serwera danaco-nexus
ssh -L 8081:127.0.0.1:8081 danaco-nexus
```

Po otwarciu tunelu przeglądarka łączy się z `http://127.0.0.1:8081/` z tokenem z logu `mitmweb`.

## 8. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| 403 przy otwarciu panelu | brak tokenu w adresie | adres z logu przy starcie |
| panel niedostępny z innego komputera | nasłuch na `127.0.0.1` | tunel SSH |
| pośrednik lub panel dostępny z sieci | brak `--listen-host` lub `--web-host` | zawsze podawaj adresy |
| `curl` kod 60 | klient nie ufa CA pośrednika | `--cacert .../mitmproxy-ca-cert.pem` |
| klient dostaje 502 | certyfikat celu niezaufany | `ssl_verify_upstream_trusted_ca` |
| `--ssl-insecure` na stałe | maskuje prawdziwe problemy | tylko cele testowe |
| klient nie widzi pośrednika | klient łączy się z portem panelu | użyj portu `-p` |
| aplikacja odrzuca CA | przypinanie certyfikatu | nie do obejścia konfiguracją |
| port zajęty | pozostały proces | `ss -ltnp`, zatrzymaj po PID |
| adres z tokenem trafił do osób trzecich | udostępniony adres panelu | zatrzymaj proces, uruchom ponownie |
| `~/.mitmproxy` niezapisywalny | ograniczenie konta | `--set confdir=KATALOG` |
| błąd przy otwieraniu przeglądarki | brak przeglądarki na serwerze | `--no-web-open-browser` |

## 9. Weryfikacja wyniku

1. `mitmweb --version` wypisuje wersję 12.2.3.
2. Porty pośrednika i panelu otwarte: `ss -ltn | grep -E ':(PORT_POSREDNIKA|PORT_PANELU) '`.
3. Panel nasłuchuje na `127.0.0.1`, a nie na wszystkich interfejsach.
4. Panel bez tokenu odpowiada 403.
5. Klient przechodzi przez pośrednika: żądanie `curl -x` z `--cacert` zwraca oczekiwaną treść.
6. Po pracy: brak procesów na portach zadania.

## 10. Scenariusze zleceń

### Scenariusz A: pokazanie ruchu aplikacji człowiekowi

1. Uruchom `mitmweb` z `--listen-host 127.0.0.1`, `--web-host 127.0.0.1` i `--no-web-open-browser`.
2. Odczytaj adres z tokenem z logu.
3. Otwórz tunel SSH do portu panelu na komputerze człowieka.
4. Skieruj aplikację na pośrednika i zaufaj CA tylko w procesie klienta.
5. Po zakończeniu zatrzymaj proces i usuń log.

### Scenariusz B: diagnoza zapytań frontendu

1. Uruchom odwrotne proxy przed backendem: `--mode reverse:http://127.0.0.1:3000`.
2. Zmień adres bazowy API we frontendzie na adres pośrednika.
3. W panelu obserwuj żądania; uzasadnione ustalenia zapisz w notatce bez sekretów.

### Scenariusz C: ponowienie i eksport żądania

1. W panelu wybierz przepływ.
2. Edytuj i ponów żądanie albo wyeksportuj je jako polecenie `curl`.
3. Wyeksportowane polecenie sprawdź przed wklejeniem do dokumentacji: zawiera nagłówki, także sekrety.

### Scenariusz D: praca bez człowieka

Użyj `mitmdump`. `mitmweb` nie jest przeznaczony do automatyzacji.

## 11. Lista kontrolna

Przed uruchomieniem:

- [ ] `--listen-host 127.0.0.1` i `--web-host 127.0.0.1`,
- [ ] `--no-web-open-browser`,
- [ ] własny `--set confdir=KATALOG`,
- [ ] cel lokalny albo własny,
- [ ] dostęp z zewnątrz tylko tunelem SSH.

Po pracy:

- [ ] proces zatrzymany po PID, porty wolne,
- [ ] log z adresem tokenu usunięty,
- [ ] klucz `mitmproxy-ca.pem` nie opuścił zadania,
- [ ] ustalenia zapisane bez sekretów.

## 12. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| przepływ (flow) | para żądanie i odpowiedź widziana przez pośrednika |
| panel | interfejs w przeglądarce wystawiany przez `mitmweb` |
| token | sekret w adresie panelu, bez którego panel zwraca 403 |
| CA | urząd certyfikacji; tu własne CA pośrednika |
| pinning | przypinanie certyfikatu, odrzucanie obcego CA |
| tryb odwrotny | pośrednik udaje serwer docelowy |
| tunel SSH | przekierowanie portu przez SSH, jedyny dostęp do panelu z zewnątrz |
| filtr | wyrażenie `~u`, `~m`, `~c` wybierające przepływy |

## 13. Łączenie z innymi programami

- `mitmdump`: ten sam silnik bez interfejsu, do skryptów i CI.
- `mitmproxy`: ten sam silnik z interfejsem tekstowym.
- `curl`, `httpx`: klienci testowi; `jq`: analiza treści JSON.
- `zap`: skan podatności tej samej aplikacji lokalnej.
- `testssl.sh`: konfiguracja TLS prawdziwego serwera.
- `ssh`: tunel do panelu.

## 14. Mapa: cel i opcja

| Cel | Opcja lub polecenie |
|---|---|
| uruchomić panel dla człowieka | `mitmweb --web-host 127.0.0.1 --web-port 8081 --no-web-open-browser` |
| zmienić port pośrednika | `-p N` lub `--listen-port N` |
| zmienić port panelu | `--web-port N` |
| udawać serwer docelowy | `--mode reverse:http://127.0.0.1:3000` |
| podmienić odpowiedź plikiem | `--map-local "\|regex-url\|ścieżka"` |
| dopisać nagłówek odpowiedzi | `--modify-headers "/~s/Nagłówek/wartość"` |
| zaufać CA celu | `--set ssl_verify_upstream_trusted_ca=cel.crt` |
| użyć własnego katalogu CA | `--set confdir=KATALOG` |
| załadować addon | `-s addon.py` |
| udostępnić panel poza serwerem | tunel `ssh -L 8081:127.0.0.1:8081 danaco-nexus` |
| zatrzymać pośrednika | `kill $(cat mitmweb.pid)` |

## 15. Wzorce wywołań

Panel i zwykłe proxy na loopbacku:

```bash
mitmweb --set confdir=$PWD/konf --listen-host 127.0.0.1 -p 8080 --web-host 127.0.0.1 --web-port 8081 --no-web-open-browser
```

Odwrotne proxy przed lokalną aplikacją:

```bash
mitmweb --set confdir=$PWD/konf --listen-host 127.0.0.1 -p 8080 --mode reverse:http://127.0.0.1:3000 --web-host 127.0.0.1 --web-port 8081 --no-web-open-browser
```

Panel w tle z zapisanym PID i logiem (adres z tokenem w `mitmweb.log`):

```bash
sh scripts/uruchom-panel.sh 8080 8081 --mode reverse:http://127.0.0.1:3000
```

Klient przez zwykłe proxy, z zaufaniem CA:

```bash
curl -x http://127.0.0.1:8080 --cacert $PWD/konf/mitmproxy-ca-cert.pem https://127.0.0.1:10095/dane.json
```

Zakończenie pracy:

```bash
kill $(cat mitmweb.pid)
```

## 16. Ustawianie zaufania CA w klientach

Klient musi ufać CA pośrednika w swoim procesie. Sposób zależy od klienta:

| Klient | Jak ufać CA |
|---|---|
| `curl` | `--cacert $K/mitmproxy-ca-cert.pem` |
| Python (`requests`) | zmienna `REQUESTS_CA_BUNDLE` wskazująca `mitmproxy-ca-cert.pem` |
| Python (biblioteka `ssl`) | zmienna `SSL_CERT_FILE` |
| Node | zmienna `NODE_EXTRA_CA_CERTS` |
| aplikacja z przypinaniem certyfikatu | nie do obejścia konfiguracją |

Zasady:

1. Ustawiaj zaufanie wyłącznie w procesie testowanym.
2. Nie dodawaj CA do magazynu certyfikatów systemu.
3. Po pracy usuń katalog `konf`, jeśli został utworzony w zadaniu.
4. Błąd certyfikatu u klienta (`curl` kod 60) po starcie pośrednika oznacza brak zaufania do CA, a nie awarię.

## 17. Pomiary

Sprawdzone 02.10.2026 dla wspólnego silnika rodziny:

| Element | Wynik |
|---|---|
| start pośrednika | około 0,9 s |
| panel bez tokenu | 403 |
| odwrotne proxy, HTTP i HTTPS na tym samym porcie | oba 200 |
| `curl` bez zaufania CA | kod 60 |
| cel z certyfikatem samopodpisanym bez wskazania CA | 502 |
| cel z `ssl_verify_upstream_trusted_ca` | 200 |

## 18. Diagnoza problemów w kolejności kontroli

1. **Panel nie odpowiada.** Sprawdź, czy port panelu jest otwarty: `ss -ltn | grep :PORT`; sprawdź log
   `mitmweb.log`.
2. **Panel zwraca 403.** Użyj adresu z tokenem z logu przy starcie.
3. **Panel niedostępny z innego komputera.** Użyj tunelu SSH, nie zmieniaj `--web-host`.
4. **Klient nie przechodzi przez pośrednika.** Sprawdź, czy łączy się z portem `-p`, a nie z portem panelu.
5. **`curl` kod 60.** Dodaj `--cacert` z certyfikatem CA pośrednika.
6. **Klient dostaje 502.** Wskaż CA celu przez `ssl_verify_upstream_trusted_ca`.
7. **Aplikacja odrzuca CA mimo zaufania.** Przypinanie certyfikatu; nie obchodź konfiguracją.
8. **Port zajęty przy starcie.** Zatrzymaj stary proces po PID: `ss -ltnp | grep :PORT`.

## 19. Szablon notatki z przeglądu ruchu

Dla każdego ustalenia zapisz wpis w tej samej kolejności pól:

1. Adres i metoda żądania.
2. Kod odpowiedzi i czas.
3. Nagłówki istotne dla ustalenia (bez wartości sekretów).
4. Co zaobserwowano: brakujący nagłówek, nieoczekiwane pole, zbędne wywołanie.
5. Wniosek i rekomendowana zmiana w aplikacji.

Zasady notatki:

- nie wklejaj tokenów, ciasteczek ani danych osobowych, wskaż tylko ich lokalizację,
- poleceń `curl` wyeksportowanych z panelu nie wklejaj do notatki bez usunięcia nagłówków z sekretami,
- opisuj tylko to, co widać w przepływie,
- jedno ustalenie to jeden wpis.

## 20. Decyzje przy niejednoznacznej sytuacji

| Sytuacja | Decyzja |
|---|---|
| klient nie obsługuje ustawienia proxy | tryb odwrotny i zmiana adresu bazowego |
| człowiek ma oglądać ruch na swoim komputerze | tunel SSH do portu panelu |
| aplikacja odrzuca CA | przypinanie certyfikatu; nie obchodź konfiguracją |
| praca bez człowieka | `mitmdump` |
| widok w terminalu zamiast przeglądarki | `mitmproxy` |
| cel z certyfikatem samopodpisanym | `ssl_verify_upstream_trusted_ca`, nie `--ssl-insecure` na stałe |
| adres z tokenem mógł wyciec | zatrzymaj proces i uruchom ponownie z nowym tokenem |

## 20a. Czego nie robić z panelem

- Nie zmieniaj `--web-host` na adres publiczny ani na `0.0.0.0`.
- Nie przekazuj adresu z tokenem komunikatorom ani zgłoszeniom.
- Nie zostawiaj panelu uruchomionego po diagnozie.
- Nie używaj panelu do automatyzacji; do tego służy `mitmdump`.
- Nie ufaj CA pośrednika w systemie, tylko w procesie klienta.

## 21. Licencja programu

`mitmweb` jako część mitmproxy: MIT, bez ograniczeń użycia komercyjnego. Wygenerowane CA (`confdir`) to
materiał kluczowy instalacji: nie kopiuj go poza zadanie i nie instaluj jako zaufanego w systemie.

## 22. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/panel-i-dostep.md` | gdy uruchamiasz panel dla człowieka, panel zwraca 403 albo trzeba udostępnić go przez tunel SSH |
| `references/filtry-tryby-i-certyfikaty.md` | gdy trzeba złożyć filtr, wybrać tryb, ustawić zaufanie CA albo zdiagnozować brak ruchu |
| `scripts/uruchom-panel.sh` | gdy potrzebujesz `mitmweb` w tle na 127.0.0.1 z zapisanym PID (przepisy 3 do 6) |
| `scripts/przygotuj-cel.sh` | gdy potrzebujesz lokalnego celu HTTPS z certyfikatem samopodpisanym |
| `scripts/cel-https.py` | gdy `przygotuj-cel.sh` ma uruchomić serwer celu (wywołuje go automatycznie) |
| `scripts/czekaj-na-port.sh` | gdy po starcie procesu w tle trzeba poczekać na otwarcie portu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mitmweb` · danaco-id-0073 · plik `SKILL.md`
