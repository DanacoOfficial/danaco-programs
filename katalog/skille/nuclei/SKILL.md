---
name: nuclei
description: "Skaner podatności i błędnych konfiguracji oparty na deklaratywnych szablonach YAML — sprawdza własne strony/API pod kątem odsłoniętych plików wrażliwych (.env, kopie zapasowe), ujawnionych wersji technologii w nagłówkach, znanych błędnych konfiguracji. Sięgaj po ten skill do audytu bezpieczeństwa WŁASNEJ infrastruktury/aplikacji klienta przed wdrożeniem — nigdy do skanowania cudzych serwisów bez zgody. KRYTYCZNA PUŁAPKA POTWIERDZONA TESTEM: nuclei pobiera ~85 MB społecznościowego repozytorium szablonów przy pierwszym użyciu, NAWET gdy wskazano wyłącznie własny szablon przez `-t` — zawsze dodawaj `-duc`/`--disable-update-check` jako pierwszą flagę (sekcja 3). Nie mylić z `semgrep` (analiza statyczna kodu źródłowego, nie żywej usługi HTTP) ani z `osv-scanner`/`grype`/`trivy` (podatności w zależnościach/obrazach, nie w zachowaniu żywego serwisu)."
---

# nuclei — skaner podatności oparty na szablonach

## 1. Do czego to służy i kiedy sięgać

**Dlaczego szablony, nie skrypt**: format YAML zamiast np. skryptu Pythona ma konkretną zaletę przy
pracy zespołowej/dla klienta — reguła bezpieczeństwa opisana deklaratywnie (co sprawdzić, jak
rozpoznać trafienie) jest czytelna i **recenzowalna** przez kogoś bez umiejętności programowania
(np. konsultanta bezpieczeństwa klienta), a jednocześnie w pełni wykonywalna maszynowo — ten sam
kompromis co pliki konfiguracyjne innych narzędzi tej partii (`Package.swift`, `rector.php`), tylko
zastosowany do reguł skanowania zamiast reguł budowy/refaktoryzacji.

`nuclei` wysyła żądania HTTP/DNS/TCP/SSL do wskazanego celu i sprawdza odpowiedź względem reguł
zdefiniowanych w **szablonach YAML** — deklaratywny opis "czego szukać" (ścieżka, metoda, nagłówki,
treść odpowiedzi) i "jak rozpoznać trafienie" (dopasowanie słowa, wyrażenia regularnego, kodu
statusu). Dwa tryby pracy:

- **Szablony społeczności** (`nuclei-templates`, oficjalne repozytorium projectdiscovery.io) —
  tysiące gotowych reguł na znane CVE, domyślne poświadczenia, ujawnione panele administracyjne.
  **Uwaga**: pobranie tego repozytorium to ~85 MB (sekcja 3, krytyczna pułapka).
- **Własne szablony** — najbardziej praktyczne zastosowanie na tym serwerze: reguły napisane pod
  **konkretną** aplikację klienta (sprawdzenie, czy plik `.env`/kopia zapasowa bazy/panel deweloperski
  nie wyciekły do publicznego dostępu po wdrożeniu) — zero zależności od cudzej bazy CVE, pełna
  kontrola nad tym, co i jak jest sprawdzane.

**Mocne strony**: format szablonu jest deklaratywny i czytelny (nie trzeba pisać kodu, żeby dodać
nową regułę), silnik obsługuje wiele protokołów jedną spójną składnią, wynik łatwo eksportować
maszynowo (`-jsonl`) do dalszego przetwarzania/raportu.

## 2. Kiedy NIE używać i czym zastąpić

Kryterium rozstrzygające w praktyce: jeśli odpowiedź na pytanie "czy to sprawdzenie wymaga wysłania
prawdziwego żądania do działającej usługi sieciowej" brzmi tak — to domena `nuclei`; jeśli chodzi o
analizę plików/kodu/obrazu bez żywego serwisu po drugiej stronie — to inne narzędzie z rejestru opisane w odpowiednim skillu tej partii albo poprzednich partii tej samej pracy nad rejestrem umiejętności Nexusa.

- **Analiza kodu źródłowego** (nie żywej, działającej usługi) → `semgrep`/`pysemgrep` — `nuclei`
  zawsze wysyła prawdziwe żądania sieciowe do działającego celu, nie czyta plików źródłowych.
- **Podatności w zależnościach/obrazach kontenerów** → `osv-scanner`/`grype`/`trivy` — inny poziom
  analizy (skład oprogramowania), nie zachowanie żywej usługi.
- **Skanowanie cudzej infrastruktury bez wyraźnej zgody** → **nigdy**. `nuclei` to narzędzie do
  audytu **własnych** systemów/systemów klienta w ramach uzgodnionego zlecenia — użycie przeciwko
  celom bez upoważnienia jest nielegalne w większości jurysdykcji niezależnie od intencji.
- **Jednorazowe, bardzo proste sprawdzenie jednego nagłówka/kodu odpowiedzi** → zwykły `curl -I` może
  być szybszy niż uruchamianie całego silnika szablonów dla trywialnego przypadku — `nuclei` wygrywa
  przy **powtarzalnych**, **wielu** sprawdzeniach naraz albo gdy wynik ma być częścią większego,
  ustandaryzowanego raportu.

## 3. Uruchamianie na serwerze Nexusa

Katalog roboczy zadania wystarcza do przechowywania własnych szablonów — nie ma potrzeby sięgania do
`/danaco/programy/modele`/`zasoby`, bo `nuclei` nie korzysta z modeli AI ani gotowych zasobów
serwera poza swoją własną, opcjonalną bazą szablonów community.

| Polecenie | Ścieżka | Wersja potwierdzona |
|---|---|---|
| `nuclei` | `/danaco/programy/bin/nuclei` | Nuclei Engine v3.11.1 |

**KRYTYCZNA PUŁAPKA POTWIERDZONA TESTEM BEZPOŚREDNIM**: przy **pierwszym** uruchomieniu na koncie
(nawet samego `-validate` na **własnym** pojedynczym pliku szablonu, bez żadnego odniesienia do
szablonów community) `nuclei` **automatycznie pobiera** oficjalne repozytorium `nuclei-templates`:
```
[INF] nuclei-templates are not installed, installing...
[INF] Successfully installed nuclei-templates at ~/nuclei-templates
```
Potwierdzony rozmiar: **85 MB** (ponad 10 000 plików). Dzieje się to **niezależnie** od tego, czy
zamierzasz używać wyłącznie własnych szablonów przez `-t`. Zgodnie z zasadą tej partii ("nie pobieraj
dużych danych") — **zawsze** dodawaj jako pierwszą flagę:
```bash
nuclei -duc ...          # -duc = --disable-update-check
```
Potwierdzone bezpośrednio: z `-duc` powtórne uruchomienie **nie** pobiera niczego
(`~/nuclei-templates` pozostaje nieutworzone), silnik normalnie skanuje wskazanymi własnymi
szablonami, tylko wypisuje informacyjne `(unknown) - remove '-duc' flag to enable update checks`
zamiast numeru najnowszej wersji.

Konfiguracja w `~/.config/nuclei`, pamięć podręczna w `/danaco/cache/konta/<konto>/xdg/nuclei`
(sprawdzone 02.10.2026; katalog domowy jest zamknięty do zapisu, więc `~/nuclei-templates` i tak
by nie powstał) oraz `.pdcp` (integracja z chmurą ProjectDiscovery — nieużywana lokalnie, bezpiecznie ignorować). Praca
w pełni na CPU, sieć wyłącznie do **celu skanowania** (przez pośrednika, jeśli cel jest adresem
publicznym) — żadnego ruchu telemetrycznego przy użyciu `-duc`.

## 4. Przegląd opcji istotnych w praktyce

### 4.0 Typy matcherów — pełny przegląd (poza tym, co pokazują przepisy)

Przepisy tej partii używają `word` (dopasowanie podciągu) i `regex` (wyrażenie regularne) — dwa
najczęstsze typy. Pełna lista dostępnych typów `type:` w sekcji `matchers`: `status` (dopasowanie po
kodzie odpowiedzi HTTP, np. `[200, 301]` — najszybszy, bo nie wymaga analizy treści), `size`
(dokładny rozmiar odpowiedzi w bajtach — kruche, łatwo zepsute przez najmniejszą zmianę treści strony,
używaj ostrożnie), `binary` (dopasowanie sekwencji bajtów w danych binarnych, np. sygnatura pliku),
`dsl` (wyrażenie w języku DSL nuclei — najbardziej elastyczne, pozwala łączyć logiką dowolne pola
odpowiedzi: `status_code == 200 && contains(body, "admin")`). Każdy matcher ma opcjonalne pole `part`
wskazujące, **gdzie** szukać (`body`, `header`, `all` — domyślnie zależne od typu) oraz `negative:
true` (odwrócenie logiki — "trafienie, gdy WZORZEC NIE występuje", przydatne np. do wykrycia braku
oczekiwanego nagłówka bezpieczeństwa jak `Content-Security-Policy`).

### 4.1 Podstawowe flagi CLI

**Cel**: `-u`/`-target` (pojedynczy URL/host, powtarzalne), `-l`/`-list` (plik z listą celów, jeden
na linię). **Szablony**: `-t`/`-templates` (plik albo katalog, powtarzalne/rozdzielane przecinkiem),
`-validate` (sprawdź poprawność składniową szablonów bez skanowania), `-tl` (lista dostępnych
szablonów pasujących do filtrów), `-td` (wypisz pełną treść szablonu z kolorowaniem YAML). **Filtry**:
`-severity`/`-es` (`info|low|medium|high|critical|unknown`), `-tags`/`-etags` (własne tagi z pola
`info.tags` szablonu), `-id`/`-eid` (po identyfikatorze szablonu). **Wyjście**: `-jsonl` (jeden obiekt
JSON na linię, pełne dane żądania/odpowiedzi — przepis 9), `-o PLIK` (zapis do pliku zamiast/obok
stdout), `-silent` (tylko trafienia, bez bannera/logów informacyjnych), `-stats` (pasek postępu z
licznikami RPS/Matched/Errors — dobre do długich skanów). **Diagnostyka**: `-debug-req`/`-debug-resp`
(pełny zrzut żądania/odpowiedzi HTTP — nieocenione przy pisaniu/debugowaniu własnego szablonu).

### 4.2 Protokoły poza HTTP — przegląd (opis z dokumentacji, nietestowane osobno w tej partii)

Wszystkie przepisy tej partii używają protokołu `http:` (najczęstszy przypadek — aplikacje webowe),
ale format szablonu wspiera też: `dns:` (zapytania DNS — wykrywanie subdomen, rekordów TXT
ujawniających informacje), `ssl:`/`tls:` (sprawdzenie certyfikatu — data wygaśnięcia, słaby
algorytm), `tcp:`/`network:` (surowe sondy na porcie TCP, np. bannery usług), `websocket:` (aplikacje
czasu rzeczywistego), `workflow:` (łączenie **wielu** szablonów w sekwencję z warunkami — np. "jeśli
szablon A wykrył technologię X, uruchom dodatkowo szablon B specyficzny dla X"). Struktura YAML i
mechanizm matcherów/ekstraktorów jest **spójny** między protokołami — opanowanie `http:` (ta partia)
daje solidną podstawę do pozostałych bez uczenia się nowego paradygmatu, tylko innych pól
specyficznych dla danego protokołu (np. `dns:` ma `name`/`type` zamiast `path`/`method`).

## 5. Przepisy krok po kroku (przetestowane na ns341156, 2026-09-28)

Cel testowy: własny serwer Python (`proby/serwer.py`, port 8899) z dwiema celowymi "podatnościami"
(`.env` publicznie dostępny, nagłówek `Server` ujawniający wersję frameworka). Szablony w
`proby/env-exposure.yaml` i `proby/server-header.yaml`. **Wszystkie polecenia poniżej z `-duc`** —
patrz krytyczna pułapka w sekcji 3. Pełny log w `proby/log-przebieg.txt`.

**1. Wersja**
```bash
nuclei -version
```
Wynik: `Nuclei Engine Version: v3.11.1`.

**2–3. Własny szablon i jego walidacja**
Treść `proby/env-exposure.yaml`: żądanie `GET {{BaseURL}}/.env`, dopasowanie słów `DB_PASSWORD`
**i** `APP_KEY` (`condition: and`) — precyzyjne wykrycie odsłoniętego pliku środowiskowego, nie
przypadkowego wystąpienia tych słów gdziekolwiek indziej.
```bash
nuclei -duc -validate -t proby/env-exposure.yaml
```
Wynik: `All templates validated successfully`.

**4. Skan z trafieniem — pełny zrzut żądania**
```bash
nuclei -duc -u http://127.0.0.1:8899 -t proby/env-exposure.yaml -debug-req
```
Wynik: pełne żądanie HTTP wypisane (`GET /.env HTTP/1.1`, nagłówki `User-Agent`/`Accept`...), potem
`[nexus-env-exposure] [http] [critical] http://127.0.0.1:8899/.env`, `Scan completed in 1.18ms. 1
matches found.`

**5. Wiele szablonów naraz (katalog)**
```bash
nuclei -duc -u http://127.0.0.1:8899 -t proby/
```
Wynik: **oba** szablony dopasowane — `[low]` na `/` (nagłówek `Server`), `[critical]` na `/.env`.

**6. Filtrowanie po severity**
```bash
nuclei -duc -u http://127.0.0.1:8899 -t proby/ -severity critical
```
Wynik: tylko `nexus-env-exposure` (drugi szablon ma `severity: low`, odfiltrowany).

**7. Filtrowanie po tagach**
```bash
nuclei -duc -u http://127.0.0.1:8899 -t proby/ -tags tech
```
Wynik: tylko `nexus-server-header-version` (jedyny oznaczony tagiem `tech` w polu `info.tags`).

**8. Eksport JSON pełnych danych**
```bash
nuclei -duc -u http://127.0.0.1:8899 -t proby/ -jsonl -o wynik.jsonl
```
Wynik: po jednym obiekcie JSON na linię (1638–1831 znaków każdy — pełne żądanie/odpowiedź, nie tylko
podsumowanie), pola `template-id`/`info.severity`/`matched-at` łatwe do wyciągnięcia programowo.

**9. Kontrola negatywna — cel BEZ podatności**
```bash
nuclei -duc -u http://127.0.0.1:8902 -t proby/env-exposure.yaml   # serwer bez pliku .env
```
Wynik: `Scan completed in 3.0ms. No results found.` — potwierdza, że szablon **nie** generuje
fałszywych trafień na czystym celu; równie ważny test jak sam pozytywny przypadek.

**10. Lista i podgląd własnych szablonów**
```bash
nuclei -duc -t proby/ -tl
nuclei -duc -t proby/env-exposure.yaml -td
```
Wynik `-tl`: ścieżki obu plików szablonów. Wynik `-td`: pełna treść YAML z kolorowaniem składni w
terminalu — szybki przegląd bez otwierania pliku w edytorze. **Uwaga**: nagłówek "Listing available
vX.Y.Z nuclei templates for ~/nuclei-templates" pojawia się **zawsze**, nawet gdy ten katalog
**nie istnieje** (z `-duc`) — to stały tekst interfejsu, nie dowód, że szablony community zostały
użyte/pobrane.

**11. Tryb cichy ze statystykami**
```bash
nuclei -duc -u http://127.0.0.1:8901 -t proby/ -silent -stats
```
Wynik: sam banner ASCII i linie `[INF]` zniknęły (`-silent`), zostały tylko trafienia + pasek
`Templates: 2 | Hosts: 1 | RPS: 7 | Matched: 2 | Errors: 0 | Requests: 2/2 (100%)` — czytelny format
do logów CI/skryptu agenta.

**12. Ekstraktory — wyciąganie wartości z odpowiedzi, nie tylko wykrywanie**
```yaml
extractors:
  - type: regex
    name: wersja
    part: body
    regex:
      - "\"version\": \"([0-9.a-z-]+)\""
    group: 1
```
(`proby/version-extractor.yaml`, cel: `/admin/config.json` zwracający `{"debug": true, "version":
"1.3.0-dev"}`.)
```bash
nuclei -duc -u http://127.0.0.1:8901 -t proby/version-extractor.yaml
```
Wynik konsoli: `[nexus-version-extractor:wersja] [http] [info] http://.../admin/config.json
["1.3.0-dev"]` — dokładna wartość wyciągnięta grupą regexu. Z `-jsonl` wartość trafia do pola
**`extracted-results`** (z myślnikiem, nie podkreślnikiem — sprawdzone bezpośrednio w strukturze
JSON): `"extracted-results": ["1.3.0-dev"]`. Ekstraktory różnią się od matcherów celem: matcher
odpowiada na pytanie "czy to jest podatność" (tak/nie), ekstraktor **wyciąga dane** do dalszego
przetwarzania (np. spis wersji wszystkich usług w infrastrukturze klienta) — oba mechanizmy można
łączyć w jednym szablonie.

## 6. Metodyka audytu i jakość wyników (sprawdzone 02.10.2026)

### Fałszywe trafienia na aplikacjach SPA i „miękkich 404”
Wiele współczesnych stron (React/Vue, sklepy, Next.js) zwraca **200 i tę samą stronę HTML dla
każdej ścieżki**. Szablon dopasowujący sam kod statusu jest wtedy bezwartościowy. Próba na celu
`references/cel-probny-spa.py` (200 + HTML wszędzie, prawdziwy sekret tylko pod `/.env-prawdziwy`):

| Szablon | Matchery | Trafienia | Prawdziwe |
|---|---|---|---|
| naiwny | `status: [200]` na `/.env`, `/backup.sql`, `/.git/config` | 3 | **0** |
| `references/env-odsloniety.yaml` | `status 200` **i** regex treści `(?m)^(APP_KEY\|DB_PASSWORD\|SECRET_KEY)=` **i** `negative` na `text/html` w nagłówku, `matchers-condition: and` | 1 | 1 |

Zasady dobrego szablonu: (1) dopasowuj **treść charakterystyczną** dla znaleziska (składnia pliku
`.env`, nagłówek `[core]` w `.git/config`, `CREATE TABLE` w zrzucie SQL), nie sam status;
(2) dodaj matcher negatywny na typową odpowiedź-wypełniacz (HTML strony głównej); (3) przed skanem
sprawdź cel ręcznie: `curl -s -o /dev/null -w '%{http_code}' https://cel/losowa-sciezka-xyz` —
200 oznacza „miękkie 404” i konieczność matcherów treści; (4) każdy nowy szablon testuj na celu
pozytywnym i negatywnym.

### Pułapka: zepsuty szablon znika po cichu
`info: {…, tags: config,exposure}` (przecinek we flow-mapping YAML) → szablon się nie wczytał, a z
`-silent` skan **nie zgłosił nic** — wyglądało to jak „brak podatności”. Bez `-silent`:
`WRN … field exposure not found in type model.Info`. Dlatego **zawsze najpierw**
`nuclei -duc -validate -t katalog/` (tu: `ERR … Could not validate templates`), dopiero potem skan;
tagi jako napis w cudzysłowie (`tags: "config,exposure"`) albo lista blokowa. `-validate` na
katalogu `references/` (z plikiem `.py` obok YAML) zawisło ponad 2 min — podawaj pliki YAML wprost
(`-t a.yaml -t b.yaml`) i `< /dev/null`; tak przeszło od razu.

### Ekstraktory — wynik do raportu, nie tylko „jest/nie ma”
`references/ujawnione-wersje.yaml` zwraca w `extracted-results`: `["BaseHTTP/0.6", "nginx/1.18.0",
"PHP/7.4.3"]`. Wersja w raporcie pozwala od razu ocenić wagę (np. PHP 7.4 — poza wsparciem) i
porównać z bazą CVE (`osv-scanner`, `grype`).

### Tempo i zakres
- Domyślnie 150 żądań/s. Zmierzone: 90 żądań (30 celów × 3 ścieżki) — bez limitu 3,3 s,
  z `-rl 10` 8,5 s (≈ 10,6 żądania/s, limit działa). Produkcja klienta: `-rl 10`–`-rl 50`,
  `-c 5`, `-timeout 10`, skan poza godzinami szczytu, uzgodniony z klientem.
- Zakres na piśmie: lista hostów (`-l zakres.txt`), okno czasowe, kontakt na wypadek problemu.
  Skan poza zakresem jest naruszeniem prawa niezależnie od intencji.
- `-v` wypisuje „Started metrics server at localhost:9092” — port spoza puli zadania; przy pracy
  z `-v` ustaw `-mp PORT_Z_PULI`.

### Ocena i raport
Każde trafienie **zweryfikuj ręcznie** (`curl` na `matched-at`) przed wpisaniem do raportu; waga
z szablonu to punkt wyjścia — ostateczną ustala się po kontekście (odsłonięty `.env` z kluczem
produkcyjnym = krytyczne niezależnie od `severity` w szablonie). Raport: znalezisko, dowód (żądanie
i fragment odpowiedzi bez pełnych sekretów), wpływ, zalecenie, termin ponownego testu. Kod wyjścia
`nuclei` wynosi 0 bez względu na liczbę trafień — wynik czytaj z `-jsonl`.

### Konfiguracja i pobieranie szablonów
Katalog domowy konta jest zamknięty do zapisu; pamięć podręczna nuclei leży w
`/danaco/cache/konta/<konto>/xdg/nuclei` (log: „Nuclei Cache Directory”). Zawsze `-duc` — bez niego
nuclei próbuje pobrać ~85 MB `nuclei-templates` (dawniej do `~/nuclei-templates`).

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **`nuclei -jsonl` → raport zbiorczy**: struktura JSON (przepis 8) jako wejście do własnego skryptu
  budującego raport bezpieczeństwa dla klienta (grupowanie po `severity`, liczenie trafień) bez
  ręcznego parsowania tekstu konsoli.
- **`nuclei` → CI/`lefthook`**: krok `pre-deploy` uruchamiający własny zestaw szablonów na środowisku
  staging przed wypchnięciem na produkcję — ten sam wzorzec "bramka jakości przed scaleniem/wdrożeniem"
  co inne narzędzia w tej partii (`reuse lint`, `rector process --dry-run`).
- **`curl`/`httpx` → przygotowanie celu, `nuclei` → weryfikacja**: przy budowaniu własnego szablonu,
  najpierw ręczne `curl -v` na cel, żeby zobaczyć dokładną strukturę odpowiedzi (nagłówki, treść), 
  dopiero potem przełożenie tego na matcher YAML — szybsza iteracja niż zgadywanie składni matchera na
  ślepo.
- **Weryfikacja wyniku dla agenta**: kod wyjścia procesu **nie** koduje "znaleziono/nie znaleziono
  podatności" (zawsze `0` przy poprawnym zakończeniu skanu, niezależnie od liczby trafień) — zawsze
  parsuj **treść** wyjścia (`-jsonl`/zliczenie linii trafień), nie kod wyjścia, żeby ustalić wynik
  skanu.

## 8. Licencja

Nuclei — MIT (ProjectDiscovery) — bez ograniczeń użycia komercyjnego. Szablony społeczności
`nuclei-templates` — również otwarta licencja (sprawdź plik `LICENSE.md` repozytorium przy
faktycznym użyciu, jeśli świadomie zdecydujesz się na pobranie — sekcja 3), tworzone i utrzymywane
przez społeczność bezpieczeństwa, bez gwarancji kompletności ani aktualności wobec najnowszych CVE. Brak modeli AI, brak zależności od
sieci przy pracy wyłącznie z własnymi szablonami i lokalnym/wskazanym celem (przepisy 1–12 w pełni
odtwarzalne offline poza samym połączeniem do skanowanego celu).
