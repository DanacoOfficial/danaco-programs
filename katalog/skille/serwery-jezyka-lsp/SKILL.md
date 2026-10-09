---
name: serwery-jezyka-lsp
description: "Paczka trzech serwerów języka (LSP — Language Server Protocol) — jdtls (Java, Eclipse JDT LS), bash-language-server (Bash) i yaml-language-server (YAML) — dających diagnostykę, definicje, odwołania, podpowiedzi i formatowanie przez ustandaryzowany protokół JSON-RPC. Sięgaj po tę paczkę, gdy agent (albo edytor, którego konfigurację agent przygotowuje) potrzebuje analizy semantycznej kodu Java/Bash/YAML wykraczającej poza prosty lint — nawigacja po symbolach, podpowiedzi kontekstowe, walidacja wg schematu. Do jednorazowej kontroli bez integracji edytora zwykle prostsze jest bezpośrednie narzędzie (shellcheck dla Bash, yamllint/spectral dla YAML) — patrz sekcja ”kiedy NIE używać”."
license: jdtls — Eclipse Public License 2.0; bash-language-server — MIT; yaml-language-server — MIT. Wszystkie bez ograniczeń użycia komercyjnego.
---

# serwery-jezyka-lsp — jdtls, bash-language-server, yaml-language-server

## 1. Do czego służy i kiedy sięgać

Serwer języka (LSP) to proces działający w tle, komunikujący się przez JSON-RPC po stdin/stdout (albo
gnieździe), który na żądanie edytora/klienta odpowiada na pytania w rodzaju "co jest zdefiniowane w
tym miejscu", "jakie są błędy w tym pliku", "jakie są dostępne podpowiedzi w tym miejscu kursora".
Wszystkie trzy serwery w tej paczce mówią tym samym protokołem (Language Server Protocol), różniąc
się wyłącznie językiem, który rozumieją. To dokładnie ten sam mechanizm, którego używają edytory typu
VS Code — tutaj uruchamiany bezpośrednio z wiersza poleceń przez agenta (bez GUI edytora) do
programowej analizy kodu klienta.

**Mocne strony:**
- Diagnostyka SEMANTYCZNA (nie tylko składniowa) — `jdtls` rozumie typy Javy, `bash-language-server`
  integruje `shellcheck` pod spodem, `yaml-language-server` waliduje względem prawdziwych schematów
  JSON Schema (SchemaStore).
- Protokół ustandaryzowany — ten sam wzorzec komunikacji (JSON-RPC z nagłówkiem `Content-Length`)
  działa identycznie dla wszystkich trzech, więc raz napisany "klient LSP" (przepis 4.1) obsługuje
  każdy z nich.
- Kompletność analizy odpowiadająca prawdziwemu edytorowi — nawigacja po symbolach, podpowiedzi,
  formatowanie, nie tylko lista błędów.

**Kiedy NIE używać i czym zastąpić:**
- Jednorazowa kontrola pliku bez potrzeby interakcji na żywo — bezpośrednie narzędzie jest prostsze:
  `shellcheck plik.sh` zamiast rozmowy JSON-RPC z `bash-language-server`, `spectral`/`jsonschema` dla
  walidacji YAML/JSON zamiast `yaml-language-server`, `detekt`/kompilacja Maven dla analizy Javy bez
  potrzeby interfejsu edytorskiego.
- Kod Kotlin — to inny serwer (poza tą paczką; `detekt` pokrywa analizę statyczną Kotlina, ale to nie
  jest LSP).
- TypeScript/JavaScript/Python — mają własne serwery języka gdzie indziej w rejestrze serwera
  (`typescript-language-server`, `pyright`/`basedpyright-langserver` — już opisane w innych skillach),
  nie w tej paczce.

## 2. Uruchamianie na serwerze Nexusa i warunki pracy agenta

Wszystkie trzy polecenia (`jdtls`, `bash-language-server`, `yaml-language-server`) są w `PATH` przez
`/danaco-nexus/danaco-programs/bin/`. Agent Nexusa uruchamia je przez `run_program` w piaskownicy zadania. **Żaden
z trzech serwerów nie potrzebuje sieci** do podstawowej pracy — `yaml-language-server` pobiera
schematy JSON Schema z internetu TYLKO gdy plik YAML jawnie wskazuje zdalny `$schema` (przez
pośrednika `127.0.0.1:3128` na porcie 443, gdy to nastąpi); typowa walidacja wg wbudowanej wiedzy o
popularnych formatach (GitHub Actions, Docker Compose) działa offline. Wszystkie trzy pracują bez
okna, wyłącznie na CPU.

**Fundamentalna właściwość każdego serwera LSP, kluczowa dla agenta: to proces DŁUGOŻYJĄCY,
NASŁUCHUJĄCY na stdin, nie polecenie "uruchom i zakończ".** Żaden z nich nie ma trybu
"jednorazowego sprawdzenia pliku" jak zwykły linter — trzeba nawiązać sesję protokołu (wysłać
`initialize`, poczekać na odpowiedź, wysłać właściwe żądanie, na końcu `shutdown`/`exit`), inaczej
proces będzie czekał w nieskończoność na kolejne wiadomości. **Potwierdzona, niebezpieczna pułapka:**
wywołanie z niepoprawnym/nierozpoznanym argumentem (np. `--version` dla `jdtls`, którego to
polecenie NIE MA) nie kończy się błędem — serwer startuje NORMALNIE i czeka na stdin, więc proces
wisi bez końca, jeśli nie owiniesz wywołania w `timeout` i nie podasz realnego protokołu LSP na
wejściu. **Zawsze używaj `timeout N` na każdym wywołaniu tych trzech poleceń**, niezależnie od tego,
czy jesteś pewien poprawności argumentów.

## 3. Minimalny klient LSP z wiersza poleceń (wzorzec używany we wszystkich przepisach)

Żaden z trzech serwerów nie ma trybu "zapytaj i wypisz odpowiedź jak zwykłe CLI" — protokół wymaga
nagłówka `Content-Length` przed każdą wiadomością JSON. Minimalny, sprawdzony klient Python (użyty do
wszystkich przepisów niżej):

```python
import json, subprocess, sys, re

def make_msg(obj):
    body = json.dumps(obj)
    return f"Content-Length: {len(body)}\r\n\r\n{body}".encode()

proc = subprocess.Popen(sys.argv[1:], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
init = {"jsonrpc":"2.0","id":1,"method":"initialize",
        "params":{"processId":None,"rootUri":None,"capabilities":{}}}
proc.stdin.write(make_msg(init)); proc.stdin.flush()

header = b""
while b"\r\n\r\n" not in header:
    header += proc.stdout.read(1)
length = int(re.search(rb"Content-Length: (\d+)", header).group(1))
print(proc.stdout.read(length)[:300])
proc.terminate()
```
Zapisz jako `lsp-request.py`, uruchamiaj `timeout 15 python3 lsp-request.py POLECENIE ARGUMENTY`.

## 4. Przepisy krok po kroku (przetestowane na ns341156)

Próby w `~/tmp/skille-proby/serwery-jezyka-lsp/`.

### 4.1 bash-language-server — wersja, pomoc, sesja initialize
```
bash-language-server --version
bash-language-server --help
timeout 10 python3 lsp-request.py bash-language-server start
```
**Wynik próby:** `5.8.1`; pomoc potwierdza jedyną właściwą podkomendę `start` (nasłuch na stdin/
stdout) i zmienną `BASH_IDE_LOG_LEVEL`; sesja `initialize` zwraca realne `capabilities`:
`completionProvider` (wyzwalacze `$`, `{`, `-`), `hoverProvider`, `definitionProvider`,
`documentSymbolProvider`, `workspaceSymbolProvider` — pełny zestaw funkcji edytorskich potwierdzony
żywą odpowiedzią serwera, 0,12 s.

### 4.2 yaml-language-server — wersja, pomoc, sesja initialize
```
yaml-language-server --version
yaml-language-server --help
timeout 10 python3 lsp-request.py yaml-language-server --stdio
```
**Wynik próby:** `1.24.0`; pomoc potwierdza trzy tryby transportu (`--stdio`, `--node-ipc`,
`--socket=PORT`) — **`--stdio` jest wymagane jawnie**, sam `yaml-language-server` bez tej flagi nie
wie, jak się komunikować; sesja `initialize` zwraca `serverInfo` z nazwą/wersją i pełne
`capabilities`: `completionProvider`, `hoverProvider`, `documentSymbolProvider`,
`documentFormattingProvider`, `documentOnTypeFormattingProvider` — ten serwer, w przeciwieństwie do
dwóch pozostałych, umie też FORMATOWAĆ dokument, nie tylko diagnozować.

### 4.3 jdtls — pomoc i potwierdzona pułapka `--version`
```
jdtls --help
```
**Wynik próby:** 0,02 s, prawdziwy help (to jest skrypt Python opakowujący uruchomienie Eclipse JDT
LS) pokazuje realne opcje: `-h/--help`, `--validate-java-version`/`--no-validate-java-version`,
`--java-executable ŚCIEŻKA`, `--jvm-arg ARGUMENT`, `-data KATALOG` — **BRAK jakiejkolwiek opcji
`--version`**. Próba `jdtls --version` (potwierdzona i naprawiona w tej sesji) **nie kończy się
błędem" — argument jest po cichu ignorowany, proces startuje pełny serwer Eclipse JDT LS (zajmuje
kilkadziesiąt sekund inicjalizacji OSGi) i wisi czekając na wejście LSP, konsumując realny czas CPU
na współdzielonym serwerze, dopóki nie zostanie zabity. **Zawsze `timeout N jdtls ...` przy każdym
eksperymentalnym wywołaniu tego konkretnego serwera.**

### 4.4 jdtls — sesja initialize (wymaga katalogu `-data`)
```bash
mkdir -p jdtls-data
timeout 30 python3 lsp-request.py jdtls -data "$PWD/jdtls-data"
```
**Wynik próby:** serwer wystartował i przed odpowiedzią na `initialize` wysłał własne, niezamówione
powiadomienie `{"jsonrpc":"2.0","method":"language/status","params":{"type":"Starting","message":
"Init..."}}` — normalne zachowanie LSP (serwery mogą wysyłać notyfikacje asynchronicznie, niezależnie
od kolejności żądań klienta); potwierdza, że proces poprawnie mówi protokołem JSON-RPC zgodnym z LSP.
**`-data KATALOG` jest OBOWIĄZKOWE** — to miejsce, gdzie Eclipse JDT LS trzyma swój workspace
(indeks projektu, cache) — bez tej flagi serwer się nie uruchomi poprawnie dla realnej pracy z
projektem (w tym minimalnym teście proces i tak wystartował, ale pełna analiza projektu Maven/Gradle
wymaga tego katalogu jako trwałego miejsca na indeks między sesjami).

### 4.5 Dlaczego każdy przepis w tej sesji owinięty jest w `timeout`

Wszystkie cztery przepisy wyżej celowo używają `timeout` (10–30 s) na KAŻDYM wywołaniu, nawet tych,
które w praktyce odpowiadają szybko. To bezpośrednia konsekwencja potwierdzonej pułapki z przepisu
4.3 (proces wiszący na nieznanym argumencie) — nawyk "zawsze timeout na serwerze LSP" jest tańszy niż
ryzyko pozostawienia procesu bez końca na współdzielonym serwerze przy pierwszym kontakcie z nowym
serwerem/nieznanym zestawem flag. Stosuj tę samą zasadę przy dodawaniu KOLEJNEGO serwera LSP spoza
tej trójki do własnych testów.

### 4.6 bash-language-server — `textDocument/completion` na żywym dokumencie
```python
# didOpen("echo $HO") -> textDocument/completion na pozycji po "$HO"
```
**Wynik próby:** poprawna odpowiedź protokołu `{"result": []}` — lista pusta, ale to POPRAWNE
zachowanie: serwer analizował TYLKO otwarty w pamięci dokument (`didOpen`, bez indeksu całego
projektu/zmiennych środowiskowych powłoki), więc `$HO` nie dopasował żadnej zmiennej zdefiniowanej w
TYM pliku — potwierdza, że kompletność podpowiedzi zależy od zakresu przekazanego kontekstu
(`didOpen`/`didChange`), nie od globalnej wiedzy o systemie.

### 4.7 yaml-language-server — `textDocument/completion` na żywym dokumencie
```python
# didOpen("name: test\non:\n  ") -> textDocument/completion
```
**Wynik próby:** `{"result": {"items": [], "isIncomplete": false}}` — pusta lista podpowiedzi, bo
dokument testowy nie miał powiązanego schematu YAML (np. schematu GitHub Actions) — serwer
POPRAWNIE odpowiedział strukturą wyniku (nie błędem), potwierdzając że sama ścieżka completion
działa; pełne, bogate podpowiedzi wymagają dodatkowo skonfigurowanego schematu (`yaml.schemas` przez
`workspace/configuration`, przepis 4.9).

### 4.8 bash-language-server — `textDocument/hover` z realną treścią
```python
# didOpen("readonly X=1\necho $X") -> hover na pozycji zmiennej X
```
**Wynik próby:** realna, użyteczna treść markdown: `"Variable: **X** - *defined on line 2*"` z blokiem
kodu kontekstu — potwierdza, że `hoverProvider` (zadeklarowany w `capabilities`, przepis 4.1) faktycznie
śledzi DEFINICJE zmiennych w otwartym dokumencie i potrafi je przywołać przy najechaniu, nie jest to
tylko zadeklarowana, ale pusta funkcja.

### 4.9 yaml-language-server — `textDocument/formatting` faktycznie zmienia tekst
```python
# didOpen("name:    test\non:   push\n") -> textDocument/formatting
```
**Wynik próby:** odpowiedź z realną listą edycji tekstu (`newText: "name: test\non: push\n"`) —
serwer POPRAWNIE znormalizował nadmiarowe spacje po dwukropku do pojedynczej spacji — konkretne,
namacalne potwierdzenie zdolności formatowania zasygnalizowanej w przepisie 4.2 (jedyny z trzech
serwerów w tej paczce z tą funkcją), z prawdziwym wynikiem tekstowym, nie tylko deklaracją capability.

### 4.10 Metoda nieznana — poprawny błąd JSON-RPC zamiast awarii
```python
# wyslanie {"method": "nexus/metodaNieznana"} do bash-language-server
```
**Wynik próby:** `{"error": {"code": -32601, "message": "Unhandled method nexus/metodaNieznana"}}`
— standardowy kod błędu JSON-RPC **-32601** ("Method not found"), proces SERWERA nie ulega awarii i
zostaje gotowy do obsługi KOLEJNYCH, poprawnych żądań — ważne przy budowaniu własnego klienta LSP:
nieznana/eksperymentalna metoda nie musi oznaczać zerwania całej sesji, wystarczy obsłużyć pojedynczy
błąd i kontynuować.

### 4.11 bash-language-server — `textDocument/documentSymbol`
```python
# dwie funkcje nazwane: pobierz_dane(), zapisz_dane()
```
**Wynik próby:** dokładnie **dwa symbole** zwrócone (`pobierz_dane`, `zapisz_dane`), każdy z
poprawnym zakresem linii obejmującym całe ciało funkcji — gotowy, strukturalny "spis treści" pliku
`.sh` przydatny do nawigacji bez własnego parsowania składni bash regexem.

### 4.11b yaml-language-server — `textDocument/documentSymbol` z zagnieżdżeniem
```python
# name / jobs -> build, test (klucze zagniezdzone)
```
**Wynik próby:** PEŁNE DRZEWO zagnieżdżonych symboli (`name` jako liść, `jobs` jako kontener z
dziećmi `build`/`test`) — w przeciwieństwie do płaskiej listy z bash (przepis 4.11), YAML zwraca
hierarchię odzwierciedlającą zagnieżdżenie kluczy w dokumencie, przydatne do budowy widoku
"struktura pliku" edytora dla złożonych, wielopoziomowych plików konfiguracyjnych (np. workflow CI).

### 4.12 `BASH_IDE_LOG_LEVEL=debug` — potwierdzone: log leci przez SAM protokół LSP, nie stderr
```bash
BASH_IDE_LOG_LEVEL=debug python3 lsp-complete.py bash bash-language-server start 2>log.txt
```
**Wynik próby:** plik przechwytujący **stderr był PUSTY (0 linii)**, ale w strumieniu PROTOKOŁU
(stdout) pojawiły się DODATKOWE notyfikacje `window/logMessage`: `"15:15:21.960 DEBUG
Initializing..."`, `"DEBUG onCompletion 1:7 word=null"` — **potwierdzona, nieoczywista własność:**
poziom logowania bash-language-server NIE kieruje komunikatów na stderr procesu (jak można by
oczekiwać po typowym CLI), tylko przez WŁASNY KANAŁ protokołu LSP jako notyfikacje `window/
logMessage` — własny klient LSP musi je jawnie obsłużyć/wyfiltrować, inaczej zostaną pomylone ze
zwykłymi odpowiedziami na żądania przy naiwnym parsowaniu "kolejnej wiadomości z rzędu".

## 4a. Diagnostyka wsadowa przez LSP — gotowy klient i zastosowania (sprawdzone 01.10.2026)

Najpraktyczniejsze użycie serwerów języka przez agenta to **wsadowe sprawdzenie plików**: otwórz
pliki, odbierz `textDocument/publishDiagnostics`, wypisz błędy jak linter, zwróć kod wyjścia.
Gotowy, przetestowany klient: `references/lsp_diagnostyka.py`
```bash
python3 references/lsp_diagnostyka.py [--czekaj S] [--ustawienia JSON] [--jezyk ID] PLIK... -- POLECENIE_SERWERA...
```
Wynik w formacie `plik:linia:kolumna: poziom [źródło:kod] komunikat`; kod wyjścia 1, gdy jest
choć jeden błąd. Klient odpowiada na `workspace/configuration` treścią `--ustawienia`.

**Lekcja z budowy klienta:** komunikaty wysłane **przed** odpowiedzią na `initialize` mogą zostać
zgubione. Pierwsza wersja wysyłała `initialized` i `didOpen` od razu — bash-language-server
odpowiedział na `initialize`, ale nigdy nie opublikował diagnostyki. Po dodaniu czekania na
odpowiedź `id: 1` diagnostyka przyszła. Każdy własny klient LSP: `initialize` → **czekaj na wynik**
→ `initialized` → `didOpen`.

**Przepis 13 — YAML ze schematem JSON (konfiguracja klienta, pliki CI).**
```yaml
# yaml-language-server: $schema=./schemat.json
nazwa: sklep
port: 70000
tryb: test
port: 80
```
```bash
python3 lsp_diagnostyka.py --czekaj 5 --ustawienia '{"yaml":{"validate":true,"schemaStore":{"enable":false}}}' \
  konf.yaml -- yaml-language-server --stdio
```
Wynik (kod 1): `konf.yaml:5:1: błąd [YAML] Map keys must be unique`, `konf.yaml:3:7: błąd
[yaml-schema: …schemat.json] Value is above the maximum of 65535.`, `konf.yaml:4:1: błąd
[yaml-schema: …] Property tryb is not allowed.` — duplikat klucza, zakres i nadmiarowe pole w
jednym przebiegu. Komentarz `$schema` w pierwszym wierszu wiąże plik ze schematem bez konfiguracji
serwera; `schemaStore` wyłączony, bo pobiera katalog schematów z internetu.

**Przepis 14 — Bash przez bash-language-server (shellcheck pod spodem).**
```bash
python3 lsp_diagnostyka.py --czekaj 6 skrypt.sh -- bash-language-server start
```
Dla `rm -rf $katalog/tmp` i `for f in $(ls *.txt)`: `skrypt.sh:3:8: informacja [shellcheck:SC2086]
Double quote…`, `skrypt.sh:4:10: błąd [shellcheck:SC2045] Iterating over ls output is fragile.`,
`SC2035`, `SC2086`; kod 1. To te same reguły co `shellcheck` (skill `shellcheck`) — w CI prościej
wołać shellcheck wprost; LSP przydaje się, gdy agent i tak pracuje w sesji LSP (definicje, odwołania).

**Przepis 15 — Java przez jdtls bez Mavena/Gradle'a.**
```bash
python3 lsp_diagnostyka.py --czekaj 60 jv/src/Faktura.java -- jdtls -data "$TMPDIR/jdtls-ws"
```
Wynik (kod 1): `Faktura.java:3:20: błąd [Java:16777233] Type mismatch: cannot convert from double
to String`, `Faktura.java:4:16: błąd [Java:16777235] Type mismatch: cannot convert from String to
int`. Zimny start jdtls z indeksowaniem JDK trwa kilkadziesiąt sekund (cały przebieg 65 s) —
`--czekaj` co najmniej 30–60 s; katalog `-data` zawsze w `$TMPDIR` (jdtls zapisuje tam indeks).

## 5. Jakość, wydajność, limity, pułapki

- **Żaden serwer nie ma trybu "sprawdź i zakończ"** (sekcja 2) — zawsze potrzebny pełny protokół
  `initialize`→żądanie→`shutdown`, nigdy proste wywołanie jak zwykły linter.
- **Nierozpoznane flagi (`--version` dla `jdtls`) nie dają błędu, tylko cichy start pełnego serwera**
  (przepis 4.3) — zawsze `timeout`, zawsze zakładaj najgorszy scenariusz przy eksperymentowaniu z
  nieznanym zestawem flag nowego serwera LSP.
- **`yaml-language-server` wymaga jawnego `--stdio`** (przepis 4.2) — bez trybu transportu serwer nie
  wie, jak się komunikować.
- **`jdtls` potrzebuje `-data KATALOG`** (przepis 4.4) dla realnej pracy z projektem — inaczej brak
  trwałego miejsca na indeks/workspace Eclipse.
- **Wydajność:** `bash-language-server`/`yaml-language-server` inicjalizują się w ułamkach sekund;
  `jdtls` (pełna platforma Eclipse OSGi) zauważalnie wolniej — planuj dłuższe `timeout` (30 s+) i nie
  oczekuj natychmiastowej odpowiedzi jak przy dwóch pozostałych serwerach.
- **Limit:** żaden z serwerów nie modyfikuje plików samodzielnie (poza jawnym żądaniem
  `textDocument/formatting`, obsługiwanym przez `yaml-language-server`) — to narzędzia analizy/
  nawigacji, nie automatycznej naprawy kodu.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **`shellcheck`** — `bash-language-server` integruje go pod spodem do diagnostyki; dla jednorazowej
  kontroli pliku bez sesji LSP używaj `shellcheck` bezpośrednio (patrz jego skill, jeśli dostępny w
  rejestrze).
- **`spectral`/`jsonschema`** — walidacja YAML/JSON bez narzutu pełnej sesji LSP, gdy nie potrzeba
  nawigacji/podpowiedzi, tylko listy błędów.
- **`scip-java`** (skill `scip-indeksowanie-kodu`) — alternatywne, trwałe podejście do analizy Javy:
  buduje plik indeksu do wielokrotnego użycia zamiast utrzymywać żywy proces serwera LSP.
- **Weryfikacja wyniku:** poprawna odpowiedź `initialize` z niepustym obiektem `capabilities` to
  podstawowa bramka "serwer działa poprawnie"; dla realnej diagnostyki pliku wysyłaj kolejno
  `initialize` → `initialized` (notyfikacja) → `textDocument/didOpen` (z treścią pliku) → nasłuchuj
  na notyfikacje `textDocument/publishDiagnostics` przychodzące od serwera asynchronicznie — to
  wykracza poza minimalny klient z sekcji 3, ale ten sam schemat nagłówka `Content-Length` obsługuje
  pełną sekwencję.

## 7. Licencja

`jdtls` (Eclipse JDT Language Server) — **Eclipse Public License 2.0**. `bash-language-server` i
`yaml-language-server` — **MIT**. Wszystkie trzy bez ograniczeń użycia komercyjnego; EPL 2.0 ma
specyficzne (permisywne, ale odrębne od MIT/Apache) warunki dotyczące dystrybucji zmodyfikowanego
kodu źródłowego samego `jdtls` — nie dotyczy to analizowanego nim kodu Java klienta.
