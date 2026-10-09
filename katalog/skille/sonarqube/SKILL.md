---
name: sonarqube
description: "SonarQube Community Build 26.9.0 (instancja na żądanie w katalogu projektu) i SonarScanner CLI 8.1.0 — analiza jakości i utrzymywalności kodu (20+ języków), bramka jakości nowego kodu (wymaga historii git), dług techniczny, import pokrycia testami; w edycji Community bez analizy przepływu danych (wstrzyknięcia SQL i poleceń niewykrywane — bezpieczeństwo uzupełniaj semgrep/bandit/gitleaks). Sięgaj po ten skill, gdy trzeba zrobić PEŁNY audyt jakości większego repozytorium klienta (nie jednego pliku), przygotować raport długu technicznego, albo wpiąć bramkę jakości (quality gate) w potok CI. Program CIĘŻKI (trzy procesy JVM, kilka GB RAM w szczycie) — cały cykl (start, skan, odczyt wyniku, zatrzymanie) musi iść w JEDNYM wywołaniu `run_program` jako jeden skrypt (patrz sekcja 4) i ZAWSZE zatrzymaj instancję na końcu tego samego skryptu. Do szybkiej kontroli pojedynczych plików/małego fragmentu użyj `semgrep`/`ruff`/`eslint` — dużo lżejsze i szybsze."
---

# sonarqube — pełna analiza jakości i bezpieczeństwa kodu (instancja + skaner)

## 1. Do czego służy, mocne strony, kiedy NIE używać

SonarQube to serwer analizy statycznej z bazą reguł dla ponad 20 języków, panelem WWW, bramkami jakości
(quality gates) i śledzeniem długu technicznego w czasie. `sonar-scanner` jest klientem, który skanuje
projekt LOKALNIE i wysyła wynik do działającego serwera SonarQube przez HTTP. Na tym serwerze oba elementy
są zainstalowane jako para poleceń: **`sonarqube`** (skrypt zakładający/startujący instancję Community
Build **26.9.0.129388** w katalogu projektu) i **`sonar-scanner`** (CLI **8.1.0.6389**, JDK 21).

**Mocne strony potwierdzone w próbach:**
- **Wykrywanie zaszytych sekretów w kodzie — tylko po nazwie zmiennej** — sprawdzone 28.09: `password =
  "haslo123"` na poziomie modułu wykryty jako `python:S2068`; sprawdzone 02.10: stała `HASLO_BAZY` i
  `password = …` wewnątrz funkcji — niewykryte jako sekret (sekcja 4a). Podstawą jest `gitleaks`.
- **Analiza wielu języków w jednym projekcie naraz** — sprawdzone: projekt z plikiem `.py` i `.js`
  przeanalizowany jednym przebiegiem `sonar-scanner` bez dodatkowej konfiguracji per język (sensory
  Python i JavaScript/TypeScript/CSS uruchomione automatycznie po wykryciu odpowiednich rozszerzeń).
- **Bramka jakości blokująca w CI** — flaga `-Dsonar.qualitygate.wait=true` sprawia, że `sonar-scanner`
  CZEKA na wynik przetworzenia i **zwraca inny kod wyjścia zależnie od statusu bramki** — sprawdzone:
  `QUALITY GATE STATUS: PASSED` po ok. 5 s oczekiwania po wysłaniu raportu — gotowe jako krok blokujący
  w potoku CI (build failuje, jeśli bramka nie przejdzie).
- **API REST do odczytu wyników programowo** — sprawdzone: `api/measures/component` (liczba linii
  kodu, błędów, podatności, code smells), `api/qualitygates/project_status` (status OK/ERROR),
  `api/issues/search` (lista konkretnych znalezisk z numerem linii i opisem) — wszystko przez `curl`,
  bez otwierania panelu WWW.

**Kiedy NIE używać / czym zastąpić:**
- **Szybka kontrola jednego pliku/małej zmiany** — start instancji SonarQube zajmuje ok. 20–30 s i
  kilkaset MB–GB RAM (patrz sekcja 5); do tego zdecydowanie lepsze są `semgrep -j 8`/`ruff`/`eslint`/
  `bandit` — sekundy, bez serwera.
- **Zostawianie instancji uruchomionej „na potem”** — to jest usługa na żądanie, nie stały serwis;
  ZAWSZE zatrzymaj po próbie (sekcja 6) — trzy procesy JVM zjadają realne zasoby współdzielonego serwera.
- **Baza danych H2 (domyślna) do czegokolwiek trwałego/produkcyjnego** — SonarQube z wbudowaną H2 to
  wyraźnie „tylko do ewaluacji” (ostrzeżenie samego SonarQube) — bez ścieżki migracji do innej bazy; dla
  instancji klienta, która ma żyć dłużej niż jedna analiza, skonfiguruj `sonar.jdbc.url` na PostgreSQL 18
  PRZED pierwszym startem (nie da się migrować z H2 „w biegu”).
- **Analiza pokrycia testami/mutacyjna** — SonarQube tylko WYŚWIETLA pokrycie z zewnętrznych raportów
  (`coverage.xml`/`lcov.info`), nie generuje go sam — do generowania patrz `coverage`/`gcovr`/`cargo-
  llvm-cov`/`mutmut` (osobne skille), potem wskaż raport przez `sonar.python.coverage.reportPaths` itp.

## 2. Uruchamianie na serwerze Nexusa (KATALOG DOMOWY i JEDNO WYWOŁANIE — WAŻNE)

**`run_program` to osobny proces bez trwałej powłoki między wywołaniami** — nie ma sensu (i nie
zadziała) uruchomić instancję w jednym wywołaniu, a skan w następnym: drugie wywołanie startuje w
nowej piaskownicy, bez procesu instancji z poprzedniego wywołania w tle. **Start, skan(y), odczyt
wyniku i zatrzymanie muszą być w JEDNYM skrypcie jednego wywołania** — patrz gotowy wzorzec w
sekcji 4.
```bash
sonarqube instancja 19100 &
```
Polecenie `sonarqube KATALOG_INSTANCJI [PORT]` (domyślnie 9000) zakłada instancję PRZY PIERWSZYM
WYWOŁANIU (dowiązania do wspólnej kopii `lib/`+`jres/`, kopiowanie `elasticsearch/`+`web/`+`extensions/`
— ok. 20 s), potem startuje ją na pierwszym planie w tle (`&`) tego samego skryptu (Ctrl+C/`kill`/koniec
`timeout` zatrzymuje). Domyślny port WWW 9000, Elasticsearch na PORT+1 — **na współdzielonym serwerze
wybierz WŁASNY, nietypowy port** (w próbach użyto 19100/19101), żeby nie kolidować z innym zadaniem.

**Katalog domowy — `sonar-scanner` domyślnie pisze do `$HOME/.sonar/`.** Sprawdzone w tej sesji: dwa
przebiegi skanera bez zmiany tej ścieżki napełniły `~/.sonar/` do **545 MB** (silnik skanera pobrany i
rozpakowany, cache pluginów) — to jest niezgodne z zasadą „nie pisz do `$HOME`" na tym serwerze.
**Zawsze ustawiaj `SONAR_USER_HOME` na katalog roboczy zadania PRZED wywołaniem `sonar-scanner`:**
```bash
export SONAR_USER_HOME="$PWD/.sonar-cache"
sonar-scanner -Dsonar.host.url=http://127.0.0.1:19100 ...
```
Sama instancja SonarQube (skrypt `sonarqube`) pisze WYŁĄCZNIE do podanego `KATALOG_INSTANCJI` (dane,
logi, temp — patrz treść skryptu w `/danaco-nexus/danaco-programs/bin/sonarqube`) — nie dotyka `$HOME` — problem
dotyczy tylko `sonar-scanner`. **Oba katalogi (`instancja`, `.sonar-cache`) trzeba usunąć na końcu tego
samego skryptu** (`rm -rf`) — sama instancja to ponad 1000 plików/ok. 1,1 GB (sprawdzone), znacznie
więcej niż limit plików wyniku `run_program`; jeśli zostaną na dysku po zakończeniu wywołania, `run_program`
zgłosi błąd przy próbie zwrócenia wyniku zadania.

## 3. Przegląd opcji istotnych w praktyce

**`sonarqube`** (skrypt zakładający instancję) — jedyne argumenty: katalog instancji i opcjonalny port.

**`sonar-scanner`** — najważniejsze właściwości (`-Dklucz=wartość` albo w
`sonar-project.properties` w katalogu projektu):
- `sonar.projectKey` — unikalny identyfikator projektu na serwerze (wymagany).
- `sonar.sources` — katalog(i) z kodem do analizy (domyślnie `.`).
- `sonar.host.url` — adres instancji SonarQube.
- `sonar.token` — token użytkownika (zamiast `sonar.login`/hasła, starszej metody) — **lepiej podawać
  przez zmienną środowiskową `SONAR_TOKEN`, nie `-Dsonar.token=...` w wierszu polecenia** (unika
  pojawienia się tokenu w historii powłoki/`ps aux`/hooku strażnika sekretów tego serwera).
- `sonar.qualitygate.wait=true` — skaner CZEKA na wynik bramki i zwraca odpowiedni status (do CI).
- `sonar.scm.disabled=true` — wyłącza próbę wykrycia repozytorium git (przydatne przy analizie katalogu
  próbnego bez `.git`, gasi ostrzeżenie „No SCM system was detected”).
- `sonar.exclusions` — wzorce plików do wykluczenia (np. `**/node_modules/**,**/vendor/**`).
- `sonar.sourceEncoding` — kodowanie źródeł (ustaw `UTF-8` explicite dla kodu z polskimi znakami).

**API REST przydatne po analizie** (autoryzacja: nagłówek Basic z tokenem albo `-u login:` z API):
- `GET /api/system/status` — czy instancja żyje (`{"status":"UP"}`).
- `POST /api/user_tokens/generate` — wygenerowanie tokenu API (parametr `name`).
- `GET /api/measures/component?component=KEY&metricKeys=ncloc,bugs,vulnerabilities,code_smells` — liczby.
- `GET /api/qualitygates/project_status?projectKey=KEY` — status bramki.
- `GET /api/issues/search?componentKeys=KEY` — lista konkretnych znalezisk.

## 4. Przetestowany przepis — pełny cykl w JEDNYM wywołaniu `run_program`

Próby projektu próbnego (`main.py` z linią `password = "haslo123"`, `app.js` z `eval()`) — katalog
instancji i cache skanera usunięte po zakończeniu, w wyniku zadania zostają tylko małe logi.
**Cały poniższy blok to JEDEN skrypt jednego wywołania** (np. plik `cykl.sh` przekazany jako
`polecenie`/`argumenty` do `run_program`, albo treść wklejona bezpośrednio) — numeracja komentarzy
odpowiada temu, co dawniej było osobnymi „przepisami”, teraz to kroki tej samej powłoki:

```bash
#!/bin/bash
set -u
# 1) Start instancji w tle TEGO SAMEGO skryptu i czekanie na gotowość (pollowanie, nie sleep na sztywno —
#    ubicie instancji przez zbyt krótki `timeout` w trakcie analizy dawało niejasny błąd skanera
#    "Connection refused"/"null"; licz czas `timeout` całego wywołania na CAŁY cykl, nie tylko start).
sonarqube instancja 19100 > log.txt 2>&1 &
PID=$!
S=""
for i in $(seq 1 90); do
  S=$(curl -s http://127.0.0.1:19100/api/system/status || true)
  case "$S" in *'"UP"'*) break;; esac
  kill -0 $PID 2>/dev/null || { echo "sonarqube zakończył się wcześniej"; tail -30 log.txt; exit 1; }
  sleep 1
done
echo "start: $S"

# 2) Token API (hasło domyślne admin/admin jawnie w dokumentacji SonarQube — nie sekret klienta;
#    dla instancji żyjącej dłużej niż jedna próba zmień je NATYCHMIAST przez
#    POST /api/users/change_password, login=admin, password=NOWE, previousPassword=admin).
TOKEN=$(curl -s -u admin:admin -X POST "http://127.0.0.1:19100/api/user_tokens/generate" \
  -d "name=proba" | python3 -c "import json,sys; print(json.load(sys.stdin)['token'])")
echo "token: dlugosc=${#TOKEN} prefiks=${TOKEN:0:4}"

# 3) Analiza z tokenem — SONAR_USER_HOME w katalogu roboczym (patrz sekcja 2), nie w $HOME.
export SONAR_USER_HOME="$PWD/.sonar-cache"
( cd mini-projekt && sonar-scanner -Dsonar.host.url=http://127.0.0.1:19100 \
    -Dsonar.token="$TOKEN" -Dsonar.projectKey=proba-c3 -Dsonar.scm.disabled=true ) > skan.log 2>&1
grep -E "Total time|EXECUTION" skan.log | tail -2

# 4) Bramka jakości blokująca (wzorzec dla CI) — BEZ tokenu/logowania to HTTP 401 "Not authorized"
#    (sprawdzone: `-Dsonar.qualitygate.wait=true` samo nie wystarcza, trzeba też SONAR_TOKEN albo
#    -Dsonar.token). `sonar.scm.disabled=true` gasi ostrzeżenie o braku `.git` w projekcie próbnym.
( cd mini-projekt && SONAR_TOKEN=$TOKEN sonar-scanner -Dsonar.host.url=http://127.0.0.1:19100 \
    -Dsonar.projectKey=proba-c3 -Dsonar.qualitygate.wait=true -Dsonar.scm.disabled=true ) > bramka.log 2>&1
grep -E "QUALITY GATE|Total time" bramka.log | tail -2

# 5) Odczyt metryk i statusu bramki przez API (dopiero po (4) — Compute Engine serwera przelicza
#    metryki asynchronicznie po przyjęciu raportu, `qualitygate.wait=true` w (4) już na to poczekał).
curl -s -u admin:admin \
  "http://127.0.0.1:19100/api/measures/component?component=proba-c3&metricKeys=ncloc,bugs,vulnerabilities,code_smells,security_hotspots"
echo
curl -s -u admin:admin "http://127.0.0.1:19100/api/qualitygates/project_status?projectKey=proba-c3"
echo

# 6) Pamięć trzech procesów JVM (App/launcher, Elasticsearch, Web+Compute Engine + JVM skanera
#    podczas analizy) — informacyjnie, żeby wiedzieć, ile RAM to zadanie realnie zajmuje.
ps -eo pid,rss,args | awk '/[j]ava/ {printf "  %s %.0f MB\n", $1, $2/1024}'
ps -eo rss,args | awk '/[j]ava/ {s+=$1} END {printf "  razem %.2f GB\n", s/1048576}'

# 7) ZAWSZE zatrzymaj i wyczyść na końcu TEGO SAMEGO skryptu — `instancja/` to ponad 1000 plików/
#    ok. 1,1 GB, wielokrotnie więcej niż limit plików wyniku `run_program`; jeśli zostanie na dysku,
#    zwrócenie wyniku zadania się nie powiedzie.
kill $PID; wait $PID 2>/dev/null; sleep 2
rm -rf instancja "$SONAR_USER_HOME"
```
**Wynik próby (piaskownica `run_program`, jedno wywołanie, `nice -n 19 ionice -c3 timeout 280`):**
start do `"status":"UP"` — kilkanaście sekund; token: 44 znaków, prefiks `squ_`; skan (3) —
`EXECUTION SUCCESS`, `Total time: 10,1 s`; skan (4) bez tokenu (usunięty z ostatecznego przepisu, ale
sprawdzony osobno) → `HTTP 401 Unauthorized. Please check the property sonar.token or the environment
variable SONAR_TOKEN`; z `SONAR_TOKEN` → `QUALITY GATE STATUS: PASSED`, `Total time: 12,9 s`; metryki
`"vulnerabilities":"2"` (zaszyte hasło w `.py` + `eval()` w `.js`), `"bugs":"0"`, bramka `"status":"OK"`;
pamięć sześciu procesów Java (launcher + Elasticsearch + Web/CE + po jednym JVM per skan) łącznie
**2,93 GB**; po `kill`+`wait` — **zero** procesów `sonar-application`; po `rm -rf` w katalogu roboczym
zostają tylko małe logi (`log.txt`, `skan.log`, `bramka.log`) — poniżej limitu plików wyniku.

## 4a. Co SonarQube Community naprawdę wykrywa i jak działa bramka „nowego kodu” (sprawdzone 02.10.2026)

Dwa pełne cykle (port 12080, `nice -n 19`, start do `UP` 27–28 s, skan 11–15 s, łącznie ~1,5 min
na cykl). Projekt `faktury` (Python): sklejanie SQL z parametrem w `db.execute("… '" + klient + "'")`,
`subprocess.call("tar czf arch.tgz " + katalog, shell=True)`, stała `HASLO_BAZY = "Tajne123!"`,
zduplikowana gałąź `elif kwota > 1000:`, test pokrywający jedną funkcję, raport `coverage.xml`
(`-Dsonar.python.coverage.reportPaths=coverage.xml`).

**Wynik analizy 1.0:** `bugs 1` (python:S1862 — zduplikowana gałąź, linia 22), `vulnerabilities 0`,
`security_hotspots 0`, `coverage 53.3`. **Wstrzyknięcie SQL, wstrzyknięcie polecenia przez
`shell=True` i zaszyte hasło w stałej nie zostały zgłoszone.** Analiza przepływu danych (taint) jest w
płatnych edycjach; reguła zaszytych haseł (S2068) dopasowuje nazwy zmiennych — `HASLO_BAZY` jej nie
uruchamia, a `password = "admin123"` w funkcji dało tylko S1481 „nieużywana zmienna”. Wniosek:
SonarQube Community to narzędzie **jakości i utrzymywalności**; bezpieczeństwo sprawdzaj dodatkowo:
`semgrep`, `bandit` (Python), `gitleaks` (sekrety), `psalm --taint-analysis` (PHP).

**Bramka jakości dotyczy nowego kodu — i wymaga SCM.**

| Przebieg | `sonar.scm.disabled` | Wersja 1.1 dodaje kod z 2 problemami | Bramka | Kod wyjścia skanera |
|---|---|---|---|---|
| bez gita | `true` | `new_violations 0` (nowy kod nierozpoznany) | **PASSED** | 0 |
| repozytorium git, 2 commity | (domyślnie) | `new_violations 2` (S1481 l. 29, S1862 l. 32) | **FAILED** | **3** |

Pierwsza analiza projektu zawsze przechodzi (całość to „stary” kod) — dług z 1.0 (S1862) nie
zatrzymał bramki. Do CI: analizuj z katalogu z historią gita (`fetch-depth: 0`), ustaw
`-Dsonar.projectVersion`, kod wyjścia `3` = bramka niezaliczona. Domyślna bramka „Sonar way” w tej
wersji miała warunki `new_violations > 0` i `new_duplicated_lines_density > 3` (pokrycie nowego
kodu nie było warunkiem — dodaj je we własnej bramce, jeśli projekt ma testy).

**Odczyt wyników przez API (z tokenem jako użytkownik Basic `-u "$TOKEN:"`):**
```bash
curl -s -u "$TOKEN:" "$U/api/issues/search?componentKeys=faktury&ps=100&inNewCodePeriod=true"
curl -s -u "$TOKEN:" "$U/api/qualitygates/project_status?projectKey=faktury"   # warunki, actualValue
curl -s -u "$TOKEN:" "$U/api/hotspots/search?project=faktury"
```
W 26.9 zgłoszenia mają pole `impacts[].softwareQuality` (`RELIABILITY`, `SECURITY`,
`MAINTAINABILITY`) obok starego `type`.

**Zasoby (pomiar 02.10.2026):** procesy Java podczas skanu razem **6,0–6,1 GB RAM** (wcześniejszy
pomiar 2,93 GB był dla mniejszego obciążenia) — przed startem sprawdź `free -h`.

## 5. Jakość, wydajność, limity

- **Start instancji do stanu „UP”:** rzędu kilkunastu do 30 s (zmierzone kilkukrotnie na tym serwerze,
  zależnie od obciążenia współdzielonej maszyny).
- **Analiza małego projektu (kilka plików, kilkanaście linii):** 10–13 s (drugi przebieg z
  `qualitygate.wait=true` dłuższy o czas oczekiwania na Compute Engine).
- **Pamięć:** kilka JVM naraz (instancja: launcher + Elasticsearch + Web/Compute Engine; plus jeden
  JVM na czas każdego skanu), RSS łącznie **ok. 2,9–3 GB** w trakcie/po małej analizie (sekcja 4, krok
  6); na REALNYM repozytorium klienta (tysiące plików) czas analizy i pamięć rosną znacząco — zawsze
  najpierw próba na małym podzbiorze/branchu, potem pełne repo, jeśli czas na to pozwala w oknie zadania.
- **Baza H2** — tylko do jednorazowej/testowej analizy; nie przechowuj w niej historii wielu analiz
  klienta w czasie (brak ścieżki migracji, ograniczona skalowalność).

## 6. Pułapki i ich naprawa (ZAWSZE zatrzymaj po próbie!)

1. **`run_program` nie ma trwałej powłoki między wywołaniami.** Start instancji w jednym wywołaniu i
   skan w kolejnym NIE zadziała — instancja z poprzedniego wywołania nie żyje już w nowej piaskownicy.
   Cały cykl (start, skan, odczyt, stop) w JEDNYM skrypcie jednego wywołania (sekcja 4).
2. **`timeout` ubija serwer w trakcie analizy, jeśli policzony tylko na „start”.** Licz margines na
   cały cykl pracy (start + wszystkie skany + odczyt wyniku + zatrzymanie), nie tylko rozruch.
3. **`sonar-scanner` domyślnie pisze 545 MB+ do `$HOME/.sonar/`.** Zawsze `export SONAR_USER_HOME=...`
   na katalog roboczy PRZED pierwszym wywołaniem skanera (sekcja 2).
4. **Token w `-Dsonar.token=...` w wierszu polecenia** trafia do `ps aux`/historii powłoki i bywa
   wykryty przez strażnika sekretów tego serwera przy próbie `echo`/logowania — użyj zmiennej
   `SONAR_TOKEN` (czytanej automatycznie przez skaner) zamiast flagi `-D`.
5. **Bramka (`sonar.qualitygate.wait=true`) bez tokenu/logowania kończy się `HTTP 401 Unauthorized`**
   (sprawdzone) — sam `qualitygate.wait` nie loguje, trzeba osobno podać `SONAR_TOKEN`/`sonar.token`.
6. **Domyślne hasło `admin`/`admin` działa przez API bez wymuszonej zmiany** — dla instancji żyjącej
   dłużej niż jedna próba, zmień je natychmiast (`api/users/change_password`).
7. **Zapominanie o zatrzymaniu instancji i posprzątaniu.** SonarQube uruchomiony w tle (`&`) PRZEŻYJE
   koniec skryptu, jeśli nie zostanie ręcznie zabity, a katalog instancji (ponad 1000 plików/ok. 1,1 GB)
   przekracza limit plików wyniku `run_program`, jeśli zostanie na dysku — zawsze na końcu TEGO SAMEGO
   skryptu:
   ```bash
   kill $PID; wait $PID 2>/dev/null    # $PID z uruchomienia "sonarqube ... &" na początku skryptu
   # zamiennik, gdy $PID zgubiony: pkill -f "sonar-application-26.9.0.129388.jar"
   rm -rf instancja "$SONAR_USER_HOME"
   ```
   Sprawdź `ps -eo args | grep -c '[s]onar-application'` po sprzątaniu — zero wyników (sprawdzone).

## 7. Łączenie z innymi programami serwera

- **`semgrep`/`ruff`/`bandit`/`eslint`** — szybka, lekka kontrola BEZ stawiania całej instancji; użyj
  SonarQube dopiero, gdy potrzebny jest pełny raport z bramką/długiem technicznym/historią.
- **`gitleaks`** — dodatkowa, niezależna warstwa wykrywania sekretów — SonarQube wykrywa je też własnym
  sensorem `TextAndSecretsSensor` (sekcja 4, krok 3), ale dwie niezależne metody są bezpieczniejsze niż jedna.
- **`coverage`/`gcovr`/`cargo-llvm-cov`** — generują raport pokrycia, który SonarQube potem TYLKO
  wyświetla (`sonar.python.coverage.reportPaths` itp.) — SonarQube sam nie mierzy pokrycia.
- **PostgreSQL 18** (`psql`/`initdb`) — docelowa baza dla instancji klienta, która ma żyć dłużej niż
  jednorazowa analiza (zamiast domyślnej H2 „tylko do ewaluacji”) — konfiguracja `sonar.jdbc.url` PRZED
  pierwszym startem instancji (nie da się migrować danych z H2 później).
- **CI/potoki** (`gh`/webhooks) — `sonar.qualitygate.wait=true` jako krok blokujący wydanie, gdy bramka
  nie przechodzi.

## 8. Licencja

SonarQube **Community Build** — sprawdzone bezpośrednio w pliku `COPYING` instalacji na tym serwerze
(`/danaco-nexus/danaco-programs/serwery/sonarqube/program/sonarqube-26.9.0.129388/COPYING`, pierwszy wiersz): „SonarQube
Community Build is released under the LGPLv3 license, and packaged with SSALv1
<https://www.sonarsource.com/license/ssal/> analyzers.” — czyli **LGPLv3** dla jądra serwera, ale
**wtyczki analizatorów językowych** (silniki reguł dla Java, Python, JS/TS itd., w `lib/extensions/`)
są na odrębnej licencji **SSALv1** (Sonar Source-Available License v1) — NIE AGPL, żadnego komponentu
AGPL w tej instalacji nie ma. SSALv1 pozwala używać SonarQube (także do analizy kodu klienta
komercyjnego) i modyfikować/redystrybuować sam kod, ale zabrania oferowania SonarQube jako
konkurencyjnej usługi „as a service” osobom trzecim — dla użycia wewnętrznego/analizy kodu klienta na
tym serwerze warunki są spełnione. Wydania wyższe (Developer/Enterprise/Data Center — więcej języków,
branch analysis, PR decoration) są płatne i NIE są zainstalowane na tym serwerze — na serwerze jest
wyłącznie darmowe Community Build. `sonar-scanner` CLI — licencja LGPLv3, darmowy.
