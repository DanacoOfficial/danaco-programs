---
name: syncthing
description: Syncthing — synchronizacja plików między urządzeniami bez chmury pośredniczącej (peer-to-peer, szyfrowane połączenia bezpośrednie). Sięgaj po ten skill, gdy klient pyta o synchronizację katalogów między swoimi maszynami/serwerami bez usługi trzeciej strony (Dropbox/OneDrive), albo gdy trzeba przygotować gotową konfigurację (config.xml, urządzenia, foldery, wzorce ignorowania) do wdrożenia u klienta. W piaskownicy agenta Nexusa prawdziwa synchronizacja P2P między urządzeniami NIE JEST możliwa (port synchronizacji i discovery są poza dozwolonymi 80/443) — realny zakres pracy to generowanie i weryfikacja konfiguracji, oraz obsługa REST API/CLI lokalnej, jednorazowej instancji.
license: MPL-2.0 (Mozilla Public License 2.0) — bez ograniczeń użycia komercyjnego.
---

# syncthing — synchronizacja plików bez chmury pośredniczącej

## 1. Do czego służy i kiedy sięgać

Syncthing synchronizuje wskazane foldery między dwoma lub więcej urządzeniami przez połączenie
bezpośrednie (P2P), szyfrowane, bez pośredniczącego serwera przechowującego kopię danych (w
przeciwieństwie do Dropbox/OneDrive/Google Drive) — dane klienta nigdy nie trafiają na serwer trzeciej
strony, tylko między jego własnymi urządzeniami. Każde urządzenie ma unikalny **Device ID** (odcisk
klucza kryptograficznego) używany do parowania, a każdy folder ma niezależną konfigurację (tryb
send/receive, wzorce ignorowania, wersjonowanie zmian).

**Mocne strony:**
- Brak zależności od usługi chmurowej trzeciej strony — istotne dla klientów z wymogami
  bezpieczeństwa/prywatności danych (dane nigdy nie opuszczają infrastruktury klienta).
- Konfiguracja w pełni deklaratywna (`config.xml`) i programowalna przez **REST API** oraz **CLI**
  (`syncthing cli`) — łatwa automatyzacja bez klikania w interfejsie webowym.
- Wersjonowanie zmian plików (kilka strategii: kosz, prosty, "staggered", zewnętrzne polecenie).
- Działa jako zwykły proces użytkownika, bez uprawnień administracyjnych.

**Kiedy NIE używać i czym zastąpić:**
- Jednorazowe kopiowanie/synchronizacja plików między serwerem a stacją roboczą w ramach JEDNEGO
  zadania agenta — `rsync`/`scp`, znacznie prostsze dla zadania jednorazowego bez potrzeby trwałego
  demona nasłuchującego.
- Współdzielenie plików z wieloma anonimowymi odbiorcami przez internet (publiczny link) — to zupełnie
  inny model (Syncthing wymaga jawnego sparowania Device ID, nie generuje publicznych linków).
- Backup wersjonowany z pełną historią jak w systemie kontroli wersji — `git`/`git-lfs` dla kodu i
  małych plików tekstowych, Syncthing to synchronizacja NA BIEŻĄCO, nie system commitów.

## 2. Uruchamianie na serwerze Nexusa i warunki pracy agenta

```
syncthing --version
# syncthing v1.29.5 "Gold Grasshopper" (go1.25.0 linux-amd64) ...
```

Polecenie `syncthing` jest w `PATH` przez `/usr/bin/syncthing` (odmiennie od starszych
wersji, obecne binarium używa frameworka poleceń z jawnymi podkomendami — **nie da się uruchomić
samego `syncthing --config=...` bez podkomendy**, patrz sekcja 3). Agent Nexusa uruchamia go przez
`run_program` w piaskownicy zadania.

**Sieć:** domyślny port synchronizacji to **22000 (TCP/UDP)**, wykrywanie lokalne **21027 UDP**,
wykrywanie globalne i przekaźniki – serwery projektu w internecie. W ograniczonych środowiskach
wykonawczych agenta (np. `run_program`, ruch wychodzący tylko 80/443 przez pośrednika) połączenie z
urządzeniem klienta w internecie nie jest możliwe. Na samym serwerze (konto admin, 01.10.2026)
dwie instancje na pętli `127.0.0.1` łączą się i synchronizują poprawnie (przepis 4.14) – tak testuj
konfigurację, wersjonowanie i konflikty przed przekazaniem klientowi. Program pochodzi z pakietu
systemowego (`/usr/bin/syncthing`, pakiet `syncthing`), nie z `/danaco-nexus/danaco-programs`.

Program pracuje bez okna (interfejs to strona WWW podawana przez wbudowany serwer HTTP, nie GUI
natywne) — zawsze uruchamiaj z `--gui-address=127.0.0.1:PORT_WYSOKI`, `--no-browser` (nie próbuj
otwierać przeglądarki) i zawsze zatrzymaj proces (`kill`) przed końcem zadania.

## 3. Przegląd podkomend (framework poleceń, nie płaskie flagi)

| Podkomenda | Działanie |
|---|---|
| `generate` | generuje klucz, certyfikat i `config.xml`, KOŃCZY proces (nie uruchamia serwera) |
| `serve` | uruchamia właściwy proces Syncthing (serwer synchronizacji + GUI/API) |
| `cli` | klient wiersza poleceń do już DZIAŁAJĄCEJ instancji (`show`, `config`, `operations` itd.) |
| `decrypt` | odszyfrowuje/weryfikuje zaszyfrowany folder (funkcja zaawansowana, poza zakresem tego skilla) |
| `install-completions` | generuje uzupełnianie poleceń dla powłoki |

**Potwierdzona pułapka: `--config` samo w sobie nie wystarcza dla `serve`** — komunikat `either both
or none of --config and --data must be given, use --home to set both at once`. Zawsze używaj
`--home=KATALOG` (ustawia jednocześnie config+dane) zamiast próbować `--config` w oderwaniu, chyba że
świadomie chcesz OSOBNYCH katalogów na konfigurację i dane (wtedy podaj OBA: `--config` i `--data`).

## 4. Przepisy krok po kroku (przetestowane na ns341156)

Próby w `~/tmp/skille-proby/syncthing/`, `syncthing v1.29.5`.

### 4.1 Wersja i pomoc
```
syncthing --version
syncthing --help
```
**Wynik próby:** pełna wersja z datą buildu i platformą, 0,01–0,03 s; pięć podkomend potwierdzonych
(tabela w sekcji 3).

### 4.2 Generowanie konfiguracji z hasłem GUI od razu
```
syncthing generate --home="$PWD/config" --no-default-folder --gui-user=admin \
  --gui-password=nexus12345
```
**Wynik próby:** 0,05 s, log potwierdza wygenerowanie klucza ECDSA, certyfikatu, konkretny **Device
ID** (format `XXXXXXX-XXXXXXX-...` w grupach po 7 znaków, suma kontrolna Base32 klucza publicznego),
`We will skip creation of a default folder on first start` (dzięki `--no-default-folder`), oraz
potwierdzenie ustawienia loginu/hasła GUI. Katalog `config/` (uprawnienia `700`, poprawnie
zawężone) zawiera `config.xml`, `cert.pem`, `key.pem`.

### 4.3 Uruchomienie serwera na własnym porcie GUI
```bash
syncthing serve --home="$PWD/config" --gui-address=127.0.0.1:18384 --no-browser \
  --no-restart --skip-port-probing &
```
**Wynik próby:** serwer wystartował poprawnie (potwierdzone kolejnymi żądaniami HTTP niżej).
`--skip-port-probing` wyłącza próbę automatycznego znalezienia wolnych portów synchronizacji/
discovery przy pierwszym starcie — szybszy, bardziej przewidywalny start w piaskownicy, gdzie i tak
te porty nie będą używane.

### 4.4 Endpoint zdrowia bez uwierzytelniania
```
curl -s http://127.0.0.1:18384/rest/noauth/health
```
**Wynik próby:** natychmiastowe, `{"status": "OK"}` — jedyny endpoint REST API dostępny BEZ klucza
API, przydatny jako prosty "czy proces żyje" bez potrzeby wyciągania sekretu z configu.

### 4.5 Status systemu przez REST API z kluczem
```bash
API_KEY=$(grep -oP '(?<=<apikey>)[^<]+' config/config.xml)
curl -s -H "X-API-Key: $API_KEY" http://127.0.0.1:18384/rest/system/status
```
**Wynik próby:** poprawny JSON ze szczegółami procesu (`alloc` — pamięć, `connectionServiceStatus` —
status nasłuchu na poszczególnych protokołach/portach, w tym `quic://0.0.0.0:22000` widoczny jako
skonfigurowany, choć w piaskownicy nieosiągalny z zewnątrz). Klucz API jest w `config.xml` w
elemencie `<apikey>` — 32 znaki, wygenerowany automatycznie przy `generate`.

### 4.6 Interfejs CLI do działającej instancji
```bash
syncthing cli --gui-address=127.0.0.1:18384 --gui-apikey="$API_KEY" show system
syncthing cli --gui-address=127.0.0.1:18384 --gui-apikey="$API_KEY" config folders list
```
**Wynik próby:** `show system` zwraca te same dane co REST API bezpośrednio (CLI to wygodna nakładka
na te same wywołania), `config folders list` zwraca pustą listę (zgodnie z `--no-default-folder` przy
generowaniu — żaden folder nie został jeszcze skonfigurowany). **Potwierdzona pułapka:** CLI wymaga
OBU flag `--gui-address` ORAZ `--gui-apikey` razem — podanie tylko jednej daje błąd `Both
--gui-address and --gui-apikey should be specified`.

### 4.7 Zatrzymanie procesu
```bash
kill $SPID
wait $SPID
```
**Wynik próby:** czyste zamknięcie, żaden proces-widmo nie pozostał (`ps aux` po zakończeniu — puste).
Zawsze kończ tym krokiem każde zadanie uruchamiające Syncthing w piaskownicy.

### 4.8 Struktura wygenerowanego `config.xml` (fragment bez sekretów)

```xml
<gui enabled="true" tls="false" ...>
    <address>127.0.0.1:8384</address>
</gui>
<address>dynamic</address>
```
**Wynik próby:** `grep` po fragmentach configu (bez wypisywania kluczy/certyfikatów) potwierdza
strukturę: sekcja `<gui>` z adresem nasłuchu interfejsu webowego (nadpisana przez `--gui-address` w
przepisie 4.3), oraz `<address>dynamic</address>` w sekcjach nasłuchu synchronizacji — wartość
`dynamic` oznacza automatyczny dobór adresu/portu synchronizacji, którego w piaskownicy i tak nie da
się wykorzystać (sekcja 2), ale który jest poprawnie generowany do PÓŹNIEJSZEGO wdrożenia przez
klienta na infrastrukturze bez tego ograniczenia.

### 4.9 REST `/rest/system/version` — informacje o wydaniu bez pełnego statusu
```bash
curl -s -H "X-API-Key: $API_KEY" http://127.0.0.1:18390/rest/system/version
```
**Wynik próby:** JSON zwięzły w porównaniu do `/rest/system/status` (przepis 4.5): `"version":
"v1.29.5"`, `"codename": "Gold Grasshopper"`, `"longVersion"` z pełnym łańcuchem budowy (`go1.25.0
linux-amd64 debian@debian 2026-...`), `"arch": "amd64"` — właściwy, lekki endpoint gdy interesuje
TYLKO wersja (np. sprawdzenie zgodności przed API call zależnym od konkretnej wersji), bez pobierania
całego, cięższego obiektu statusu systemu.

### 4.10 Potwierdzona pułapka nazw flag przy `config folders add`, i poprawne wywołanie
```bash
syncthing cli config folders add --folder-id=testowy --folder-label="Testowy" -p ŚCIEŻKA   # BŁĄD
syncthing cli config folders add --id=testowy --label="Testowy" --path=ŚCIEŻKA              # OK
```
**Wynik próby:** pierwsza, intuicyjna próba (nazwy flag przez analogię do innych narzędzi) dała
`error: flag provided but not defined: -folder-id`; POPRAWNE nazwy potwierdzone przez `--help` tej
konkretnej podkomendy to **`--id`**, `--label`, `--path` (bez przedrostka `folder-`) — drugie
wywołanie zakończyło się sukcesem bez błędu. Ta sama zasada co przy `phpactor` (skill
`php-narzedzia-jakosci`) — zawsze sprawdzaj `--help` KONKRETNEJ podkomendy zamiast zakładać nazwę
flagi przez analogię.

### 4.11 Weryfikacja dodanego folderu przez `config folders list`
```bash
syncthing cli --gui-address=127.0.0.1:18391 --gui-apikey="$API_KEY" config folders list
```
**Wynik próby:** `testowy` — dokładnie identyfikator folderu dodanego w przepisie 4.10, w miejscu
gdzie WCZEŚNIEJ (przepis 4.6, świeża instancja z `--no-default-folder`) to samo polecenie zwracało
pustą listę — potwierdza pełny, działający cykl: dodanie przez CLI faktycznie zmienia stan
konfiguracji odczytywalny natychmiast przez to samo (albo inne) polecenie CLI/REST.

### 4.12 `config devices list` — własne urządzenie widoczne od razu
```bash
syncthing cli --gui-address=127.0.0.1:18391 --gui-apikey="$API_KEY" config devices list
```
**Wynik próby:** jeden wpis — pełny **Device ID** instancji w standardowym formacie (grupy po 7
znaków rozdzielone myślnikami, ta sama wartość co w logu `generate`, przepis 4.2) — instancja
Syncthing zawsze zna WŁASNY identyfikator jako punkt odniesienia, nawet bez skonfigurowania
JAKIEGOKOLWIEK zdalnego urządzenia do synchronizacji — przydatne do zaprogramowanego odczytania ID
własnej instancji (np. do przekazania klientowi do sparowania z jego urządzeniem) bez parsowania
logu tekstowego.

### 4.13 `syncthing --paths` — domyślne lokalizacje bez jawnego `--home`
```bash
syncthing --paths
```
**Wynik próby:** pełna lista domyślnych ścieżek UŻYWANYCH GDYBY nie podano `--home` jawnie (jak we
wszystkich innych przepisach tej sekcji): `Configuration file:
~/.local/state/syncthing/config.xml`, klucze/certyfikaty urządzenia, klucze/certyfikaty HTTPS GUI
osobno, `Database location: .../index-v0.14.0.db` — przydatne przy DIAGNOZOWANIU instalacji
klienta uruchomionej BEZ jawnego `--home` (typowy przypadek instalacji systemowej/usługi), żeby
wiedzieć, gdzie szukać plików konfiguracji/logów bez zgadywania.

### 4.14 Pełna synchronizacja na jednej maszynie: dwie instancje na pętli 127.0.0.1

Transfer P2P DA SIĘ przetestować na serwerze bez sieci zewnętrznej – dwie instancje z osobnymi
`--home`, nasłuch tylko na `127.0.0.1`, bez discovery, przekaźników i NAT. Gotowy skrypt:

```bash
python3 /danaco-nexus/danaco-programs/katalog/skille/syncthing/references/para_lokalna.py $TMPDIR/stp --zostaw
# A: 3RYNUJV  B: HKQK37R
# polaczone: 127.0.0.1:22000 tcp-server
# pozostawione; klucz API w …/stp/klucz-api PID: […]
```
Co robi (wszystko przez REST API, klucz losowy przekazany `--gui-apikey`, zapisany z prawami 600,
nigdy na ekran): `generate --no-default-folder` dla A i B → `serve` z GUI na 8384/8385 →
`PATCH /rest/config/options` (`listenAddresses: ["tcp://127.0.0.1:22101"]`,
`globalAnnounceEnabled/localAnnounceEnabled/relaysEnabled/natEnabled: false`, `urAccepted: -1`) →
`PUT /rest/config/devices/<ID drugiego>` z adresem `tcp://127.0.0.1:<port drugiego>` →
`PUT /rest/config/folders/wspolny` (ten sam `id` po obu stronach, oba urządzenia na liście) →
czekanie na `GET /rest/system/connections` → `connected: true`.

Sprawdzone: plik 5 MB z `/dev/urandom` i plik tekstowy w podkatalogu przeszły z A do B, sumy
SHA-256 zgodne (`13c40aee1c2e0de4…` po obu stronach). W logu: `Established secure connection …
TLS1.3-TLS_AES_128_GCM_SHA256/LAN`. Zmiana `listenAddresses` działa bez restartu – w logu
`TCP listener ([::]:22000) shutting down`, `ss -ltnp` pokazuje tylko `127.0.0.1:22101/22102`.
Uwaga: w adresie połączenia widać lokalny port wychodzący (tu `22000`) – to nie nasłuch.

### 4.15 Opóźnienie: obserwator plików czeka 10 s – wymuszenie skanu

Zmierzone na parze z 4.14:

| Sposób | Czas pojawienia się pliku u drugiej strony |
|---|---|
| sam obserwator (`fsWatcherEnabled: true`, domyślne `fsWatcherDelayS: 10`) | 10,2 s |
| zapis + `POST /rest/db/scan?folder=wspolny&sub=f3.txt` | 0,2 s |

W skryptach, które zapisują plik i od razu oczekują go po drugiej stronie, zawsze wywołuj skan
(`sub=` zawęża do jednej ścieżki). Bez obserwatora (inotify niedostępny) obowiązuje
`rescanIntervalS` – domyślnie 3600 s.

### 4.16 Wersjonowanie po stronie odbiorcy

```bash
curl -s -X PATCH -H "X-API-Key: $(cat $TMPDIR/stp/klucz-api)" \
  http://127.0.0.1:8385/rest/config/folders/wspolny \
  -d '{"versioning":{"type":"simple","params":{"keep":"5"},"cleanupIntervalS":3600}}'
```
Po zmianie `f1.txt` i usunięciu `f2.txt` na A, na B w `.stversions/` pojawiły się
`f1~20261001-231530.txt` i `f2~20261001-231534.txt` (stare wersje z sygnaturą czasu), a w folderze
roboczym B – nowa treść `f1.txt` i brak `f2.txt`. Wersjonowanie chroni tylko przed zmianami
przychodzącymi z INNYCH urządzeń – lokalne nadpisanie na B nie trafia do `.stversions`. Typy:
`trashcan` (kosz z `cleanoutDays`), `simple` (N wersji), `staggered` (rzednięcie w czasie),
`external` (własne polecenie).

### 4.17 Konflikty: równoczesna zmiana tego samego pliku

Próba: `POST /rest/system/pause?device=<B>` na A, zapis `f3.txt` różnej treści po obu stronach
(B później), skan, `POST /rest/system/resume`. Po 10 s po obu stronach: `f3.txt` z treścią
„wersja B dłuższa” (nowszy czas modyfikacji wygrywa) oraz
`f3.sync-conflict-20261001-231542-HKQK37R.txt` z treścią „wersja A”. Żadna wersja nie ginie, ale
konflikt trzeba rozstrzygnąć ręcznie: wyszukaj `find . -name '*.sync-conflict-*'`, porównaj
(`diff`), połącz, usuń kopię konfliktu. Dla folderów z jednym źródłem prawdy (np. eksport z
programu księgowego) ustaw `type: sendonly` na źródle i `receiveonly` u odbiorców – konfliktów wtedy
nie ma, a zmiany lokalne odbiorcy widać jako „Local Additions” (`POST /rest/db/revert` je cofa).

### 4.18 Zatrzymanie instancji bez `kill`

```bash
curl -s -X POST -H "X-API-Key: $(cat $TMPDIR/stp/klucz-api)" http://127.0.0.1:8384/rest/system/shutdown
```
`syncthing serve` startuje proces nadzorujący i proces roboczy (dwa PID) – `kill` samego PID
zwróconego przez powłokę może zostawić proces roboczy. `/rest/system/shutdown` zamyka oba; po
3 s `ss -ltnp | grep syncthing` i `pgrep -a syncthing` puste (sprawdzone).

## 5. Jakość, wydajność, limity, pułapki

- **Synchronizacja z urządzeniem w internecie** wymaga portu 22000 lub przekaźników – w
  ograniczonej piaskownicy niedostępna; lokalnie test pary na pętli (przepis 4.14) działa.
- **Opóźnienie 10 s obserwatora** (przepis 4.15) – w automatyzacji wymuszaj skan.
- **`.stfolder`** – znacznik w katalogu folderu; jego brak (np. odmontowany dysk) zatrzymuje folder
  z błędem „folder marker missing” zamiast usuwać pliki u innych – nie kasuj go.
- **`--home` zamiast osobnych `--config`/`--data`** (sekcja 3) — najczęstsza pułapka przy pierwszym
  kontakcie z tą wersją narzędzia (starsze wersje/dokumentacja mogły sugerować `--config` samodzielnie).
- **CLI wymaga obu flag naraz** (przepis 4.6) — `--gui-address` i `--gui-apikey` zawsze razem.
- **Endpoint `/rest/noauth/health`** to jedyny bezpieczny sposób sprawdzenia żywotności procesu bez
  wyciągania klucza API z configu — użyj go w prostych skryptach monitorujących zamiast parsować XML
  tylko po to, żeby sprawdzić "czy proces odpowiada".
- **Wydajność:** generowanie configu i start serwera to kwestia pojedynczych sekund — lekki proces
  przy braku aktywnej synchronizacji (bez sparowanych urządzeń serwer głównie nasłuchuje bezczynnie).

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **`curl`/`jq`** — cała automatyzacja REST API opiera się na tej parze (parsowanie JSON odpowiedzi).
- **`rsync`** — gdy zadanie faktycznie wymaga jednorazowego, natychmiastowego przeniesienia plików w
  RAMACH tego samego zadania agenta (nie trwałej synchronizacji), to właściwy, prostszy wybór zamiast
  stawiania i konfigurowania demona Syncthing.
- **Weryfikacja wygenerowanej konfiguracji przed przekazaniem klientowi:** `grep -oP
  "(?<=<device id=\")[^\"]+" config.xml` (lista sparowanych urządzeń), sprawdzenie struktury
  `<folder>` (ścieżka, typ `sendreceive`/`sendonly`/`receiveonly`, wzorce `.stignore`) przed
  wdrożeniem na docelowej infrastrukturze klienta.
- **Dokumentacja dla klienta:** Device ID wygenerowany przez agenta (przepis 4.2) to informacja,
  którą klient wpisuje na SWOIM drugim urządzeniu, żeby sparować węzły — agent może przygotować ten
  identyfikator i instrukcję parowania jako gotowy materiał, nawet bez możliwości przetestowania
  samego transferu w piaskownicy.

Dla materiału przekazywanego klientowi: nigdy nie dołączaj do dokumentacji/przekazania samego pliku
`config.xml` wygenerowanego w piaskownicy testowej (zawiera prywatny klucz i certyfikat, `key.pem`
w katalogu configu ma uprawnienia `600` nie bez powodu) — Device ID (publiczny odcisk) tak, klucz
prywatny nigdy — to samo zresztą dotyczy klucza API GUI, traktuj go jak każdy inny sekret usługowy.

## Checklista

- [ ] Instancja z `--home`, GUI tylko na `127.0.0.1`, klucz API poza ekranem i dokumentacją.
- [ ] Folder: ten sam `id` po obu stronach, właściwy `type` (sendonly/receiveonly przy jednym źródle).
- [ ] `.stignore` dla plików tymczasowych i wyników pracy; wersjonowanie u odbiorców.
- [ ] Test na parze lokalnej (4.14): transfer, sumy SHA-256, wersje, konflikty.
- [ ] Klientowi przekazywany tylko Device ID i instrukcja – nigdy `config.xml`/`key.pem`.
- [ ] Instancje testowe zatrzymane przez `/rest/system/shutdown`, katalogi testowe usunięte.

## Ścieżka nauki

1. Przepisy 4.1–4.7 – generowanie, uruchomienie, REST, zatrzymanie.
2. Przepisy 4.10–4.13 – foldery i urządzenia z CLI.
3. Przepisy 4.14–4.15 – para lokalna i opóźnienia.
4. Przepisy 4.16–4.18 – wersje, konflikty, sprzątanie.

## 7. Licencja

Syncthing jest na licencji **Mozilla Public License 2.0** — pozwala na użycie komercyjne;
modyfikacje plików źródłowych samego Syncthing podlegają warunkom udostępnienia tych zmian na tej
samej licencji, co nie dotyczy danych klienta synchronizowanych za jego pomocą.
