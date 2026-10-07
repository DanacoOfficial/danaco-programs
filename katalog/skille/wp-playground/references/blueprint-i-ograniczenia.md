# wp-playground — blueprint w praktyce, ograniczenia PHP.wasm, porównanie z frankenphp

## Rozszerzony przykład blueprintu z instalacją wtyczki i importem treści

Wzorzec do przygotowania demonstracji dla klienta z konkretną wtyczką/motywem i przykładową
zawartością (schemat kroków zgodny z oficjalną specyfikacją Blueprint API projektu WordPress
Playground; struktura ogólna — `login`/`setSiteOptions` z tego samego pliku były bezpośrednio
zweryfikowane w SKILL.md, pozostałe kroki niżej pokazują udokumentowany kształt do zastosowania i
sprawdzenia na konkretnym materiale klienta):

```json
{
  "landingPage": "/",
  "preferredVersions": {"php": "8.3", "wp": "latest"},
  "steps": [
    {"step": "login", "username": "admin", "password": "password"},
    {
      "step": "installPlugin",
      "pluginData": {"resource": "url", "url": "https://przyklad.pl/wtyczka.zip"}
    },
    {"step": "activatePlugin", "pluginPath": "wtyczka/wtyczka.php"},
    {
      "step": "setSiteOptions",
      "options": {"blogname": "Demo klienta", "blogdescription": "Podglad przed wdrozeniem"}
    },
    {
      "step": "runSql",
      "sql": "UPDATE wp_options SET option_value = 'pl_PL' WHERE option_name = 'WPLANG'"
    }
  ]
}
```

Dla wtyczki/motywu, którego kod agent ma LOKALNIE w katalogu roboczym zadania (nie pod publicznym
URL-em) — kombinacja `--mount` (montowanie katalogu hosta do wirtualnego systemu plików) z krokiem
blueprintu wskazującym na zamontowaną ścieżkę jest właściwym mechanizmem zamiast próby wystawienia
pliku przez tymczasowy serwer HTTP tylko po to, żeby `installPlugin` mógł go pobrać przez URL.

## Ograniczenia PHP skompilowanego do WebAssembly — o czym pamiętać

WordPress Playground uruchamia PHP jako WebAssembly (przez projekt `php-wasm`), nie natywny
interpreter PHP jak `frankenphp`/php-fpm. Konsekwencje praktyczne:
- **Rozszerzenia PHP wymagające kodu natywnego/systemowego** (niektóre rozszerzenia graficzne,
  niskopoziomowe operacje na plikach poza wirtualnym systemem plików) mogą nie być dostępne albo
  działać inaczej niż na natywnym PHP — sprawdzaj `phpinfo()`/`extension_loaded()` wewnątrz
  konkretnego środowiska przed założeniem pełnej zgodności z produkcyjnym serwerem klienta.
- **Wydajność** jest niższa niż natywny PHP (narzut warstwy WASM) — akceptowalna do demonstracji/
  testów funkcjonalnych, nie do miarodajnego testu wydajnościowego przed wdrożeniem produkcyjnym.
- **System plików jest wirtualny** (w pamięci procesu Node.js) — zmiany znikają razem z procesem,
  chyba że jawnie wyeksportowane przez `build-snapshot` (SKILL.md, przepis 5.3) albo zamontowany
  katalog hosta przez `--mount` jest zapisywalny i faktycznie tam kierowany.
- **SQLite jako baza** — WordPress domyślnie zakłada MySQL/MariaDB; Playground używa wtyczki
  integracyjnej SQLite tłumaczącej zapytania. Bardzo nietypowe zapytania SQL wtyczek pisanych pod
  konkretne rozszerzenia MySQL (np. funkcje specyficzne dla silnika) mogą się zachowywać inaczej —
  przy podejrzeniu takiego przypadku, testowa migracja na prawdziwy MySQL/MariaDB (np. przez
  `postgresql`... nie, MySQL nie jest omówiony w innym skillu tego serwera — potraktuj to ograniczenie
  jako świadomą granicę tego narzędzia, nie jako coś do obejścia w piaskownicy).

## Porównanie z `frankenphp` — kiedy które narzędzie

| Kryterium | `wp-playground` | `frankenphp` |
|---|---|---|
| Cel | Demonstracja/test WordPressa konkretnie | Dowolna aplikacja PHP (w tym WordPress, ale bez gotowej integracji blueprint) |
| Baza danych | SQLite wbudowane, zero konfiguracji | Aplikacja sama zarządza połączeniem (MySQL/PostgreSQL/SQLite przez PDO) |
| Czas startu | Kilkanaście sekund (kompilacja/inicjalizacja WordPressa) | Poniżej sekundy (zwykły interpreter PHP) |
| Konfiguracja stanu startowego | Deklaratywny blueprint JSON | Ręczna (skrypty/migracje aplikacji) |
| Wydajność runtime | Niższa (warstwa WASM) | Natywna (Zend Engine bezpośrednio) |
| Elastyczność | Ograniczona do tego, co obsługuje Playground | Pełna — dowolna aplikacja PHP, dowolne rozszerzenia zainstalowane w kompilacji |

**Zasada wyboru:** potrzebujesz szybko pokazać/przetestować WordPress z konkretnym motywem/wtyczką
bez zakładania bazy danych → `wp-playground`. Potrzebujesz uruchomić dowolną aplikację PHP klienta
(Laravel, Symfony, WordPress z prawdziwym MySQL, czysty skrypt) z pełną wydajnością i kontrolą →
`frankenphp`.

## Diagnostyka: serwer nie odpowiada po starcie

Jeśli `curl` po `wp-playground server --blueprint=... --port=PORT &` zwraca błąd połączenia zamiast
kodu HTTP, najpierw sprawdź czas — inicjalizacja WordPressa w WASM trwa rzędu kilkunastu sekund
(przepis 5.1 SKILL.md, 15 s w teście), nie jest to natychmiastowe jak lżejsze serwery (`caddy`/
`frankenphp`). Odczekaj co najmniej tyle, ile trwało w teście referencyjnym, zanim uznasz, że coś
poszło źle, i sprawdź log procesu (przekierowany do pliku, nie tylko stdout widoczny w ograniczonym
oknie `run_program`) pod kątem błędów pobierania zależności sieciowych przy pierwszym uruchomieniu.

## Wzorzec bezpiecznego zamykania serwera w skrypcie zadania

```bash
wp-playground server --blueprint=blueprint.json --port=18095 > serwer.log 2>&1 &
SPID=$!
sleep 15
# ... praca z serwerem (curl, zrzut ekranu przegladarka, itp.) ...
kill $SPID 2>/dev/null
wait $SPID 2>/dev/null
```
Ten sam wzorzec (uruchom w tle, zapamiętaj PID, poczekaj na gotowość, pracuj, `kill`+`wait` na
koniec) obowiązuje dla każdego serwera HTTP uruchamianego w piaskownicy tego zadania — spójne z
`caddy`/`frankenphp`/`syncthing` (patrz ich skille).

## Zmienne środowiskowe `$WP_PLAYGROUND_*`

Zgodnie z konwencją widoczną u innych narzędzi Node CLI na tym serwerze (np. `web-ext` z
`$WEB_EXT_*`), część opcji `wp-playground` bywa też ustawialna przez zmienne środowiskowe zamiast
flag wiersza poleceń — przydatne przy współdzieleniu tej samej konfiguracji między kilkoma
wywołaniami w jednym skrypcie zadania bez powtarzania długiej listy flag. Sprawdzaj `--help` danej
podkomendy pod kątem wzmianek `$ZMIENNA` przy każdej opcji, zamiast zakładać nazwę przez analogię.

## Podkomenda `php` — uruchomienie samego silnika bez WordPressa

`wp-playground php` ma uruchamiać sam interpreter PHP.wasm (bez ładowania WordPressa) z opcjonalnie
zamontowanymi katalogami (`--mount`/`--mount-dir`) i zdefiniowanymi stałymi (`--define`/
`--define-bool`/`--define-number`). W tej sesji próba wywołania z samym `--mount` bez dodatkowego
blueprintu/parametru wskazującego konkretny plik wejściowy **nie dała widocznego wyjścia** — pełna,
potwierdzona składnia uruchomienia KONKRETNEGO skryptu przez tę podkomendę nie została ustalona w
dostępnym czasie tej sesji. **Dla prostego uruchomienia skryptu PHP bez WordPressa na tym serwerze
używaj zamiast tego `frankenphp php-cli skrypt.php`** (patrz jego skill) — to zweryfikowane,
niezawodne narzędzie do dokładnie tego zadania; wracaj do `wp-playground php` tylko wtedy, gdy
zależy Ci akurat na środowisku PHP.wasm z rozszerzeniami Playground (np. test zgodności z konkretną,
niestandardową wersją PHP z listy `--php`, której `frankenphp` nie oferuje).

## Pełna lista wersji PHP dostępnych przez `--php`

Potwierdzone bezpośrednio z `--help`: `8.5`, `8.4`, `8.3` (domyślna), `8.2`, `8.1`, `8.0`, `7.4`,
`5.2`. Rozpiętość od bardzo nowego PHP 8.5 do archaicznego 5.2 czyni to narzędzie użytecznym do
szybkiego sprawdzenia, czy stary kod wtyczki/motywu klienta (pisany dekadę temu) w ogóle URUCHAMIA
SIĘ na nowoczesnym PHP, zanim zaplanuje się jego migrację — test niemożliwy do łatwego odtworzenia
innym narzędziem na tym serwerze bez instalowania osobno każdej z tych ośmiu wersji PHP — realna
oszczędność czasu przy audycie starszego kodu klienta przed decyzją o modernizacji.

## Bezpieczeństwo materiału demonstracyjnego

Domyślne hasło administratora ustawione krokiem `login` w przykładach tego skilla (`password`) jest
CELOWO trywialne — to środowisko demonstracyjne, efemeryczne, znikające razem z procesem (albo
eksportowane jawnie przez `build-snapshot`). Jeśli migawka `build-snapshot` ma trafić DALEJ niż do
jednorazowego podglądu przez zespół Danaco (np. zostać przekazana klientowi jako punkt startowy) —
zawsze nadpisz hasło w kroku `login` na coś unikalnego przed eksportem, żeby nie rozpowszechniać
znanego, trywialnego hasła administratora w materiale, który może zostać uruchomiony przez kogoś
innego.
