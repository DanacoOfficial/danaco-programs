---
name: rector
description: "Automatyczne przepisywanie i modernizacja kodu PHP — podnoszenie wersji języka (PHP 8.x), poprawa jakości kodu wg gotowych zestawów reguł, z podglądem różnic przed zapisaniem (dry-run) i precyzyjnym raportem, co zostało zmienione i dlaczego. Sięgaj po ten skill przy migracji starszego kodu PHP klienta na nowszą wersję PHP/frameworka, przy masowym stosowaniu jednej zmiany stylistycznej w całym repozytorium, albo jako automatyczny pierwszy krok przed ręcznym code review. Nie mylić z `php-cs-fixer`/formaterem stylu (Rector zmienia SEMANTYKĘ/STRUKTURĘ kodu wg reguł, nie tylko formatowanie) ani z samą analizą statyczną bez modyfikacji plików (do tego PHPStan/Psalm, jeśli dostępne w innym skillu)."
---

# rector — automatyczna modernizacja i refaktoryzacja kodu PHP

## 1. Do czego to służy i kiedy sięgać

**Miejsce w rejestrze Nexusa**: to jedyne narzędzie tej partii dedykowane **automatycznej, mechanicznej
modernizacji** kodu (zmiana samego kodu wg reguł), w odróżnieniu od skilli oceniających kod bez
zmieniania go (`zgodnosc-licencyjna-kodu`) albo generujących nowe artefakty obok kodu
(`automatyzacja-zadan-repo`).

Rector czyta kod PHP jako AST (drzewo składniowe), stosuje do niego zestaw zdefiniowanych
**przekształceń** (rules) i zapisuje wynik z powrotem jako poprawny kod PHP — mechanicznie, bez
udziału człowieka na etapie samej transformacji. Dwa główne zastosowania:

- **Modernizacja wersji** — automatyczne dostosowanie kodu do nowszej wersji PHP (np. `match`
  zamiast starego `switch`, typowanie właściwości, nowe funkcje języka) — zestawy `withPhpSets()`
  bundlowane z globalną instalacją (sekcja 6 wyjaśnia, że zestawy dla **frameworków** typu Laravel/
  Symfony to osobne pakiety Composer, nie bundlowane globalnie — przepis 13).
- **Jakość kodu** — uproszczenia niezależne od wersji PHP: usunięcie zbędnych `if`/`return`,
  ujednolicenie porównań (`==`→`===` tam, gdzie typy są już znane), jawne `return null` zamiast
  cichego "spadania" z funkcji bez zwracanej wartości.

**Mocne strony**: `--dry-run` pokazuje **dokładny diff** przed zapisaniem czegokolwiek — zero
niespodzianek; działa na **całych katalogach** naraz (setki plików jedną komendą); reguły są
**komponowalne** (zestawy gotowe jak `SetList::CODE_QUALITY` albo pojedyncze reguły wybrane ręcznie).

**Jak Rector "widzi" kod**: w odróżnieniu od prostych narzędzi opartych na wyszukiwaniu tekstu/wyrażeń
regularnych (`sd`, `sed`), Rector buduje pełne drzewo składniowe (AST) każdego pliku PHP, dzięki czemu
przekształcenia są **świadome kontekstu** — reguła zmieniająca `==` na `===` wie, czy typy po obu
stronach są już znane i bezpieczne do porównania ścisłego, zamiast ślepo podmieniać każde wystąpienie
tekstu `==`. To źródło zarówno mocy Rectora (bezpieczne, kontekstowe zmiany na dużą skalę), jak i jego
kosztu (potrzebuje poprawnego autoloadu/typów do najlepszych wyników — sekcja 2).

## 2. Kiedy NIE używać i czym zastąpić

- **Formatowanie stylu kodu** (spacje, wcięcia, kolejność `use`) bez zmiany struktury → `php-cs-fixer`
  (jeśli dostępny w rejestrze) — Rector **też** może zmieniać formatowanie jako efekt uboczny
  transformacji, ale to nie jego główny cel; do czystego formatowania jest szybszy, dedykowany
  formater.
- **Analiza bez modyfikacji plików** (chcesz tylko raport problemów, nie automatyczną naprawę) →
  narzędzie analizy statycznej (PHPStan/Psalm, poza zakresem tej partii) — Rector zawsze **modyfikuje**
  (albo w dry-run pokazuje, co by zmodyfikował), nie jest czystym linterem.
- **Kod bez żadnego automatycznego ładowania klas (autoload)** → Rector potrzebuje wiedzieć, jak
  wczytać klasy używane w analizowanym kodzie (przez `composer.json`/`-a`/`--autoload-file`) — na
  bardzo prostych skryptach bez definicji klas własnych to ograniczenie mniej istotne, ale przy
  większym projekcie brak poprawnego autoloadu daje gorsze/niepełne wyniki reguł zależnych od typów.
- **Chcesz zastosować konkretną, znaną z nazwy regułę "na pamięć"** → **zawsze weryfikuj najpierw**,
  że dana klasa reguły istnieje w zainstalowanej wersji (sekcja 5, przepis 6 — trzy nieudane próby w
  tej partii, klasa z popularnego tutorialu **nie istniała** w wersji 2.6.7).

## 3. Uruchamianie na serwerze Nexusa

| Polecenie | Ścieżka | Wersja potwierdzona |
|---|---|---|
| `rector` | `/danaco-nexus/danaco-programs/bin/rector` | 2.6.7 |

Rector to aplikacja PHP ze swoim **własnym** vendorem (`/danaco-nexus/danaco-programs/kod/rector/program/vendor/`)
— nie wymaga `composer install` w projekcie docelowym do **działania samego Rectora** (jego zależności
są już zainstalowane), ale **potrzebuje** poprawnego `composer.json`/autoloadu **analizowanego
projektu**, żeby poprawnie rozpoznawać klasy/typy w kodzie, który przekształca. Praca w pełni lokalna
na CPU, bez sieci (poza ewentualnym `--composer-based`, które czyta **lokalny** `composer.lock`
projektu, nie łączy się z siecią).

Katalog roboczy zadania jest wystarczający — nie trzeba żadnych modeli ani zasobów z
`/danaco-nexus/danaco-programs/modele`/`zasoby`. Wymaga pliku konfiguracyjnego `rector.php` (styl "fluent", zalecany w wersji 2.x):
```php
<?php
use Rector\Config\RectorConfig;
use Rector\Set\ValueObject\SetList;

return RectorConfig::configure()
    ->withPaths([__DIR__ . '/src'])
    ->withSets([SetList::CODE_QUALITY]);
```

## 4. Przegląd opcji istotnych w praktyce

Poniższy przegląd celowo pomija flagi rzadko używane w codziennej pracy (`--identifier`, `--port` —
związane z trybem serwera/demona Rectora do integracji z edytorami, poza zakresem CLI agenta) na
rzecz tych faktycznie użytych i sprawdzonych w przepisach sekcji 5.

`process` (alias `p`) — jedyna właściwa komenda robocza; pozostałe (`custom-rule`, `list-rules`,
`setup-ci`) są **oznaczone jako DEPRECATED** w wersji 2.6.7 (potwierdzone `rector list`), `validate-
config` (nowa, sprawdza higienę configu bez przetwarzania plików) i `composer-based` (pokazuje
reguły uruchamiane automatycznie na podstawie wersji zainstalowanych pakietów Composer) wciąż aktywne.

`-n`/`--dry-run` — pokaż diff, nie zapisuj (**kod wyjścia `2`**, gdy są zmiany do zastosowania —
sekcja 6, pułapka kodów wyjścia). `--only=KLASA` — ogranicz do jednej (powtarzalna flaga dla kilku)
**już zarejestrowanej** reguły. `--filter=WZORZEC` — ogranicz **pliki** wejściowe (podłańcuch ścieżki,
glob nazwy pliku, albo `tests` dla plików testowych). `--output-format=json` — wynik maszynowy
(`{"totals": {"changed_files": N, "errors": N}}`, w pełnej wersji także szczegóły per plik/regułę).
`--clear-cache` — wyczyść pamięć podręczną AST przed przebiegiem (przydatne po zmianie samej
konfiguracji reguł, żeby nie użyć nieaktualnego cache). `--max-changes=N` — zatrzymaj się po N
zmianach (wymusza tryb bez równoległości) — dobre do stopniowego wprowadzania dużej migracji małymi,
przeglądalnymi krokami zamiast jednego olbrzymiego commita. `-a`/`--autoload-file=PLIK` — dodatkowy
plik autoload, gdy `composer.json` projektu nie wystarcza. `--php` — ogranicz do reguł związanych z
wersją PHP (pomiń reguły jakości niezwiązane z konkretną wersją języka).

## 5. Przepisy krok po kroku (przetestowane na ns341156, 2026-09-28)

Projekt testowy: `src/Kalkulator.php` (proby/Kalkulator-przed.php) z trzema celowymi "zapaszkami
kodu" — porównanie `==` zamiast `===`, brak jawnego `return` na końcu funkcji, rozwlekłe `if
(...) { return true; } return false;`. Konfiguracja w `proby/rector.php` (`SetList::CODE_QUALITY`).
Pełny log w `proby/log-przebieg.txt`.

**1. Wersja**
```bash
rector --version
```
Wynik: `Rector 2.6.7`.

**2. Lista poleceń — ujawnia deprecjacje**
```bash
rector list
```
Wynik: `process [p]` (aktywne), `validate-config` (aktywne, nowe), oraz **trzy** polecenia oznaczone
`[DEPRECATED]`: `custom-rule`, `list-rules`, `setup-ci` — warto to wiedzieć, zanim poleganie na
którymś z nich w skrypcie automatyzującym da nieoczekiwany komunikat w przyszłej wersji.

**3. Podgląd zmian (dry-run) — realna transformacja**
```bash
rector process --dry-run
```
Wynik: `1 file with changes`, diff pokazujący **trzy** zastosowane reguły: `UseIdenticalOverEqualWith
SameTypeRector` (`== 2` → `=== 2`), `ExplicitReturnNullRector` (dopisane `return null;` na końcu
funkcji bez jawnego zwrotu), `SimplifyIfReturnBoolRector` (`if(...){return true;}return false;` →
`return WARUNEK;`). **Prawdziwy kod wyjścia: `2`** (nie `1`!) — Rector używa `2` specyficznie do
zasygnalizowania "w dry-run: są zmiany do zastosowania".

**4. Zastosowanie zmian**
```bash
rector process
```
Wynik: identyczny diff, `1 file has been changed by Rector`, **kod wyjścia `0`**. Plik wynikowy
dokładnie w `proby/Kalkulator-po.php`.

**5. Ponowny dry-run — potwierdzenie stanu "czysto"**
```bash
rector process --dry-run
```
Wynik: `[OK] Rector is done!`, **kod wyjścia `0`** (nie `2` — bo tym razem faktycznie brak zmian do
zaproponowania). Dobra bramka CI: `2` = "kod wymaga modernizacji", `0` po zastosowaniu = potwierdzenie
zbieżności.

**6. Reguła po nazwie klasy — skąd wziąć poprawną nazwę (poprawione 01.10.2026)**
Wcześniejsza wersja skilla twierdziła, że `StrContainsRector` nie istnieje — to była zła ścieżka
klasy (`…\Identical\…`). Poprawna nazwa pochodzi z wyniku Rectora, nie z pamięci:
```bash
rector process --dry-run --output-format=json | jq -r '.file_diffs[].applied_rectors[]'
# Rector\Php80\Rector\NotIdentical\StrContainsRector …
rector process --dry-run --only='Rector\Php80\Rector\NotIdentical\StrContainsRector'
```
Wynik: `Applied rules: * StrContainsRector`. Wzorzec pracy: uruchom szeroki zestaw na próbce,
skopiuj pełne nazwy z `applied_rectors`, dopiero je wpisuj do `--only`/`withRules()`/`withSkip()`.

**7. Filtrowanie plików**
```bash
rector process --dry-run --filter='StrposDemo'
```
Wynik: `[OK] Rector is done!` — `--filter` poprawnie zawęża zbiór plików (tu: brak zmian, bo
`CODE_QUALITY` nie obejmuje wzorca w tym konkretnym pliku, zgodnie z przepisem 6).

**8. Czyszczenie pamięci podręcznej**
```bash
rector process --clear-cache --dry-run
```
Wynik: `[OK] Rector is done!` — flaga działa bez błędu, brak wpływu na wynik przy braku zmian.

**9. Deprecjacja `--rules-summary`**
```bash
rector process --dry-run --rules-summary
```
Wynik: `[WARNING] The "--rules-summary" option is deprecated and will be removed. Use
"--output-format=json" instead`.

**10. Zachowanie przy błędzie składni**
```bash
rector process src/Zly.php --dry-run
```
(Plik z celowo brakującym nawiasem.) Wynik: `[ERROR] Could not process "src/Zly.php" file, due to:
"Syntax error, unexpected '{', expecting T_VARIABLE". On line: 3`, **kod wyjścia `1`** — trzeci,
odrębny kod wyjścia w tej partii (`0`=czysto, `1`=błąd przetwarzania, `2`=są zmiany w dry-run).

**11. Wyjście JSON**
```bash
rector process --dry-run --output-format=json
```
Wynik: `{"totals": {"changed_files": 0, "errors": 0}}` — czysta struktura do bramki CI bez
parsowania tekstu konsoli.

**12. Reguły powiązane z wersją zainstalowanego pakietu Composer**
```bash
rector composer-based
```
Wynik: `[WARNING] No composer package bound rule is loaded` — nasz minimalny `composer.json` (bez
prawdziwych zależności) nie wyzwolił żadnej reguły tego typu; na realnym projekcie z zależnościami
(np. konkretna wersja Laravela) to polecenie pokazuje, które reguły **automatycznie** aktywują się
dzięki wykrytej wersji pakietu.

**13. Zestawy frameworkowe (Symfony/Laravel/PHPUnit) — osobne pakiety, ograniczenie architektury**
```bash
composer require --dev rector/rector-symfony --no-interaction --no-scripts
```
Wynik: `Installing rector/rector-symfony (1.1.0)` — **potwierdza**, że zestawy reguł dla konkretnych
frameworków to **osobne pakiety Composer** (`rector/rector-symfony`, analogicznie `rector/rector-
laravel`, `rector/rector-phpunit`), **nie** dołączone domyślnie do globalnej instalacji
`/danaco-nexus/danaco-programs/bin/rector`. Próba użycia zainstalowanego w ten sposób zestawu
(`SymfonySetList::SYMFONY_64`, nazwa zweryfikowana wprost w kodzie źródłowym pakietu — nie zgadywana,
lekcja z przepisu 6) z globalnym binarnym `rector`:
```bash
rector process --dry-run --config=rector-symfony.php
rector process --dry-run --config=rector-symfony.php -a vendor/autoload.php   # nawet z jawnym autoload
```
Wynik **obu prób**: `[ERROR] Interface "Rector\Set\Contract\SetListInterface" not found`. **Wniosek
architektoniczny**: globalny `/danaco-nexus/danaco-programs/bin/rector` ma **własny, niezależny** `vendor/` — pakiet
frameworkowy zainstalowany lokalnie w projekcie oczekuje wersji rdzenia `rector/rector` zgodnej z tym,
z czym był wydany, co może nie pasować do globalnie wbudowanej wersji 2.6.7. **To nie błąd
konfiguracji, tylko niezgodność dwóch niezależnych sposobów instalacji tego samego narzędzia.**
**Praktyczny wniosek**: do zestawów frameworkowych zainstaluj `rector/rector` **razem** z
rozszerzeniem **w projekcie** (`composer require --dev rector/rector rector/rector-symfony`) i
uruchamiaj przez `vendor/bin/rector` z tego projektu — dokładnie zgodnie z własną podpowiedzią
narzędzia (`rector --help` → `Help: The process command will run Rector main feature: vendor/bin/
rector`). Globalny plik z rejestru Nexusa pozostaje w pełni funkcjonalny dla zestawów **rdzeniowych**
(`CODE_QUALITY`, `withPhpSets()` — przepisy 1–11, wszystkie potwierdzone działające), ale nie dla
rozszerzeń frameworkowych instalowanych osobno.

## 5a. Migracja wersji PHP i typowanie — strategia (sprawdzone 01.10.2026, Rector 2.6.7)

**Plik próbny:** klasa w stylu PHP 7 (właściwości przypisywane w konstruktorze, `strpos() !== false`,
`switch` zwracający napisy, domknięcie w `array_map`, `isset($v) ? $v : 0.23`), `composer.json` z
`"require": {"php": ">=8.3"}`.

**Przepis 14 — podniesienie składni do wersji z `composer.json`.**
```php
return RectorConfig::configure()
    ->withPaths([__DIR__ . '/src'])
    ->withPhpSets();          // bez argumentów: wersja z require.php w composer.json
```
`rector process --dry-run` → kod 2, zastosowane reguły: `ClassPropertyAssignToConstructorPromotionRector`
(`__construct(private $numer, private $kwota)`), `StrContainsRector` (`str_contains(...)`),
`ChangeSwitchToMatchRector` (`return match ($kod) {…}`), `ClosureToArrowFunctionRector`
(`fn($x) => $x * 2`), `TernaryToNullCoalescingRector` (`$vat ?? 0.23`).

**Pułapka semantyczna — `switch` → `match`:** `switch` porównuje luźno (`==`), `match` ściśle (`===`).
Sprawdzone w PHP: `s("1")` (switch, `case 1`) → `"nowa"`, `m("1")` (match, `1 =>`) → `"nieznana"`.
Jeśli kod dostaje napisy z formularza/bazy, a `case` ma liczby — zmiana zachowania. Przed
zatwierdzeniem: testy z danymi typu „jak z produkcji” albo `withSkip([ChangeSwitchToMatchRector::class])`.

**Przepis 15 — typy zwracane stopniowo (`withTypeCoverageLevel`).**
```php
    ->withPreparedSets(deadCode: true, codeQuality: true)
    ->withTypeCoverageLevel(5);     // potem 10, 20, 50 …
```
Na pliku próbnym poziom 5 nie dodał żadnego typu; poziom 50 dodał `czyKorekta(): bool`,
`status($kod): string`, `netto($vat): int|float`. Podnoś poziom co commit i uruchamiaj testy oraz
`psalm`/`phpstan` między krokami — typ zwracany w metodzie publicznej to zmiana kontraktu dla klas
dziedziczących.

**Przepis 16 — `deadCode` wymaga przeglądu.** `RemoveUnusedVariableAssignRector` zamienił
`$ceny = array_map(fn …, [1, 2]);` na samo `array_map(fn …, [1, 2]);` — przypisanie usunięte, ale
bezużyteczne wywołanie zostało. Rector usuwa to, co umie udowodnić; resztę dokończ ręcznie.

**Kolejność migracji projektu klienta:**
1. Testy przechodzą na obecnej wersji; `composer.json` ma docelowe `require.php`.
2. `withPhpSets()` — osobny commit, przegląd pułapek semantycznych (`switch`→`match`, porównania).
3. `withPreparedSets(deadCode: true)` — osobny commit.
4. `withTypeCoverageLevel(N)` rosnąco — po commicie na poziom, z analizą statyczną.
5. `codeQuality`, `earlyReturn` — na końcu; formatowanie (`php-cs-fixer`, skill
   `php-narzedzia-jakosci`) po Rectorze.
6. W CI: `rector process --dry-run` (kod 2 = zaległa modernizacja) — blokujące dopiero po migracji.

## 6. Jakość, wydajność, limity, typowe pułapki

- **PUŁAPKA KRYTYCZNA POTWIERDZONA TESTEM — trzy różne kody wyjścia**: `0` (brak zmian/zmiany
  zastosowane pomyślnie), `1` (błąd przetwarzania pliku — np. zła składnia), `2` (dry-run: są zmiany
  oczekujące). Skrypt CI musi rozróżniać `1` od `2` — pierwsze to prawdziwy problem wymagający
  interwencji, drugie to normalny, oczekiwany sygnał "kod można zmodernizować".
- **Nazwy klas reguł bierz z `applied_rectors` w wyniku JSON** (przepis 6), nie z pamięci —
  przestrzenie nazw reguł (`…\Php80\Rector\NotIdentical\…`) łatwo pomylić.
- **Pułapka semantyczna `switch`→`match`** (przepis 14) — ścisłe porównanie zamiast luźnego.
- **Pułapka deprecjacji API configu**: `SetList::PHP_80`/`PHP_81`/itd. (per-wersja) oznaczone jako
  przestarzałe na rzecz `withPhpSets()`/`withPhpLevel()` w wersji 2.x — jeśli kopiujesz przykład
  configu z dokumentacji sprzed dużej aktualizacji Rectora, sprawdź, czy nie ostrzega o deprecjacji
  przy pierwszym uruchomieniu.
- **Wydajność potwierdzona**: przebieg na pojedynczym, kilkunastowierszowym pliku — poniżej 1 sekundy
  łącznie z uruchomieniem PHP i wczytaniem configu. Dla większych projektów (setki plików) czas
  rośnie proporcjonalnie do liczby plików i liczby aktywnych reguł — `--clear-cache` warto stosować
  świadomie (po zmianie samej konfiguracji), nie przy każdym uruchomieniu (cache przyspiesza kolejne
  przebiegi na niezmienionych plikach).
- **Jakość na poziomie studia**: przy migracji kodu klienta zawsze **najpierw** `--dry-run` na całym
  repozytorium i przegląd diffu **przed** zastosowaniem — nawet dobrze przetestowane reguły mogą
  zmienić kod w sposób technicznie poprawny, ale niezgodny z konwencjami zespołu/klienta (np.
  `ExplicitReturnNullRector` dodające jawne `return null;` wszędzie może być niezgodne z preferowanym
  stylem niektórych zespołów). Traktuj Rector jako **asystenta proponującego** zmiany, nie
  automatyczny, bezkrytyczny commit.
- **Limit środowiskowy**: brak internetu poza pośrednikiem oznacza, że rozszerzenia frameworkowe
  (przepis 13) trzeba pobierać z Packagist przez port 443, tak jak każdy inny ruch HTTPS w tej
  piaskownicy — nie ma trybu w pełni offline dla pakietów spoza rdzeniowej instalacji.
- **Limit**: Rector **nie rozumie** intencji biznesowej kodu — stosuje wyłącznie mechaniczne,
  składniowo-poprawne przekształcenia zdefiniowane w regułach; zawsze uruchom pełny zestaw testów
  projektu **po** zastosowaniu zmian, nie tylko przegląd diffu.

- **`rector process --max-changes` → migracje etapowe**: dla dużego, ryzykownego przepisania (np.
  setki plików naraz) `--max-changes=20` ogranicza jeden przebieg do 20 zmian, zostawiając resztę
  nietkniętą — pozwala przeglądać i commitować migrację w małych, bezpiecznych partiach zamiast
  jednego olbrzymiego, trudnego do zrecenzowania commita.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **`rector process` → `mix format`/`swift format`/`taplo format`** (inne skille tej partii): Rector
  to odpowiednik tych narzędzi dla PHP, ale o szerszym zakresie (semantyka, nie tylko styl) — po
  zastosowaniu zmian Rectora warto dodatkowo przepuścić kod przez dedykowany formater stylu (jeśli
  osobny od Rectora w danym projekcie), żeby ujednolicić białe znaki, które Rector mógł zostawić w
  stanie "technicznie poprawnym, ale niekoniecznie ładnym".
- **`rector process` → `lefthook`**: krok `pre-commit`/CI sprawdzający `rector process --dry-run`
  (kod wyjścia `2` = "kod wymaga modernizacji" — decyzja zespołu, czy to blokuje merge, czy tylko
  ostrzega) — ten sam wzorzec bramki jakości co w innych skillach tej partii (`mix format`, `swift
  format`, `taplo lint`).
- **`rector composer-based` → planowanie migracji frameworka**: przed dużą migracją (np. Symfony 5→6)
  to polecenie pokazuje, które reguły **automatycznie** się aktywują na podstawie już
  zaktualizowanego `composer.json` — dobry pierwszy krok do oszacowania zakresu automatycznej pomocy
  przed ręczną pracą nad resztą.
- **Weryfikacja wyniku dla agenta**: kod wyjścia `0`/`1`/`2` (sekcja 6) jako precyzyjna bramka bez
  parsowania tekstu; `--output-format=json` dla integracji z raportem zbiorczym; **zawsze** uruchom
  testy projektu (`phpunit`/inne) po zastosowaniu zmian jako ostateczne potwierdzenie, że mechaniczna
  transformacja nie zepsuła zachowania programu — sam fakt "Rector zakończył się bez błędu" potwierdza
  tylko poprawność składniową wyniku, nie poprawność logiczną, a mechaniczna transformacja AST z
  definicji nie ma pojęcia o testach jednostkowych, które mogłyby wykryć subtelną regresję zachowania.

- **Zakres przetestowany:** `CODE_QUALITY` (przepisy 3–5), `withPhpSets()` z wersją z `composer.json`
  (przepis 14), `withPreparedSets(deadCode, codeQuality)` i `withTypeCoverageLevel` (przepisy 15–16).
  Inne zestawy (`earlyReturn`, `naming`, `privatization`) — najpierw `--dry-run` na próbce.

## 8. Licencja

Rector (`rector/rector`, instalacja globalna i rdzeń) — MIT — bez ograniczeń użycia komercyjnego.
Rozszerzenia frameworkowe (`rector/rector-symfony`, `rector/rector-laravel`, `rector/rector-phpunit` —
osobne pakiety Composer, przepis 13) — również MIT, ale wymagają **osobnej** instalacji projektowej;
sprawdź plik `LICENSE` konkretnego pakietu przy pierwszym użyciu, niezależnie od licencji rdzenia.
Brak modeli AI, brak zależności od sieci przy pracy z zestawami rdzeniowymi (przepisy 1–11 w pełni
offline) — sieć potrzebna wyłącznie przy instalacji rozszerzeń frameworkowych (przepis 13).
