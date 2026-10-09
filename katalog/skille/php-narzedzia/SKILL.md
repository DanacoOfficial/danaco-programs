---
name: php-narzedzia
description: "PHP 8.5 CLI (z imagick, soap, redis, intl, gd, pgsql, mysqli), Composer 2.9 (menedżer zależności PHP — Laravel, Symfony, Sylius, PrestaShop, EspoCRM) i PHPStan 2.2 (statyczna analiza kodu PHP, poziomy 0–10, wykrywa nieistniejące metody, błędne typy, martwy kod). Sięgaj po ten skill przy każdym zadaniu dotyczącym kodu PHP na serwerze Nexusa — uruchamianie skryptów i wbudowanego serwera testowego, instalacja zależności projektu (`composer.json`), sprawdzenie jakości/poprawności kodu PHP przed dostarczeniem klientowi. Programy do FAKTYCZNEGO hostowania aplikacji PHP w produkcji (FrankenPHP, Caddy) to osobne skille — ten skupia się na pracy z kodem: uruchamianiu, zależnościach i analizie statycznej."
license: PHP — PHP License 3.01, wolne oprogramowanie bez ograniczeń komercyjnych. Composer — MIT. PHPStan — MIT. Pakiety pobierane przez composer (np. monolog/monolog w przepisach) mają WŁASNE, osobne licencje — sprawdzaj indywidualnie przy dystrybucji.
---

# php-narzedzia — PHP CLI, Composer, PHPStan

## 1. Do czego służy i kiedy sięgać

Ten skill obejmuje trzy programy tworzące razem komplet pracy z kodem PHP na serwerze Nexusa:
**`php`** (interpreter/CLI PHP 8.5.4 — uruchamianie skryptów, wbudowany serwer deweloperski,
lintowanie składni), **`composer`** (menedżer zależności PHP — instalacja bibliotek, autoloading
klas według PSR-4, skrypty projektu) i **`phpstan`** (statyczna analiza kodu — wykrywanie błędów
BEZ uruchamiania kodu: nieistniejące metody, niezgodne typy zwracane, martwy kod).

**Mocne strony (potwierdzone testem na serwerze Nexusa):**
- **PHP 8.5 z kompletem rozszerzeń dla realnych projektów klienta** — potwierdzone `php -m`:
  `imagick` (obróbka obrazów), `soap` (integracje z systemami korporacyjnymi/ERP), `redis`
  (pamięć podręczna/kolejki), `intl` (internacjonalizacja, w tym poprawne sortowanie/formatowanie
  polskie), `gd` (grafika bez ImageMagick), `pgsql`/`pdo_pgsql`/`mysqli` (obie główne bazy
  relacyjne) — gotowe do pracy z typowym stosem Laravel/Symfony/WooCommerce bez doinstalowywania
  rozszerzeń.
- **Wbudowany serwer WWW bez żadnej konfiguracji** — potwierdzone przepisem 3: `php -S
  127.0.0.1:PORT -t katalog` daje działający serwer HTTP w ułamku sekundy, wystarczający do
  szybkiego sprawdzenia działania kodu bez stawiania pełnego stosu Caddy/FrankenPHP.
- **PHPStan wykrywa realne błędy logiczne, nie tylko składniowe** — potwierdzone przepisem 12:
  wywołanie NIEISTNIEJĄCEJ metody i zwrócenie ZŁEGO typu z funkcji zostały wykryte BEZ
  uruchamiania kodu (który przy pierwszym z tych błędów zakończyłby się dopiero w RUNTIME fatal
  errorem) — coś, czego zwykły `php -l` (lint składni) w ogóle nie wychwytuje.
- **Baseline PHPStan jako droga do stopniowego wdrożenia w istniejącym kodzie** — potwierdzone
  przepisem 14: `--generate-baseline` zamraża WSZYSTKIE obecne błędy w pliku, pozwalając od razu
  włączyć analizę w CI klienta i łapać tylko NOWE regresje, bez konieczności naprawienia od razu
  całego istniejącego długu technicznego.

**Kiedy NIE używać i czym zastąpić:**
- **Faktyczne hostowanie aplikacji PHP jako usługi WWW dla klienta (produkcja)** → `frankenphp`
  (serwer aplikacji PHP na Caddy, skill osobny) — `php -S` z tego skilla to serwer WYŁĄCZNIE
  deweloperski/testowy (dokumentacja PHP sama to zastrzega), nie do produkcji.
- **Testy jednostkowe PHP** → PHPUnit/Pest (poza zakresem `partia-18` — jeśli dostępne na
  serwerze jako osobny program, sprawdź katalog `/danaco-nexus/danaco-programs`) — ten skill pokrywa
  URUCHAMIANIE i ANALIZĘ kodu, nie framework testowy.
- **Zarządzanie bazą danych używaną przez aplikację PHP** → `psql`/`mariadb` (skille osobne) —
  `php`/`composer` łączą się z bazą przez rozszerzenia (`pgsql`/`mysqli`), ale nie zarządzają
  samą bazą.
- **Skanowanie zależności PHP pod kątem znanych podatności** → `composer audit` (wbudowane w
  `composer`, wykonuje się automatycznie przy `composer require` — potwierdzone w przepisie 6:
  „No security vulnerability advisories found") jest wystarczające do bieżącej pracy; do
  pełnego skanu bezpieczeństwa całego projektu rozważ `osv-scanner`/`trivy` (skille bezpieczeństwa).

**Zamienniki na serwerze:** `frankenphp` (hosting produkcyjny aplikacji PHP), `osv-scanner`/
`trivy` (pełny skan podatności zależności), `caddy` (odwrotne proxy przed aplikacją PHP w
produkcji).

## 2. Uruchamianie na serwerze Nexusa

```
php --version
# PHP 8.5.4 (cli) (built: Sep  2 2026 14:42:18) (NTS)
composer --version
# Composer version 2.9.5 2026-01-29 11:40:53
phpstan --version
# PHPStan - PHP Static Analysis Tool 2.2.16
```
Potwierdzone ścieżki: `php` → `/usr/bin/php` (dowiązanie do `/usr/bin/php8.5`), `composer` →
`/usr/bin/composer`, `phpstan` → `/danaco-nexus/danaco-programs/bin/phpstan`. Konfiguracja PHP wczytywana z
`/etc/php/8.5/cli/php.ini` plus katalog `conf.d/` (potwierdzone `php --ini`) — katalog `/etc` jest
w piaskownicy agenta tylko do odczytu, więc NIE modyfikuj `php.ini` bezpośrednio; ustawienia
potrzebne na czas jednego wywołania przekazuj flagą `-d klucz=wartosc` (np. `php -d
memory_limit=256M skrypt.php`), a nie edycją pliku konfiguracyjnego.

**Katalog Composer zawsze przekierowany w katalog roboczy zadania.** Domyślnie `composer` trzyma
pamięć podręczną pakietów i globalną konfigurację pod `~/.composer` (albo `~/.config/composer`) —
w piaskownicy agenta ZAWSZE nadpisuj to przed pierwszym użyciem:
```
export COMPOSER_HOME=$(pwd)/composer-home
mkdir -p "$COMPOSER_HOME"
```
Wynik prob (przepis 15): potwierdzono brakiem katalogu `~/.composer` w prawdziwym katalogu
domowym po serii poleceń `composer require` — cała pamięć podręczna i konfiguracja trafiły
wyłącznie do `$COMPOSER_HOME` w katalogu roboczym zadania (w tym plik `.htaccess`, którym
Composer sam zabezpiecza swój katalog pamięci podręcznej przed przypadkowym wystawieniem przez
serwer WWW).

**Sieć — pobieranie pakietów przez pośrednika piaskownicy.** `composer require`/`composer
install` łączą się z `repo.packagist.org` przez HTTPS — w piaskownicy agenta ustaw przed takim
poleceniem:
```
export https_proxy=http://127.0.0.1:3128
export http_proxy=http://127.0.0.1:3128
```
Wynik prob (przepis 16): potwierdzono, że `composer` FAKTYCZNIE próbuje łączyć się przez
wskazany adres pośrednika — podstawienie celowo niedziałającego adresu dało błąd `curl error 7
while downloading https://repo.packagist.org/... Failed to connect to repo.packagist.org port 443
via 127.0.0.1 after 0 ms` (kod wyjścia **100**) — komunikat WPROST potwierdza próbę połączenia
PRZEZ wskazany adres, nie ominięcie go. Kontrolne uruchomienie bez nadpisanych zmiennych zakończyło
się sukcesem — potwierdza, że w prawdziwej piaskownicy wystarczy ustawić te zmienne na
`127.0.0.1:3128`, żeby `composer` pobierał pakiety przez dozwolonego pośrednika.

**Procesor i pamięć.** `php`/`composer`/`phpstan` to zwykłe procesy interpretera/analizy
statycznej — bez GPU, obciążenie CPU rośnie z rozmiarem analizowanego kodu (PHPStan) albo liczbą
pobieranych zależności (Composer), ale dla typowego zadania (pojedynczy projekt, dziesiątki-
-setki plików) to sekundy, nie minuty — potwierdzone pomiarami czasu w przepisach 6 i 8. Żaden z
trzech programów nie wymaga wrappera `flock`/`nice`/`ionice` zarezerwowanego dla procesów
ciężkich obliczeniowo (kompilacja, renderowanie) — jedyny scenariusz zbliżony do ciężkiego to
PHPStan na BARDZO dużym repozytorium (tysiące plików), gdzie warto rozważyć `nice`/`timeout`
zapobiegawczo, choć nie jest to wymagane dla typowej wielkości projektu.

**Brak interfejsu graficznego** — `xvfb-run` niepotrzebny.

**Bez sudo** — instalacja pakietów przez `composer` i analiza przez `phpstan` działają w pełni na
koncie zwykłego użytkownika, zero zapisu poza katalogiem roboczym zadania (przy poprawnym
`COMPOSER_HOME`).

## 3. Przegląd opcji istotnych w praktyce

**Kluczowe flagi `php`:** `-r '<kod>'` (wykonanie kodu bez pliku — szybkie sprawdzenia), `-l
plik.php` (lint SKŁADNI bez wykonania — szybka bramka przed commitem), `-S host:port -t katalog`
(wbudowany serwer deweloperski — NIE do produkcji), `-i` (pełna konfiguracja, jak `phpinfo()` w
terminalu), `--ini` (ścieżki wczytanych plików `.ini`), `-d klucz=wartość` (nadpisanie jednego
ustawienia na czas wywołania, bez edycji `php.ini`), `-m` (lista załadowanych rozszerzeń).

**Kluczowe polecenia `composer`:** `init` (nowy `composer.json`, `--no-interaction` do trybu
nieinteraktywnego w skryptach automatyzujących), `require`/`remove` (dodanie/usunięcie zależności
z automatyczną aktualizacją `composer.lock`), `install` (instalacja DOKŁADNIE wersji z
`composer.lock` — używaj tego, nie `update`, przy odtwarzaniu istniejącego projektu), `show`
(lista zainstalowanych pakietów), `validate` (sprawdzenie poprawności `composer.json` względem
schematu), `dump-autoload` (przebudowanie mapy klas — potrzebne po RĘCZNEJ edycji sekcji
`autoload` w `composer.json`, `config` sam tego nie robi), `run-script` (uruchomienie
niestandardowego polecenia zdefiniowanego w `scripts`), `audit` (skan znanych podatności
zależności, wykonywany też automatycznie po `require`).

**Kluczowe opcje `phpstan analyse`:** `--level=N` (0 najłagodniejszy, `max`/`10` najsurowszy —
patrz przepis 12, różne poziomy łapią RÓŻNE kategorie błędów, nie jest to liniowa skala „więcej
błędów"), `-c plik.neon` (plik konfiguracyjny zamiast/obok flag), `--generate-baseline=plik.neon`
(zamrożenie obecnych błędów, przepis 14), `--error-format=json` (wynik maszynowo czytelny do
integracji z innymi narzędziami). Plik `phpstan.neon`: sekcja `parameters.level`, `parameters.
paths` (co analizować), `parameters.excludePaths` (co pominąć), `includes` (dołączenie innych
plików `.neon`, np. wygenerowanego baseline).

## 4. Przepisy krok po kroku (przetestowane na serwerze)

**Przepis 1 — wersje trzech programów.**
```
php --version
composer --version
phpstan --version
```
Wynik prob: potwierdzono `PHP 8.5.4 (cli) (NTS)` z `Zend OPcache v8.5.4`, `Composer version
2.9.5`, `PHPStan - PHP Static Analysis Tool 2.2.16` — wszystkie trzy aktualne, zgodne wersje.

**Przepis 2 — wykonanie kodu bez pliku (`php -r`).**
```
php -r 'echo "suma: ", 2+2, PHP_EOL; echo phpversion(), PHP_EOL;'
```
Wynik prob: potwierdzono `suma: 4` i `8.5.4` — szybkie sprawdzenie jednowierszowe bez tworzenia
pliku tymczasowego, przydatne do weryfikacji dostępności funkcji/rozszerzenia przed napisaniem
właściwego skryptu.

**Przepis 3 — lint składni bez wykonania (`php -l`), błąd i poprawka.**
```
php -l zly.php
echo "kod: $?"
```
Wynik prob: dla pliku z niedomkniętym nawiasem klamrowym potwierdzono `PHP Parse error: Unclosed
'{' on line 2` i kod wyjścia **255** — `php -l` sprawdza WYŁĄCZNIE składnię (parser), nie logikę
— plik z poprawną składnią, ale błędną logiką (np. wywołanie nieistniejącej metody) przejdzie
`php -l` bez żadnego ostrzeżenia (dlatego do błędów logicznych służy `phpstan`, przepis 12, nie
`php -l`). Poprawny plik: `php -l dobry.php` → `No syntax errors detected in dobry.php`.

**Przepis 4 — wbudowany serwer deweloperski.**
```
php -S 127.0.0.1:18099 -t www > serwer.log 2>&1 &
PHPPID=$!
sleep 1
curl -s http://127.0.0.1:18099/
kill -TERM $PHPPID
```
Wynik prob: potwierdzono odpowiedź JSON wygenerowaną przez skrypt `www/index.php`
(`{"serwer":"php -S","czas":"2026-09-28T15:33:01+00:00"}`) — serwer gotowy do obsługi żądań w
ok. 1 s od startu. PAMIĘTAJ: to serwer WYŁĄCZNIE deweloperski (jednowątkowy, bez hartowania
bezpieczeństwa) — do produkcji `frankenphp` (skill osobny).

**Przepis 5 — konfiguracja i ustawienia PHP.**
```
php --ini
php -i | grep -E "^memory_limit|^upload_max_filesize|^date.timezone"
```
Wynik prob: potwierdzono `Loaded Configuration File: /etc/php/8.5/cli/php.ini` plus katalog
`conf.d/` z dodatkowymi plikami (`10-mysqlnd.ini`, `10-pdo.ini`...); ustawienia potwierdzone:
`memory_limit => -1` (BEZ limitu w CLI — inaczej niż typowy limit w SAPI webowym), `upload_max_
filesize => 2M`, `date.timezone => UTC`.

**Przepis 6 — `composer init` i `composer require` (pomiar czasu).**
```
composer init --name=danaco/demo --description="Demo" --type=project --no-interaction
time composer require monolog/monolog --no-interaction
```
Wynik prob: potwierdzono utworzenie `composer.json` z `--no-interaction` (bez ŻADNEGO pytania —
kluczowe w skrypcie automatyzującym, bez tej flagi `composer init` czeka na odpowiedzi w
terminalu); `composer require` zainstalował `monolog/monolog` + zależność `psr/log` w **0,84 s**
(pełne pobranie z internetu na hoście testowym), z automatycznym komunikatem `No security
vulnerability advisories found` (wbudowany `composer audit` uruchamiany przy okazji `require`).

**Przepis 7 — przegląd zainstalowanych pakietów (`composer show`).**
```
composer show
```
Wynik prob: potwierdzono dwuwierszową listę `monolog/monolog 3.12.0 ...` i `psr/log 3.0.2 ...` z
krótkimi opisami — szybka bramka „co faktycznie jest zainstalowane" bez otwierania
`composer.lock` ręcznie.

**Przepis 8 — autoload PSR-4 własnej klasy (pułapka `composer config` i poprawka).**
```
composer config autoload.psr-4 "Danaco\\Demo\\" "src/"
```
Wynik prob: potwierdzono błąd `Setting autoload.psr-4 does not exist or is not supported by this
command` — polecenie `composer config` (nawet z `--json`) obsługuje tylko klucze proste i
`extra.*`, NIE sekcję `autoload` — próba jej ustawienia tą drogą zawsze się nie powiedzie,
niezależnie od składni. Poprawka: edycja `composer.json` BEZPOŚREDNIO (ręcznie albo
programowo), dodając sekcję:
```
{
    "autoload": {
        "psr-4": {
            "Danaco\\Demo\\": "src/"
        }
    }
}
```
Wynik prob: po dopisaniu tej sekcji i `composer dump-autoload` (regenerowanie mapy klas — KONIECZNE
po ręcznej edycji `autoload`, sam zapis pliku nie wystarcza), skrypt testowy korzystający z klasy
`Danaco\Demo\Kalkulator` przez `require 'vendor/autoload.php'` wykonał się poprawnie, zwracając
`25` (wynik `10+15` z metody `dodaj`). Uwaga praktyczna: separator przestrzeni nazw PHP (`\`) w
pliku JSON zawsze jako DWA znaki `\\` (JSON escapuje backslash) — przy generowaniu tego pola
programowo (nie ręcznie) łatwo o błędne podwójne escapowanie.

**Przepis 9 — skrypty projektu (`composer run-script`).**
```
composer config scripts.powitanie "php -r 'echo \"Witaj\", PHP_EOL;'"
composer run-script powitanie
```
Wynik prob: potwierdzono wykonanie `> php -r ...` i wypisanie zdefiniowanego tekstu — w
odróżnieniu od przepisu 8, klucz `scripts.<nazwa>` (wartość prosta, nie zagnieżdżona mapa) DZIAŁA
poprawnie przez `composer config` — rozróżnienie, które klucze można ustawić przez CLI, a które
wymagają ręcznej edycji pliku, jest praktycznie istotne.

**Przepis 10 — walidacja `composer.json`.**
```
composer validate
```
Wynik prob: potwierdzono `./composer.json is valid, but with a few warnings` — konkretnie
ostrzeżenie o braku pola `license` (zalecenie: `"proprietary"` dla zamkniętego kodu klienta) —
dobra bramka przed dostarczeniem projektu, wychwytuje niekompletne metadane bez czekania na
problem przy publikacji/instalacji u klienta.

**Przepis 11 — rozmiar `vendor/` po instalacji.**
```
du -sh vendor
```
Wynik prob: potwierdzono **1004 KB** dla `monolog/monolog` + `psr/log` razem — punkt odniesienia
do planowania miejsca przy większych zależnościach (frameworki jak Symfony/Laravel to dziesiątki
MB, nie pojedyncze pakiety jak w tym przepisie).

**Przepis 12 — PHPStan: poziomy analizy i czego KAŻDY NIE łapie.**
```
phpstan analyse --level=0 src/Problem.php
phpstan analyse --level=5 src/Problem.php
phpstan analyse --level=max src/Problem.php
```
Plik testowy zawierał: wywołanie NIEISTNIEJĄCEJ metody na obiekcie i funkcję deklarowaną jako
zwracającą `int`, a zwracającą `string`. Wynik prob: **poziom 0 → `[OK] No errors`** (obu błędów
NIE wykrył — poziom 0 sprawdza tylko podstawy, nie istnienie metod ani zgodność typów zwracanych);
**poziom 5 → `Found 2 errors`** (oba błędy wykryte: `Call to an undefined method
...metodaKtoraNieIstnieje()` z identyfikatorem `method.notFound`, oraz `should return int but
returns string` z identyfikatorem `return.type`); **poziom `max` → te same 2 błędy** (dla TEGO
akurat pliku `max` nie znalazł nic więcej niż poziom 5 — wyższe poziomy dodają kolejne KATEGORIE
sprawdzeń, nie gwarantują liniowo więcej błędów w każdym pliku). Wniosek praktyczny: poziom 0
(domyślny przy najprostszym wywołaniu bez `--level`) jest ZA SŁABY do realnej pracy — zaczynaj
od poziomu 5+ dla nowego kodu.

**Przepis 13 — plik `phpstan.neon` i pomijanie wybranych ścieżek.**
```
cat > phpstan.neon <<'EOF'
parameters:
    level: 5
    paths:
        - src
    excludePaths:
        - src/Problem.php
EOF
phpstan analyse -c phpstan.neon
```
Wynik prob: potwierdzono `[OK] No errors` — plik z błędami z przepisu 12 pominięty przez
`excludePaths`, reszta katalogu `src/` (poprawna klasa `Kalkulator`) przeszła czysto — wzorzec
przydatny do stopniowego włączania analizy plik-po-pliku/katalog-po-katalogu.

**Przepis 14 — baseline: zamrożenie istniejących błędów, łapanie tylko nowych.**
```
phpstan analyse -c phpstan-z-bledem.neon --generate-baseline=baseline.neon
```
Wynik prob: potwierdzono `[OK] Baseline generated with 2 errors` — plik `baseline.neon` zawiera
oba błędy z przepisu 12 jako gotowe wzorce `ignoreErrors` (z automatycznie wyliczonym regexem
wiadomości i `identifier`). Po dopisaniu `includes: [baseline.neon]` do konfiguracji, PONOWNA
analiza tego samego kodu (bez żadnej poprawki) dała `[OK] No errors` — dokładnie zamierzony efekt:
możliwość włączenia `phpstan` w CI klienta OD RAZU na istniejącym kodzie z długiem technicznym,
łapiąc od tego momentu wyłącznie NOWO wprowadzane błędy, bez blokowania budowy przez stary dług.

**Przepis 15 — potwierdzenie przekierowania `COMPOSER_HOME`.**
```
export COMPOSER_HOME=$(pwd)/composer-home
ls -la ~/.composer 2>&1 || echo "brak — przekierowanie potwierdzone"
```
Wynik prob: potwierdzono brak katalogu `~/.composer` w prawdziwym katalogu domowym po kilku
wcześniejszych `composer require` — cała pamięć podręczna (`cache/`) i plik zabezpieczający
`.htaccess` powstały wyłącznie w `$COMPOSER_HOME` wewnątrz katalogu roboczego zadania.

**Przepis 16 — honorowanie `https_proxy`/`http_proxy` przez Composer (kluczowe dla piaskownicy).**
```
https_proxy=http://127.0.0.1:1 http_proxy=http://127.0.0.1:1 \
  timeout 12 composer require psr/container --no-interaction
echo "kod: $?"
```
Wynik prob: potwierdzono kod wyjścia **100** i komunikat `curl error 7 while downloading
https://repo.packagist.org/... Failed to connect to repo.packagist.org port 443 via 127.0.0.1
after 0 ms` — treść błędu WPROST potwierdza próbę połączenia przez wskazany adres pośrednika
(„via 127.0.0.1"), nie pominięcie go. Kontrolne polecenie bez nadpisanych zmiennych zakończyło się
sukcesem (pakiet zainstalowany) — jednoznaczny dowód, że w prawdziwej piaskownicy agenta
ustawienie `https_proxy`/`http_proxy` na `http://127.0.0.1:3128` (sekcja 2) wystarczy do
poprawnego działania `composer require`/`composer install` przez dozwolonego pośrednika.

## 4a. Jakość kodu i projektu PHP – co mierzyć i jak (sprawdzone 02.10.2026)

**1. Co wykrywa który poziom PHPStan** – plik `references/Faktura.php` z czterema celowymi wadami
(literówka w nazwie metody, brak typów parametru i wyniku, `null` zwracany zamiast tablicy, brak
`return` w jednej ścieżce):

| Poziom | Błędów | Co doszło |
|---|---|---|
| 0–5 | 1 | `Call to an undefined method App\Faktura::bruttoo()` (`method.notFound`) |
| 6–7 | 4 | brak typów: `missingType.return`, `missingType.parameter`, `missingType.iterableValue` |
| 8–10 | 5 | `pozycja() should return array but returns array<…>\|null` (`return.type`) – poziom 8 to kontrola `null` |

Czego PHPStan **nie zgłosił** na żadnym poziomie: brak `return` w ścieżce funkcji bez zadeklarowanego
typu zwracanego (najpierw dodaj typ – poziom 6 tego wymaga), nieużywana zmienna `$x` (to zadanie
`psalm`/`php-cs-fixer` – skill `php-narzedzia-jakosci`). `php -l` przepuścił plik bez uwag.

**Strategia poziomów:** nowy kod – poziom 8 (kontrola `null`, główne źródło błędów w PHP); projekt
odziedziczony – zamroź obecne błędy linią bazową i nie dopuszczaj nowych:
```bash
phpstan analyse -l 8 src --generate-baseline baseline.neon        # 0,6 s
printf 'includes:\n  - baseline.neon\nparameters:\n  level: 8\n  paths: [src]\n' > phpstan.neon
phpstan analyse --no-progress                                     # [OK] No errors – odtąd tylko nowe błędy
```
Linię bazową zmniejszaj przy każdej zmianie pliku, nie powiększaj jej (`--generate-baseline` po
naprawie usuwa naprawione wpisy). Identyfikatory w nawiasach (`[identifier=…]`) służą do świadomego
wyciszania pojedynczych reguł (`@phpstan-ignore method.notFound`), nie całych plików.

**2. Composer – bezpieczeństwo i powtarzalność.**
```bash
composer validate --strict        # brak description/license = błąd; ostrzega przed sztywną wersją „7.4.0”
composer install                  # Composer 2.9 BLOKUJE wersje z lukami bezpieczeństwa
composer audit                    # „No security vulnerability advisories found.”
composer check-platform-reqs      # php 8.5.4, ext-intl, ext-json: success
composer install --no-dev --optimize-autoloader --classmap-authoritative   # produkcja: 0,09 s, vendor 1,8 MB
```
Sprawdzone: wymaganie `"guzzlehttp/guzzle": "7.4.0"` → instalacja **odmówiona**: „found
guzzlehttp/guzzle[7.4.0] but these were not loaded, because they are affected by security advisories”
(14 identyfikatorów `PKSA-…`). Naprawa: ograniczenie `^7.9` (zainstalowało 7.15.5). Nie wyłączaj
`audit.block-insecure` – wyjątki tylko konkretnych identyfikatorów w `audit.ignore` z uzasadnieniem.
Zasady: `composer.lock` w repozytorium aplikacji (nie biblioteki), ograniczenia `^X.Y` zamiast
sztywnych wersji, `"php"` i `ext-*` w `require` (wtedy `check-platform-reqs` wychwyci brak
rozszerzenia na serwerze docelowym przed wdrożeniem).

**3. Wydajność – OPcache i JIT w CLI.** Na tym serwerze w CLI `opcache.enable_cli=Off`,
`opcache.jit=disable` (`php -i`). Pomiar `references/bench.php` (zbiór Mandelbrota 400×400, wynik
63572 bez zmian):

| Uruchomienie | Czas |
|---|---|
| `php bench.php` | 106,5 ms |
| `php -d opcache.enable_cli=1 bench.php` | 99,1 ms |
| `php -d opcache.enable_cli=1 -d opcache.jit=tracing -d opcache.jit_buffer_size=64M bench.php` | **26,5 ms (4×)** |

JIT pomaga kodowi obliczeniowemu (pętle, arytmetyka); typowe aplikacje WWW czekające na bazę danych
zyskują głównie na samym OPcache (brak ponownej kompilacji plików przy każdym żądaniu – w FrankenPHP/
php-fpm jest domyślnie włączony). Długie skrypty CLI (importy, raporty) uruchamiaj z JIT jak wyżej.

**4. Bramka przed oddaniem kodu PHP:** `php -l` (wszystkie pliki) → `composer validate --strict` →
`composer audit` → `phpstan analyse` (poziom ≥ 6, nowy kod 8, z linią bazową dla starego) →
`php-cs-fixer fix --dry-run --diff` i `psalm` (`php-narzedzia-jakosci`) → testy (`phpunit`/`pest`
projektu, pokrycie przez `pcov`, mutacje `infection`).

## 5. Jakość, wydajność, limity, pułapki

- **Poziom studyjny (jakość kodu przed dostarczeniem klientowi):** `phpstan analyse --level=5`
  (minimum; nowy kod – 8, patrz 4a) jako bramka przed każdym dostarczeniem kodu PHP klientowi — potwierdzone przepisem 12,
  że domyślny/najniższy poziom przepuszcza realne błędy logiczne. `composer validate` (przepis 10)
  z uzupełnionym polem `license` (`"proprietary"` dla zamkniętego kodu klienta, nie zostawiać
  pustego) i `composer audit` (uruchamiany automatycznie przy `require`, przepis 6) jako
  standardowa część procesu, nie opcjonalny dodatek.
- **Wydajność:** instalacja kilku pakietów przez `composer require` — rząd pojedynczych sekund
  (przepis 6, 0,84 s dla 2 pakietów); `phpstan` na pojedynczym małym pliku — również sekundy;
  żaden z trzech programów nie wymaga wrappera dla procesów ciężkich przy typowej wielkości
  projektu (sekcja 2) — jedyny scenariusz do obserwowania to `phpstan` na bardzo dużym,
  wieloletnim repozytorium klienta (tysiące plików), gdzie warto zaplanować dłuższy `timeout` w
  `run_program` z wyprzedzeniem.
- **Pułapka `php -l` kontra `phpstan`** (przepisy 3 i 12) — lint składni NIE wykrywa błędów
  logicznych (nieistniejące metody, złe typy) — obie warstwy potrzebne, nie tylko jedna.
  Traktowanie `php -l` jako wystarczającej bramki jakości to częsty, kosztowny błąd.
- **Pułapka skali poziomów PHPStan** (przepis 12) — wyższy poziom NIE gwarantuje liniowo więcej
  wykrytych błędów w KAŻDYM pliku (w tej sesji poziom `max` znalazł dokładnie te same 2 błędy co
  poziom 5 dla testowanego pliku) — każdy poziom dodaje kolejne KATEGORIE sprawdzeń, więc różnica
  ujawnia się dopiero przy kodzie z problemami z tamtych dodatkowych kategorii; nie zakładaj z
  góry liczby błędów bez faktycznego uruchomienia na docelowym poziomie.
- **Pułapka `composer config` dla zagnieżdżonych map** (przepis 8) — działa dla kluczy prostych
  (`scripts.nazwa`, przepis 9) i `extra.*` z `--json`, ale NIE dla `autoload.psr-4` i podobnych
  struktur — te zawsze przez ręczną edycję `composer.json` plus `composer dump-autoload`.
  Symulator tej pomyłki (próba przez CLI zamiast edycji pliku) kończy się jasnym błędem, ale
  łatwo stracić na tym czas, jeśli nie jest się świadomym tego ograniczenia z góry.
- **Pułapka `install` vs `require` vs `update`** — `composer install` używa DOKŁADNIE wersji z
  `composer.lock` (odtwarzanie istniejącego projektu — bezpieczne, deterministyczne),
  `composer update` przelicza WSZYSTKIE wersje na nowo zgodnie z ograniczeniami w `composer.json`
  (może wprowadzić nowsze, nieprzetestowane wersje) — w pracy nad ISTNIEJĄCYM projektem klienta
  zawsze `install`, nigdy odruchowo `update`.
- **Limit `php -S`: wyłącznie deweloperski** — jednowątkowy, bez konfiguracji bezpieczeństwa
  produkcyjnego (dokumentacja PHP sama to zastrzega) — do prawdziwego hostingu zawsze `frankenphp`.
- **Limit sieciowy piaskownicy** — `composer require`/`install` (nowych pakietów) wymaga
  `https_proxy`/`http_proxy` ustawionych na pośrednika (sekcja 2, potwierdzone przepisem 16); bez
  tego w rzeczywistej piaskownicy polecenie zwróci błąd połączenia curl.
- **Limit braku trwałości między zadaniami** — `vendor/`, `COMPOSER_HOME` i zainstalowane
  zależności znikają z katalogiem roboczym zadania — projekt klienta z zależnościami wymaga
  ponownego `composer install` przy każdym nowym zadaniu operującym na tym samym kodzie (chyba że
  `vendor/` jest częścią przekazywanych/zachowywanych plików).

## 6. Łączenie z innymi programami serwera Nexusa i weryfikacja wyniku

- **`frankenphp`/`caddy`** — produkcyjne hostowanie aplikacji PHP przygotowanej i sprawdzonej tym
  skillem (kod uruchomiony lokalnie przez `php -S`, zależności przez `composer`, jakość przez
  `phpstan`) — ten skill kończy się na etapie „kod gotowy i sprawdzony", wdrożenie produkcyjne to
  osobny skill.
- **`mariadb`/`psql`** — aplikacje PHP łączą się z bazą danych przez rozszerzenia `mysqli`/
  `pgsql`/`pdo_pgsql` (potwierdzone obecne w `php -m`, sekcja 1) — przygotowanie/inspekcja samej
  bazy to osobne skille.
- **`osv-scanner`/`trivy`** — pełny skan podatności `vendor/` wygenerowanego przez `composer`,
  wykraczający poza wbudowany `composer audit` (przepis 6) przy większych, wieloletnich projektach.
- **`git`/`gitleaks`** — `composer.lock` ZAWSZE do repozytorium (odtwarzalność dokładnych wersji),
  `vendor/` ZWYKLE NIE (odtwarzany przez `composer install`); `gitleaks` przed commitem, jeśli
  projekt zawiera jakiekolwiek dane logowania w plikach konfiguracyjnych PHP.

**Weryfikacja wyniku (bramki potwierdzające):** `php -l` → `No syntax errors` (kod poprawny
składniowo, przepis 3); `phpstan analyse --level=5` (minimum) → `[OK] No errors` (kod bez
wykrywalnych błędów logicznych, przepis 12); `composer validate` → brak błędów krytycznych
(metadane projektu kompletne, przepis 10); `composer show` → obecność oczekiwanych pakietów z
oczekiwanymi wersjami (przepis 7); faktyczne, poprawne wykonanie skryptu korzystającego z
autoloadera (`php test-autoload.php` zwracające oczekiwaną wartość, nie tylko brak błędu, przepis
8); kod wyjścia `0` z każdego z trzech programów jako podstawowa, ale niewystarczająca sama w
sobie bramka (np. `php -l` na PUSTYM pliku też zwróci `0` — zawsze łącz z faktyczną treścią
wyjścia, nie tylko kodem wyjścia).

**Łańcuch typowego zadania — przygotowanie/sprawdzenie fragmentu kodu PHP dla klienta:**
`composer install`/`require` z ustawionym `https_proxy`/`http_proxy` (sekcja 2, przepis 16) →
`php -l` na każdym zmienionym pliku jako pierwsza, szybka bramka (przepis 3) → `phpstan analyse
--level=5` (albo z `phpstan.neon` projektu, jeśli istnieje, przepis 13) jako właściwa bramka
jakości (przepis 12) → w razie długu technicznego istniejącego kodu: `--generate-baseline`
zamiast blokowania całości (przepis 14) → `composer validate` jako ostatnia bramka metadanych
przed przekazaniem (przepis 10) → `php -S` do szybkiej, ręcznej demonstracji działania klientowi
bez pełnego wdrożenia produkcyjnego (przepis 4).

## 7. Licencja

**PHP** — **PHP License 3.01**, wolne oprogramowanie, bez ograniczeń użycia komercyjnego.
**Composer** — licencja **MIT**. **PHPStan** — licencja **MIT**. Wszystkie trzy w pełni
dozwolone do użycia komercyjnego, w tym jako część pracy nad kodem klienta. Pakiety pobierane
PRZEZ `composer` (np. `monolog/monolog`, `psr/log`, `psr/container` z przepisów w tym skillu) mają
WŁASNE, niezależne licencje poszczególnych projektów — przy dostarczaniu klientowi gotowego
katalogu `vendor/` (nie tylko `composer.json`), sprawdź licencję KAŻDEJ faktycznie użytej
zależności z osobna, szczególnie przy projektach zamkniętych/komercyjnych klienta.
