---
name: mitmproxy
description: "mitmproxy 12.2.3 to pośrednik HTTP(S) z interfejsem tekstowym w terminalu (tmux): przeglądanie, filtrowanie, zatrzymywanie, edycja i ponawianie żądań na żywo albo z zapisu (-r), tryb zwykły i odwrotny, odszyfrowanie HTTPS własnym CA. Sięgaj po ten skill przy zleceniach: podejrzyj interaktywnie ruch HTTP(S) aplikacji w terminalu, przejrzyj zapis ruchu .mitm, zatrzymaj i zmień żądanie do API przed wysłaniem, ustaw zaufanie certyfikatowi CA po stronie klienta. Wyłącznie własny ruch i cele lokalne. Skrypty i CI to mitmdump, panel w przeglądarce to mitmweb. Interfejs wymaga terminala, w skryptach używaj mitmdump."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0072
  program: mitmproxy
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "12.2.3"
---

# mitmproxy

Skill programu `mitmproxy`: pośrednik HTTP(S) z interfejsem tekstowym. Ten plik jest rdzeniem i mapą paczki;
szczegóły tematyczne leżą w plikach `references/` i `scripts/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `mitmproxy`

`mitmproxy` staje między klientem a serwerem. Klient łączy się z nim jako ze zwykłym proxy albo, w trybie
odwrotnym, jak z serwerem. Pośrednik przekazuje ruch dalej i pokazuje każde żądanie oraz odpowiedź w
interfejsie tekstowym terminala. HTTPS odszyfrowuje, podając klientowi certyfikat wystawiony przez własne CA;
działa to tylko wtedy, gdy klient temu CA ufa, co jest świadomą decyzją operatora.

Co robi `mitmproxy` jako interfejs tekstowy:

- pokazuje przepływy na żywo i z zapisu (`-r`),
- pozwala filtrować przepływy,
- zatrzymuje żądania, żeby je zmienić przed wysłaniem,
- pozwala edytować i ponawiać żądania,
- zapisuje ruch do pliku (`-w`).

Rodzina ma trzy polecenia i jeden silnik: `mitmproxy` (interfejs w terminalu), `mitmdump` (bez interfejsu, do
skryptów i CI) i `mitmweb` (panel w przeglądarce z tokenem).

Zakres: wyłącznie własny ruch i cele lokalne (`127.0.0.1`). Przechwytywanie cudzego ruchu bez zgody jest
niedopuszczalne.

## 2. Kiedy użyć `mitmproxy`, a kiedy innego programu

| Sytuacja | Wybór |
|---|---|
| podgląd ruchu HTTP(S) aplikacji w terminalu tmux | `mitmproxy` |
| interaktywny przegląd zapisu ruchu | `mitmproxy -n -r plik` |
| zatrzymanie i zmiana żądania do API przed wysłaniem | `mitmproxy` |
| automatyczny zapis i filtrowanie bez interfejsu | `mitmdump` |
| pokazanie ruchu człowiekowi w przeglądarce | `mitmweb` |
| skan podatności aplikacji WWW | `zap` |
| konfiguracja TLS serwera | `testssl.sh` |
| jednorazowe żądanie | `curl`, `httpx` |

Interfejs tekstowy wymaga prawdziwego terminala. W skryptach i CI używaj `mitmdump`.

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `mitmproxy` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/mitmproxy` |
| środowisko | `/danaco-nexus/danaco-programs/kod/mitmproxy/srodowisko/bin/` |
| wersja | 12.2.3 |
| dziedzina w rejestrze | bezpieczenstwo |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| test działania | `mitmproxy --version` |
| powiązane programy | `mitmdump`, `mitmweb` |

Katalog CA: nakładka ustawia `--set confdir=$XDG_CONFIG_HOME/mitmproxy`, bo domyślny `~/.mitmproxy` jest
niezapisywalny. W zadaniach podawaj własny katalog: `--set confdir=KATALOG`. W katalogu powstają pliki
`mitmproxy-ca-cert.pem` (certyfikat do zaufania po stronie klienta) i `mitmproxy-ca.pem` (klucz prywatny CA).

Gdzie działa:

- na `danaco-nexus` polecenie `mitmproxy` uruchamiasz po nazwie, w terminalu (na przykład w tmux),
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

## 4. Praca w terminalu tmux

Interfejs tekstowy `mitmproxy` zajmuje terminal. Wygodny wzorzec to sesja tmux:

```bash
tmux new-session -s mitm 'mitmproxy --set confdir=$PWD/konf --listen-host 127.0.0.1 -p 8080 -w ruch.mitm'
```

Zasady:

1. Uruchamiaj `mitmproxy` w sesji tmux, żeby można było odłączyć się i wrócić.
2. Zapis `-w ruch.mitm` zachowuje przepływy po zamknięciu interfejsu.
3. Przegląd zapisu: `mitmproxy -n -r ruch.mitm` (`-n` — bez otwierania portu pośrednika).
4. Zamknięcie interfejsu kończy proces pośrednika; sprawdź, że port jest wolny (`ss -ltn | grep :8080`).
5. Pomoc opcji bez uruchamiania interfejsu: `mitmproxy --help`.

## 5. Zasady bezpiecznej pracy

1. Zawsze `--listen-host 127.0.0.1`. Domyślnie pośrednik nasłuchuje na wszystkich interfejsach, a otwarty
   pośrednik to furtka.
2. Ruch tylko własny, cele lokalne.
3. Zapis przepływów zawiera dane logowania, ciasteczka i dane osobowe. Chroń pliki, zamaskuj przed
   przekazaniem i usuń po pracy.
4. Klucz `mitmproxy-ca.pem` pozwala podszyć się pod dowolną stronę wobec klienta, który ufa temu CA. Nie
   instaluj CA jako zaufanego w systemie i nie kopiuj poza zadanie.
5. Certyfikat CA jest w katalogu konfiguracji konta; klient musi mu zaufać w swoim procesie.
6. Nie zostawiaj pośrednika uruchomionego na stałe.

## 6. Opcje istotne w praktyce

Te same opcje działają w `mitmproxy`, `mitmdump` i `mitmweb`.

| Opcja | Działanie |
|---|---|
| `--listen-host 127.0.0.1`, `--listen-port N` lub `-p N` | adres i port pośrednika |
| `--mode reverse:http://127.0.0.1:3000` | odwrotne proxy do celu |
| `-w plik.mitm` | zapis przepływów |
| `-r plik.mitm` | odczyt zapisu |
| `-s addon.py` | addon Pythona |
| `--map-local "|regex-url|ścieżka"` | odpowiedź z lokalnego pliku |
| `--modify-headers "/filtr/Nagłówek/wartość"` | dopisanie lub zmiana nagłówka |
| `--ssl-insecure` | wyłącza weryfikację certyfikatu celu, tylko cele testowe |
| `--set ssl_verify_upstream_trusted_ca=plik` | CA celu do weryfikacji |
| `--set confdir=KATALOG` | katalog CA |
| `--set hardump=plik.har` | zapis HAR przy zamknięciu |

Język filtrów, tryby i certyfikaty: `references/filtry-tryby-i-certyfikaty.md`.

## 7. Dwa zaufania przy HTTPS (skrót)

1. Klient wobec `mitmproxy`: klient musi ufać CA pośrednika (`curl --cacert`). Bez tego `curl` kończy się
   kodem 60.
2. Pośrednik wobec celu: cel z certyfikatem samopodpisanym daje 502, dopóki nie wskażesz jego CA opcją
   `--set ssl_verify_upstream_trusted_ca=cel.crt`.

Aplikacje z przypinaniem certyfikatu odrzucą CA pośrednika niezależnie od konfiguracji.

## 8. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki. Interfejs
tekstowy wymaga terminala, więc przepisy uruchamiane przygotowują zapis przepływów poleceniem `mitmdump` tego
samego silnika i sprawdzają polecenie `mitmproxy` w trybach bez interfejsu.

### Przepis 1: wersja programu

```bash przepis
mitmproxy --version
# oczekiwane: 12.2.3
```

### Przepis 2: pomoc opisuje tryb i zapis

```bash przepis
mitmproxy --help > pomoc.txt 2>&1 || echo "pomoc konczy sie kodem $?"
grep -q -- '--mode' pomoc.txt && echo opcja-mode
grep -q -- '--listen-port' pomoc.txt && echo opcja-listen-port
# oczekiwane: opcja-mode
# oczekiwane: opcja-listen-port
```

`mitmproxy --help` poza terminalem kończy się kodem 1 mimo pełnej pomocy — w skryptach z `set -e`
zapisuj ją do pliku i nie oceniaj po kodzie.

### Przepis 3: zapis przepływu HTTPS do przeglądu

```bash przepis
sh $SKILL_DIR/scripts/nagraj-przeplyw.sh 10060 10061 ruch.mitm
cat odpowiedz.json
test -s ruch.mitm && echo zapis-gotowy-do-przegladu
# limit: 300
# oczekiwane: witaj z celu https
# oczekiwane: zapis-gotowy-do-przegladu
```

Skrypt `nagraj-przeplyw.sh` uruchamia lokalny cel HTTPS i `mitmdump` z zapisem `-w`, wykonuje jedno żądanie
przez pośrednika i zatrzymuje oba procesy. Powstały plik otworzysz w terminalu poleceniem `mitmproxy -n -r ruch.mitm`.

### Przepis 4: odczyt zapisu offline z filtrem

```bash przepis
sh $SKILL_DIR/scripts/nagraj-przeplyw.sh 10062 10063 ruch.mitm
mitmdump -nr ruch.mitm --set flow_detail=1 "~u dane.json"
# limit: 300
# oczekiwane: dane.json
```

Filtr podajesz na końcu jako argument pozycyjny.

### Przepis 5: maskowanie sekretów przed przekazaniem zapisu

```bash przepis
sh $SKILL_DIR/scripts/nagraj-przeplyw.sh 10064 10065 surowe.mitm
mitmdump -nr surowe.mitm -s $SKILL_DIR/scripts/maskuj.py -w czyste.mitm
echo po-masce=$(mitmdump -nr czyste.mitm --set flow_detail=3 | grep -c '"abc"' || true)
# limit: 300
# oczekiwane: po-masce=0
```

Maskuj offline na kopii. Addon maskujący włączony na żywo zmieniłby też odpowiedzi widziane przez klienta.

### Przepis 6: przegląd zapisu w interfejsie tekstowym sterowanym przez tmux

```bash przepis
# limit: 300
sh $SKILL_DIR/scripts/nagraj-przeplyw.sh 10066 10067 ruch.mitm > /dev/null 2>&1
T="tmux -L mitm-$$"; trap '$T kill-server 2>/dev/null' EXIT
$T new-session -d -s m -x 160 -y 40 "mitmproxy --set confdir=$PWD/konf -n -r ruch.mitm"
for _ in $(seq 50); do $T capture-pane -p -t m | grep -q dane.json && break; sleep 0.2; done
$T send-keys -t m Enter; sleep 1
$T capture-pane -p -t m | grep -o -m1 'GET https://127.0.0.1:10067/dane.json'
# oczekiwane: GET https://127.0.0.1:10067/dane.json
```

`-n` wyłącza serwer pośrednika: bez niego `mitmproxy -r` otwiera też nasłuch na 8080 i kończy się
błędem „address already in use”, gdy port jest zajęty. `Enter` otwiera szczegóły przepływu,
`q` wraca, a `q` na liście z potwierdzeniem `y` zamyka program.

### Przepis 7: odwrotne proxy z interfejsem

```bash przepis-bez-uruchomienia
# powód: interfejs tekstowy wymaga terminala interaktywnego, a cel (aplikacja na porcie 3000) jest przykładowy
mitmproxy --mode reverse:http://127.0.0.1:3000 -p 8080 -w ruch.mitm
```

## 9. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| interfejs nie startuje w skrypcie | brak terminala interaktywnego | `mitmdump` albo tmux |
| pośrednik dostępny z sieci | brak `--listen-host 127.0.0.1` | zawsze podawaj adres |
| `curl` kod 60 | klient nie ufa CA pośrednika | `--cacert .../mitmproxy-ca-cert.pem` |
| klient dostaje 502 | certyfikat celu niezaufany | `ssl_verify_upstream_trusted_ca` |
| `--ssl-insecure` na stałe | maskuje prawdziwe problemy | tylko cele testowe |
| `--filter` zgłasza nieznaną flagę | w tej wersji nie istnieje | filtr jako argument pozycyjny |
| aplikacja odrzuca CA | przypinanie certyfikatu | nie do obejścia konfiguracją |
| port zajęty | pozostały proces | `ss -ltnp`, zatrzymaj po PID |
| sekrety w zapisie | zapis zawiera nagłówki i treść | maskowanie offline |
| `~/.mitmproxy` niezapisywalny | ograniczenie konta | `--set confdir=KATALOG` |
| `mitmproxy -r` kończy się „address already in use” | przegląd zapisu otwiera też port 8080 | `-n` (bez serwera pośrednika) |

## 10. Weryfikacja wyniku

1. `mitmproxy --version` wypisuje wersję 12.2.3.
2. Port nasłuchu otwarty: `ss -ltn | grep :PORT`.
3. Zapis niepusty: `test -s ruch.mitm`.
4. Liczba przepływów w zapisie: `mitmdump -nr ruch.mitm --set flow_detail=1 | wc -l`.
5. Sekrety zamaskowane w każdym zapisie, który opuszcza zadanie.
6. Brak procesów na portach zadania po zakończeniu pracy.

## 11. Scenariusze zleceń

### Scenariusz A: interaktywny podgląd ruchu aplikacji

1. Uruchom `mitmproxy` w tmux z `--listen-host 127.0.0.1` i `-w ruch.mitm`.
2. Skieruj aplikację na pośrednika (ustawienie proxy albo tryb odwrotny).
3. Zaufaj CA tylko w procesie klienta.
4. Przeglądaj przepływy w interfejsie, filtruj je według języka filtrów.
5. Zamknij interfejs, sprawdź, że port jest wolny.

### Scenariusz B: przegląd zapisu

1. Otwórz zapis: `mitmproxy -n -r ruch.mitm`.
2. Zawęź widok filtrem (na przykład `~m POST`).
3. Fragmenty do raportu wyeksportuj tekstem: `mitmdump -nr ruch.mitm --set flow_detail=3`.
4. Przed przekazaniem zamaskuj sekrety (przepis 5).

### Scenariusz C: zatrzymanie i zmiana żądania

1. Uruchom `mitmproxy` w tmux.
2. Ustaw zatrzymywanie żądań i edytuj wybrane żądanie w interfejsie przed wysłaniem.
3. Ponów żądanie po zmianie.
4. Skróty klawiszowe sprawdź w pomocy interfejsu, bo zależą od wersji.

### Scenariusz D: odwrotne proxy przed lokalną aplikacją

1. `mitmproxy --mode reverse:http://127.0.0.1:3000 -p 8080 -w ruch.mitm`.
2. Zmień w kliencie adres bazowy API na `http://127.0.0.1:8080`.
3. Klient nie potrzebuje ustawienia proxy.

### Scenariusz E: bez terminala interaktywnego

Użyj `mitmdump`, a zapis oglądaj później w `mitmproxy -n -r`.

## 12. Lista kontrolna

Przed uruchomieniem:

- [ ] terminal interaktywny (tmux),
- [ ] `--listen-host 127.0.0.1`,
- [ ] własny `--set confdir=KATALOG`,
- [ ] cel lokalny albo własny,
- [ ] zapis `-w` ustawiony, jeśli ruch ma być przejrzany później.

Po pracy:

- [ ] proces zatrzymany, port wolny,
- [ ] zapis zamaskowany lub usunięty,
- [ ] klucz `mitmproxy-ca.pem` nie opuścił zadania,
- [ ] ustalenia zapisane w raporcie.

## 13. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| przepływ (flow) | para żądanie i odpowiedź widziana przez pośrednika |
| zapis | plik z przepływami, opcje `-w` i `-r` |
| CA | urząd certyfikacji; tu własne CA pośrednika |
| pinning | przypinanie certyfikatu, odrzucanie obcego CA |
| tryb odwrotny | pośrednik udaje serwer docelowy |
| tmux | multiplekser terminala, w którym uruchamiasz interfejs |
| filtr | wyrażenie `~u`, `~m`, `~c` wybierające przepływy |
| addon | moduł Pythona rozszerzający pośrednika |

## 14. Łączenie z innymi programami

- `mitmdump`: ten sam silnik bez interfejsu, do skryptów i CI.
- `mitmweb`: ten sam silnik z panelem w przeglądarce.
- `curl`, `httpx`: klienci testowi; `jq`: analiza treści JSON z zapisów.
- `zap`: skan podatności tej samej aplikacji lokalnej.
- `testssl.sh`: konfiguracja TLS prawdziwego serwera.
- `tmux`: sesja dla interfejsu tekstowego.

## 15. Mapa: cel i opcja

| Cel | Opcja lub polecenie |
|---|---|
| podglądać ruch na żywo | `mitmproxy --listen-host 127.0.0.1 -p 8080` |
| zapisać ruch do pliku | `-w ruch.mitm` |
| przejrzeć zapis | `mitmproxy -n -r ruch.mitm` |
| udawać serwer docelowy | `--mode reverse:http://127.0.0.1:3000` |
| podmienić odpowiedź plikiem | `--map-local "\|regex-url\|ścieżka"` |
| dopisać nagłówek odpowiedzi | `--modify-headers "/~s/Nagłówek/wartość"` |
| dopisać nagłówek żądania | `--modify-headers "/~q/Nagłówek/wartość"` |
| zaufać CA celu | `--set ssl_verify_upstream_trusted_ca=cel.crt` |
| użyć własnego katalogu CA | `--set confdir=KATALOG` |
| załadować addon | `-s addon.py` |
| zapisać HAR | `--set hardump=plik.har` |
| odczytać zapis w skrypcie | `mitmdump -nr ruch.mitm --set flow_detail=3` |

## 16. Wzorce wywołań

Podgląd na żywo za zwykłym proxy:

```bash
mitmproxy --set confdir=$PWD/konf --listen-host 127.0.0.1 -p 8080
```

Podgląd z zapisem:

```bash
mitmproxy --set confdir=$PWD/konf --listen-host 127.0.0.1 -p 8080 -w ruch.mitm
```

Odwrotne proxy przed lokalną aplikacją:

```bash
mitmproxy --set confdir=$PWD/konf --listen-host 127.0.0.1 -p 8080 --mode reverse:http://127.0.0.1:3000 -w ruch.mitm
```

Przegląd zapisu:

```bash
mitmproxy --set confdir=$PWD/konf -n -r ruch.mitm
```

Klient łączący się przez zwykłe proxy, z zaufaniem CA:

```bash
curl -x http://127.0.0.1:8080 --cacert $PWD/konf/mitmproxy-ca-cert.pem https://127.0.0.1:10061/dane.json
```

## 17. Addony skrótem

Addon to moduł Pythona ładowany opcją `-s`. Funkcje o zastrzeżonych nazwach wywołuje pośrednik:

| Hook | Kiedy |
|---|---|
| `request(flow)` | żądanie odebrane od klienta, przed wysłaniem do serwera |
| `response(flow)` | odpowiedź odebrana od serwera, przed wysłaniem do klienta |
| `error(flow)` | błąd połączenia |
| `load(loader)` | inicjalizacja i rejestracja własnych opcji |
| `running()` | pośrednik gotowy |
| `done()` | zamknięcie pośrednika |
| `websocket_message(flow)` | wiadomość WebSocket |

Flagę `-s` można powtórzyć; addony wykonują się w kolejności podania. Gotowy addon maskujący sekrety leży
w `scripts/maskuj.py` i służy do pracy offline na kopii zapisu.

## 18. Pomiary

Sprawdzone 02.10.2026 dla wspólnego silnika rodziny:

| Element | Wynik |
|---|---|
| start pośrednika | około 0,9 s |
| odwrotne proxy, HTTP i HTTPS na tym samym porcie | oba 200 |
| `curl` bez zaufania CA | kod 60 |
| cel z certyfikatem samopodpisanym bez wskazania CA | 502 |
| cel z `ssl_verify_upstream_trusted_ca` | 200 |
| HAR | format 1.2, `log.creator.name` równe `mitmproxy` |

## 19. Szablon notatki z przeglądu ruchu

Dla każdego ustalenia zapisz wpis w tej samej kolejności pól:

1. Adres i metoda żądania.
2. Kod odpowiedzi i czas.
3. Nagłówki istotne dla ustalenia (bez wartości sekretów).
4. Co zaobserwowano: brakujący nagłówek, nieoczekiwane pole, zbędne wywołanie.
5. Wniosek i rekomendowana zmiana w aplikacji.

Zasady notatki:

- nie wklejaj tokenów, ciasteczek ani danych osobowych, wskaż tylko ich lokalizację,
- opisuj tylko to, co widać w przepływie,
- jedno ustalenie to jeden wpis,
- zapis ruchu przechowuj w katalogu zadania i usuń po pracy.

## 20. Decyzje przy niejednoznacznej sytuacji

| Sytuacja | Decyzja |
|---|---|
| klient nie obsługuje ustawienia proxy | tryb odwrotny i zmiana adresu bazowego |
| aplikacja odrzuca CA | przypinanie certyfikatu; nie obchodź konfiguracją |
| ruch ma opuścić zadanie | najpierw maskowanie offline |
| praca bez terminala interaktywnego | `mitmdump` |
| potrzeba pokazania ruchu człowiekowi w przeglądarce | `mitmweb` |
| cel z certyfikatem samopodpisanym | `ssl_verify_upstream_trusted_ca`, nie `--ssl-insecure` na stałe |

## 20a. Ustawianie zaufania CA w klientach

Klient musi ufać CA pośrednika w swoim procesie. Sposób zależy od klienta:

| Klient | Jak ufać CA |
|---|---|
| `curl` | `--cacert $K/mitmproxy-ca-cert.pem` |
| Python (`requests`) | zmienna `REQUESTS_CA_BUNDLE` wskazująca `mitmproxy-ca-cert.pem` |
| Python (biblioteka `ssl`) | zmienna `SSL_CERT_FILE` |
| Node | zmienna `NODE_EXTRA_CA_CERTS` |
| aplikacja z przypinaniem certyfikatu | nie do obejścia konfiguracją |

Zasady:

1. Ustawiaj zaufanie wyłącznie w procesie testowanym, przez zmienną środowiskową albo opcję programu.
2. Nie dodawaj CA do magazynu certyfikatów systemu.
3. Po pracy usuń katalog `konf`, jeśli został utworzony w zadaniu.
4. Błąd certyfikatu u klienta (`curl` kod 60) po starcie pośrednika oznacza brak zaufania do CA, a nie awarię.

## 20b. Diagnoza braku ruchu w interfejsie

1. Klient nie ma ustawionego `-x http://127.0.0.1:PORT`. Poza trybem `transparent` pośrednik nie
   przechwytuje ruchu systemowego.
2. Port nasłuchu jest zajęty: `ss -ltn | grep PORT` przed startem.
3. Klient odrzuca połączenie z powodu niezaufanego CA.
4. Aplikacja używa przypinania certyfikatu.
5. Cel jest dostępny tylko przez inny adres niż ten, który podał klient; w trybie odwrotnym sprawdź adres w
   `--mode reverse:`.
6. Filtr w widoku ukrywa przepływy; usuń filtr i sprawdź listę ponownie.

## 21. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/filtry-tryby-i-certyfikaty.md` | gdy trzeba złożyć filtr, wybrać tryb, ustawić zaufanie CA albo zdiagnozować brak ruchu |
| `scripts/nagraj-przeplyw.sh` | gdy potrzebujesz jednego zapisanego przepływu HTTPS do przeglądu (przepisy 3 do 5) |
| `scripts/przygotuj-cel.sh` | gdy potrzebujesz lokalnego celu HTTPS z certyfikatem samopodpisanym |
| `scripts/cel-https.py` | gdy `przygotuj-cel.sh` ma uruchomić serwer celu (wywołuje go automatycznie) |
| `scripts/czekaj-na-port.sh` | gdy po starcie procesu w tle trzeba poczekać na otwarcie portu |
| `scripts/maskuj.py` | gdy zapis ma opuścić zadanie bez sekretów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mitmproxy` · danaco-id-0072 · plik `SKILL.md`
