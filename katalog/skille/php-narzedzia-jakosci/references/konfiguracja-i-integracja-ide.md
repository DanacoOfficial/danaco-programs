# php-narzedzia-jakosci — pliki konfiguracyjne, integracja LSP, wzorce CI

## Pełny przykład `.php-cs-fixer.php` (konfiguracja projektu zamiast flag wiersza poleceń)

```php
<?php
$finder = (new PhpCsFixer\Finder())
    ->in(__DIR__ . '/src')
    ->exclude('vendor');

return (new PhpCsFixer\Config())
    ->setRules([
        '@PSR12' => true,
        'array_syntax' => ['syntax' => 'short'],
        'no_unused_imports' => true,
        'ordered_imports' => true,
    ])
    ->setFinder($finder);
```
Z tym plikiem w katalogu projektu samo `php-cs-fixer fix` (bez `--rules`) stosuje dokładnie te
reguły — właściwy sposób na utrwalenie standardu stylu Danaco dla konkretnego repozytorium klienta
zamiast powtarzania `--rules=@PSR12` w każdym wywołaniu/hooku.

## Pełny przykład `psalm.xml` z rosnącą surowością

```xml
<?xml version="1.0"?>
<psalm errorLevel="4" resolveFromConfigFile="true"
       xmlns="https://getpsalm.org/schema/config">
    <projectFiles>
        <directory name="src" />
        <ignoreFiles>
            <directory name="vendor" />
        </ignoreFiles>
    </projectFiles>
    <issueHandlers>
        <MissingParamType errorLevel="info" />
        <MixedOperand errorLevel="info" />
    </issueHandlers>
</psalm>
```
`errorLevel` główny (1 = najsurowszy, 8 = najłagodniejszy) ustawia domyślny próg dla WSZYSTKICH
reguł; `<issueHandlers>` pozwala obniżyć/podnieść próg POJEDYNCZEJ kategorii problemu bez zmiany
globalnego poziomu — dokładnie ten wzorzec (ogólny poziom + wyjątki punktowe) jest właściwym
podejściem do stopniowego wprowadzania Psalm w dużym, istniejącym projekcie klienta bez typowania:
zacznij od łagodnego poziomu głównego, potem podnoś surowość kategoria po kategorii w miarę
naprawiania kodu, zamiast od razu narzucać poziom 1 na cały projekt (efekt: tysiące ustaleń na
starcie, zniechęcające zamiast pomocne).

## `.phpactor.json` — konfiguracja projektu

```json
{
    "vendor_dir": "vendor",
    "code_transform.import_globals": true,
    "language_server_phpstan.enabled": false
}
```
Phpactor umie integrować się z dodatkowymi narzędziami analizy (PHPStan, obok wbudowanych funkcji)
przez rozszerzenia konfigurowalne w tym pliku — dla projektu klienta już używającego PHPStan zamiast
Psalm, `phpactor` może pełnić rolę wspólnej warstwy nawigacji/refaktoryzacji NIEZALEŻNIE od tego,
które narzędzie analizy typów zespół preferuje.

## Phpactor jako serwer LSP (nie tylko CLI)

Poza trybem CLI (przepisy głównego pliku), `phpactor` uruchomiony jako `phpactor language-server`
mówi tym samym protokołem LSP co narzędzia z paczki `serwery-jezyka-lsp` (patrz jej skill dla
ogólnego wzorca klienta JSON-RPC) — ta sama zasada dotycząca długożyjącego procesu nasłuchującego na
stdin, ta sama potrzeba `timeout` przy eksperymentowaniu z nieznanymi flagami, ten sam wzorzec
sekwencji `initialize`→żądanie→`shutdown`. Nie testowane osobno w tym skillu (tryb CLI pokrywa
potrzeby jednorazowej analizy/nawigacji bez narzutu utrzymywania sesji LSP), ale warto wiedzieć, że
ta możliwość istnieje dla głębszej integracji z własnym potokiem agenta.

## Wzorzec: bramka jakości PHP w jednym skrypcie (kolejność z sekcji 6 głównego pliku)

```bash
#!/bin/bash
set -e
echo "1. Styl kodu..."
php-cs-fixer fix src --dry-run --diff
echo "2. Autoloader..."
composer dump-autoload
echo "3. Typy i błędy statyczne..."
psalm --no-cache
echo "Wszystkie kontrole przeszly pomyslnie."
```
`set -e` zatrzymuje skrypt na pierwszym niepowodzeniu (niezerowy kod wyjścia) — dla `php-cs-fixer
--dry-run` pamiętaj o pułapce z SKILL.md (kod 8 przy oczekujących zmianach jest kodem NIEZEROWYM,
więc `set -e` przerwie skrypt nawet gdy to "tylko" propozycja zmian, nie błąd) — w praktycznym
skrypcie CI rozróżnij kod 8 (zmiany czekają na zaakceptowanie — informacyjne) od innych kodów
błędu (prawdziwa awaria narzędzia), zamiast traktować oba identycznie przez ślepe `set -e`.

## Format `--format=json` phpactor — pełny schemat (potwierdzony testem)

```json
{
  "suggestions": [
    {
      "type": "method",
      "name": "dodaj",
      "snippet": "dodaj(${1:\\$a}, ${2:\\$b})${0}",
      "label": "dodaj",
      "short_description": "pub dodaj($a, $b)",
      "documentation": "### Nexus\\Kalkulator::dodaj\n\n```php\n<?php public function dodaj($a, $b)\n```",
      "class_import": null,
      "name_import": null,
      "fqn": null,
      "range": null,
      "info": ""
    }
  ],
  "issues": []
}
```
Pole `snippet` używa składni placeholderów kompatybilnej z formatem snippetów LSP/VS Code
(`${1:$a}`, `${0}` jako pozycja końcowa kursora po wstawieniu) — bezpośrednio użyteczne przy budowie
własnej integracji edytorskiej bez dodatkowego tłumaczenia formatu. Pole `issues` (puste w tym
teście) niosłoby ewentualne ostrzeżenia dotyczące samego procesu podpowiadania (np. niekompletny
kontekst analizy) — warto je sprawdzać w integracji programowej, nie tylko `suggestions`.

## Kiedy `psalm --taint-analysis` ma sens

Tryb śledzenia skażenia danych (`--taint-analysis`, wspomniany w SKILL.md sekcja "kiedy NIE używać")
śledzi przepływ danych od ŹRÓDŁA (np. `$_GET`, dane z formularza) do UJŚCIA (np. zapytanie SQL,
`echo` do HTML) i ostrzega, gdy dane niezaufane trafiają do miejsca wrażliwego na wstrzyknięcie bez
sanityzacji po drodze. To realna, wartościowa analiza bezpieczeństwa NA POZIOMIE KODU ŹRÓDŁOWEGO —
uzupełniająca (nie zastępująca) dynamiczny skan `zap` na działającej aplikacji: `psalm
--taint-analysis` znajdzie potencjalny problem w kodzie, nawet jeśli akurat żadna ścieżka testowa
`zap` go nie uruchomiła; `zap` potwierdzi, czy problem faktycznie da się wykorzystać w praktyce na
żywej aplikacji. Nie testowane bezpośrednio w tej sesji (wymaga większego przykładu kodu z realnym
przepływem danych niż minimalna klasa testowa) — warta uwzględnienia przy audycie bezpieczeństwa
większego projektu PHP klienta.

## Automatyczna naprawa przez psalm (`--alter`)

```bash
psalm --alter --issues=UnnecessaryVarAnnotation --dry-run
psalm --alter --issues=UnnecessaryVarAnnotation
```
Ponad zwykłe wykrywanie, Psalm potrafi automatycznie NAPRAWIĆ część kategorii problemów (nie
wszystkie — wymaga jawnego wskazania konkretnego typu problemu przez `--issues`, rozdzielonych
przecinkiem przy kilku naraz). Zawsze najpierw `--dry-run` (podgląd), potem bez tej flagi
(zastosowanie) — analogiczny wzorzec bezpieczeństwa jak `--dry --print` w `jscodeshift` (skill
`automatyczna-refaktoryzacja-kodu`) czy `--dry-run --diff` w `php-cs-fixer` z tej samej paczki:
żadne z tych narzędzi automatycznej zmiany kodu nie powinno być stosowane od razu w trybie
docelowym bez wcześniejszego podglądu na kodzie klienta.

## Integracja trzech narzędzi z `lefthook` (pre-commit)

```yaml
# lefthook.yml
pre-commit:
  parallel: true
  commands:
    php-cs-fixer:
      glob: "*.php"
      run: php-cs-fixer fix {staged_files} --dry-run --diff
    psalm:
      glob: "*.php"
      run: psalm --no-cache {staged_files}
```
`parallel: true` uruchamia oba narzędzia jednocześnie zamiast sekwencyjnie — bezpieczne, bo
`php-cs-fixer` i `psalm` nie modyfikują się nawzajem (pierwszy w trybie `--dry-run` tylko czyta,
drugi tylko analizuje) — skraca czas oczekiwania na hook przy każdym commicie. Dla wariantu
NAPRAWIAJĄCEGO styl automatycznie przy commicie (nie tylko ostrzegającego) usuń `--dry-run` z
`php-cs-fixer` i dodaj krok `git add {staged_files}` po naprawie, żeby zmiany trafiły do tego samego
commita.

## Rozróżnianie kodów wyjścia — tabela zbiorcza dla całej paczki

| Narzędzie | Kod 0 | Kod niezerowy — znaczenie |
|---|---|---|
| `php-cs-fixer fix` (bez `--dry-run`) | zastosowano zmiany (albo nie było czego zmieniać) | błąd składni PHP w pliku wejściowym |
| `php-cs-fixer fix --dry-run` | brak zmian do zastosowania | **8** = są zmiany oczekujące (nie błąd!) |
| `psalm` | brak znalezionych problemów na ustawionym poziomie | znalezione problemy (liczba w komunikacie) |
| `phpactor class:search`/`complete` | zapytanie wykonane (niezależnie od liczby wyników) | błąd składni wywołania/nieznaleziony plik |

Ta tabela jest kluczowa przy budowaniu automatycznej bramki jakości w skrypcie agenta — ślepe
sprawdzanie "kod 0 = sukces" dla `php-cs-fixer fix --dry-run` błędnie zinterpretuje kod 8 (normalna,
oczekiwana sytuacja "są zmiany do zrobienia") jako awarię narzędzia.
