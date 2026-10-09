---
name: php-narzedzia-jakosci
description: "Paczka trzech narzędzi jakości kodu PHP — php-cs-fixer (formatowanie wg PSR-12/Symfony), psalm (analiza statyczna typów, wykrywanie błędów bez uruchamiania kodu) i phpactor (serwer refaktoryzacji/nawigacji, też jako LSP). Sięgaj po tę paczkę przy każdej pracy nad kodem PHP klienta — formatowanie przed commitem, wykrycie błędów typów przed wdrożeniem, nawigacja/podpowiedzi bez pełnego IDE. To odpowiednik zestawu ruff+mypy+jedi dla PHP zamiast Pythona."
license: php-cs-fixer — MIT; psalm — MIT; phpactor — MIT. Wszystkie bez ograniczeń użycia komercyjnego.
---

# php-narzedzia-jakosci — php-cs-fixer, psalm, phpactor

## 1. Do czego służy i kiedy sięgać (paczka trzech uzupełniających się narzędzi)

Trzy narzędzia pokrywające różne, uzupełniające się warstwy jakości kodu PHP: **php-cs-fixer**
zmienia STYL kodu (wcięcia, spacje, nawiasy klamrowe) do zgodności ze standardem (PSR-12, Symfony i
inne), nie zmieniając zachowania programu. **psalm** analizuje kod STATYCZNIE (bez uruchamiania) pod
kątem błędów typów, martwego kodu, potencjalnych `null`-i tam, gdzie ich nie oczekiwano — to, co w
Pythonie robi `mypy`, w PHP (języku bez obowiązkowego, silnego typowania) jest szczególnie wartościowe.
**phpactor** to serwer nawigacji/refaktoryzacji (nazwa klasy → lokalizacja pliku, podpowiedzi
autouzupełniania, przenoszenie klas z poprawą odwołań) — działa jako CLI albo jako serwer LSP dla
edytora.

**Mocne strony:**
- Trzy narzędzia pokrywają trzy różne pytania: "czy styl jest poprawny" (php-cs-fixer), "czy typy się
  zgadzają" (psalm), "gdzie jest ta klasa/co tu podpowiedzieć" (phpactor) — używane razem dają pełny
  obraz jakości bez nakładania się zakresów.
- `php-cs-fixer --dry-run --diff` pokazuje DOKŁADNIE, co by się zmieniło, przed zapisem.
- `psalm` wykrywa błędy, których PHP bez włączonego `strict_types` nigdy by nie zgłosił w runtime
  (np. przekazanie złego typu do funkcji, dopóki nie trafi na ścieżkę kodu, która faktycznie użyje
  wartości w sposób ujawniający niezgodność).
- `phpactor class:search`/`complete` dają natychmiastową nawigację bez uruchamiania pełnego IDE.

**Kiedy NIE używać i czym zastąpić:**
- Analiza bezpieczeństwa (SQL injection, XSS) głębsza niż podstawowe reguły typów — `psalm` ma
  własny tryb taint analysis (`--taint-analysis`, nie testowany w tej sesji), ale dla pełnego DAST
  sięgnij po `zap` na działającej aplikacji.
- Refaktoryzacja na dużą skalę wielu plików wg gotowego przepisu — żadne z tych trzech narzędzi nie
  ma katalogu gotowych "recipes" jak `openrewrite` dla Javy; `phpactor` refaktoryzuje punktowo
  (jedna klasa/metoda naraz), nie masowo wg reguły.
- Kod innych języków — wszystkie trzy narzędzia rozumieją wyłącznie PHP.

Nazwy plików konfiguracyjnych, których każde narzędzie szuka automatycznie w katalogu projektu
(dobrze mieć tę mapę pod ręką przy pierwszym kontakcie z nieznanym repozytorium klienta):
`.php-cs-fixer.php`/`.php-cs-fixer.dist.php` (php-cs-fixer), `psalm.xml`/`psalm.xml.dist` (psalm),
`.phpactor.json` (phpactor — ustawienia projektu, np. wskazanie niestandardowej lokalizacji
`vendor/`). Obecność któregokolwiek z tych plików w repozytorium klienta oznacza, że projekt ma już
własne, przemyślane ustawienia — sprawdź je PRZED narzuceniem własnych flag wiersza poleceń
(`--rules=@PSR12` z przepisu 4.1 nadpisuje/ignoruje `.php-cs-fixer.php`, jeśli podane jawnie).

## 2. Uruchamianie na serwerze Nexusa i warunki pracy agenta

Wszystkie trzy polecenia są w `PATH` przez `/danaco-nexus/danaco-programs/bin/`. Agent Nexusa uruchamia je przez
`run_program` w piaskownicy zadania — kod PHP klienta leży w katalogu roboczym zadania. Wszystkie
trzy pracują **w pełni offline**, bez sieci, bez okna, wyłącznie na CPU.

**Ważny warunek wstępny dla `psalm`:** wymaga PRAWDZIWEGO autoloadera Composera
(`vendor/autoload.php`) do rozwiązania przestrzeni nazw klas — sam plik `composer.json`
(deklaracja) BEZ wygenerowanego autoloadera nie wystarczy. Jeśli projekt klienta nie ma jeszcze
`vendor/` (np. świeże repozytorium bez `composer install`), uruchom najpierw:
```bash
composer dump-autoload
```
(dostępne w `PATH` jako `composer`, `/usr/bin/composer`) — generuje `vendor/autoload.php` z samej
struktury `composer.json`/`src/`, bez pobierania żadnych zależności z sieci, jeśli projekt ich nie
deklaruje.

## 3. Przegląd poleceń i opcji istotnych w praktyce

### php-cs-fixer
| Opcja | Działanie |
|---|---|
| `fix ŚCIEŻKA --rules=@PSR12` | formatuje wg zestawu reguł PSR-12 |
| `--dry-run --diff` | pokazuje różnicę BEZ zapisu |
| `--rules=@Symfony` | alternatywny, bardziej rozbudowany zestaw reguł stylu Symfony |
| (bez `--rules`) | używa `.php-cs-fixer.php`/`.dist.php` z katalogu projektu, jeśli istnieje |

### psalm
| Opcja | Działanie |
|---|---|
| `--init KATALOG POZIOM` | generuje `psalm.xml` (poziom 1 = najsurowszy, wyższe liczby = łagodniejszy) |
| `--no-cache` | wymusza pełną analizę bez pamięci podręcznej (przydatne przy debugowaniu) |
| `--root=ŚCIEŻKA` | wskazuje katalog projektu, gdy nie jest bieżącym katalogiem |
| `--alter --issues=NAZWA --dry-run` | podgląd automatycznej naprawy wybranej klasy problemów |
| `--taint-analysis` | tryb śledzenia przepływu danych pod kątem wstrzyknięć (SQL/XSS) |

### phpactor
| Polecenie | Działanie |
|---|---|
| `class:search WZORZEC` | znajduje klasy pasujące do wzorca w projekcie |
| `complete [--format=json] stdin OFFSET` | podpowiedzi autouzupełniania w danym miejscu (treść ze stdin!) |
| `list` | pełna lista dostępnych poleceń |
| `worse:reflect KLASA` | pokazuje pełną refleksję klasy (metody, właściwości, typy) |

## 3a. Wiedza, która decyduje o jakości (sprawdzone 01.10.2026)

**Trzy warstwy, trzy pytania:** styl (`php-cs-fixer`: „czy wygląda jednolicie”), typy i logika
(`psalm`: „czy może się wywrócić”), bezpieczeństwo przepływu danych (`psalm --taint-analysis`:
„czy dane od użytkownika docierają do SQL/HTML/powłoki bez oczyszczenia”).

**Poziomy Psalma (`errorLevel` 1–8):** 1 = najsurowszy (także `mixed`), 8 = najłagodniejszy. Nowy
kod: poziom 1–2 od początku. Przejmowany projekt: start od poziomu, na którym błędów jest dziesiątki,
nie tysiące, plus **baseline** (przepis 4.15); poziom obniżaj o 1, gdy baseline się opróżni.
`psalm --init src 3` tworzy `psalm.xml` z `errorLevel="3"`.

**Kody wyjścia:** `psalm` — 0 brak błędów, **2** są błędy; `php-cs-fixer fix --dry-run` — 0 zgodny,
**8** są zmiany do wprowadzenia (bramka CI), inne — błąd konfiguracji/składni.

**Reguły ryzykowne php-cs-fixera** (`--allow-risky=yes`) zmieniają **zachowanie** kodu, nie tylko
wygląd: `strict_comparison` (`==` → `===`: `"1" == 1` było prawdą, teraz fałsz),
`declare_strict_types` (wywołania z niezgodnymi typami zaczynają rzucać `TypeError`). Włączaj je
osobnym commitem po testach, nigdy hurtem z formatowaniem.

**Formatowanie ≠ refaktoryzacja:** `@PER-CS` na `if($a==$b){return true;} return false;` daje
poprawne wcięcia i klamry, ale zostawia `} return false;` w jednej linii i nie upraszcza logiki —
od tego jest `rector` (skill `rector`).

## 4. Przepisy krok po kroku (przetestowane na ns341156)

Próby w `~/tmp/skille-proby/php-narzedzia-jakosci/`, plik testowy `src/Kalkulator.php` (klasa z
niesformatowanym stylem i brakującymi typami — celowo).

### 4.1 php-cs-fixer — podgląd zmian (dry-run z diff)
```
php-cs-fixer fix src --rules=@PSR12 --dry-run --diff
```
**Wynik próby:** 0,08 s, PHP CS Fixer **3.95.27**, kod wyjścia **8** (oznacza "są zmiany do
zastosowania", nie błąd), pełny diff pokazujący dokładnie: dodanie pustej linii po `<?php`, przejście
klamry klasy do nowej linii (styl PSR-12: `class X\n{`, nie `class X {`), dodanie spacji po
przecinkach w liście parametrów, usunięcie nadmiarowych spacji wewnątrz nawiasów.

### 4.2 php-cs-fixer — rzeczywiste zastosowanie
```
php-cs-fixer fix src --rules=@PSR12
```
**Wynik próby:** 0,07 s, kod 0, `Fixed 1 of 1 files`, plik zapisany zgodnie z podglądem z przepisu
4.1 — potwierdzone `cat` na wynikowym pliku, dokładna zgodność z zapowiedzianym diffem.

### 4.3 psalm — warunek wstępny: autoloader Composera
```
psalm --version
```
**Wynik próby PRZED `composer dump-autoload`:** błąd `Could not find any composer autoloaders...
Add a --root=[...] flag`, kod 1. **Po** `composer dump-autoload` (0,3 s, generuje
`vendor/autoload.php` z lokalnej struktury bez sieci) — `psalm --version` działa poprawnie:
**Psalm 6.18.1**.

### 4.4 psalm — pełna analiza typów, realne błędy wykryte
```
psalm --no-cache
```
**Wynik próby:** 0,07 s analizy, **10 błędów** na jednej małej klasie: `MissingReturnType` (metoda
bez zadeklarowanego typu zwracanego), `MissingParamType` (×2, oba parametry `dziel($a, $b)` bez
typu), `MixedOperand` (dzielenie wartości o nieznanym typie — `$a / $b` gdy `$a`/`$b` mogą być
czymkolwiek). Psalm dorzuca też podpowiedź: `Psalm can automatically fix 1 of these issues. Run
Psalm again with --alter --issues=ClassMustBeFinal --dry-run`.

### 4.5 phpactor — wyszukiwanie klasy
```
phpactor class:search Kalkulator
```
**Wynik próby:** 0,05 s, poprawny wynik z pełną ścieżką pliku, w pełni kwalifikowaną nazwą
(`Nexus\Kalkulator`), samą nazwą klasy i przestrzenią nazw osobno — natychmiastowa nawigacja "gdzie
jest ta klasa" bez otwierania IDE.

### 4.6 phpactor — podpowiedzi autouzupełniania (potwierdzona pułapka składni)
```bash
printf '<?php\nnamespace Nexus;\n$k = new Kalkulator();\n$k->' > test.php
OFFSET=$(wc -c < test.php)
phpactor complete --format=json stdin $OFFSET < test.php
```
**Wynik próby:** 0,06 s, poprawny JSON z dwiema podpowiedziami (`dodaj`, `dziel`) — każda z pełnym
`snippet` (gotowym do wstawienia szablonem z placeholderami parametrów), `documentation` (sygnatura
metody), `short_description`. **Potwierdzona, dwukrotna pułapka składni:** pierwsza próba z flagą
`--offset=N` dała błąd `The "--offset" option does not exist` (offset jest argumentem POZYCYJNYM,
nie flagą); DRUGA próba ze ŚCIEŻKĄ pliku na dysku (`phpactor complete plik.php 50`) dała błąd
`Could not locate file "plik.php", use "stdin" to read from STDIN` — **`complete` wymaga dosłownie
słowa `stdin` jako pierwszego argumentu I treści pliku podanej przez przekierowanie `< plik`**, nie
akceptuje ścieżki do prawdziwego pliku na dysku mimo że plik istnieje.

### 4.7 phpactor — pomoc i pełna lista poleceń
```
phpactor --help
```
**Wynik próby:** 0,04 s, `Phpactor 2026.06.23.0` (wersja z datą wydania zamiast klasycznego semver),
domyślne wywołanie bez argumentów pokazuje listę wszystkich dostępnych poleceń pogrupowanych wg
przestrzeni nazw (`class:*`, `worse:*`, `rpc:*` i inne) — dobry pierwszy krok przy odkrywaniu pełnych
możliwości narzędzia wykraczających poza `class:search`/`complete` pokazane w przepisach wyżej.

### 4.8 php-cs-fixer — preset `@PSR12` jawnie zamiast konfiguracji domyślnej
```bash
php-cs-fixer fix --rules=@PSR12 --dry-run --diff zle.php
```
**Wynik próby:** diff pokazuje DOKŁADNIE reguły PSR-12: spacja po przecinku w liście argumentów
(`$a,$b` → `$a, $b`), klamra otwierająca funkcję na WŁASNEJ linii (`) {` → `)\n{`), spójne wcięcie
`return` — `Found 1 of 1 files that can be fixed in 0.002 seconds`. Jawne `--rules=@PSR12` (zamiast
pliku `.php-cs-fixer.php` z przepisu 4.1) przydaje się przy jednorazowej kontroli zgodności ze
standardem BEZ zakładania/nadpisywania konfiguracji projektu klienta — dobry pierwszy krok audytu
stylu nieznanego kodu przed zaproponowaniem stałej konfiguracji.

### 4.9 phpactor — potwierdzona pułapka: nazwa polecenia z dokumentacji/intuicji nie istnieje
```bash
phpactor worse:reflect:class stdClass
```
**Wynik próby:** błąd — `There are no commands defined in the "worse:reflect" namespace. Did you
mean this? worse` — polecenie o tej nazwie NIE ISTNIEJE. Wywołanie samego `phpactor worse` (bez
dalszych segmentów) ujawnia RZECZYWISTE polecenia tej przestrzeni nazw: `worse:analyse` (diagnostyka
eksperymentalna) i `worse:dump-ast` (zrzut AST pliku) — **zawsze sprawdzaj dokładną nazwę polecenia
przez wywołanie samej przestrzeni nazw bez reszty ścieżki** zamiast zgadywać pełną nazwę z intuicji
wzorowanej na innych narzędziach (np. `class:reflect` istnieje, ale `worse:reflect:class` nie ma nic
wspólnego z rzeczywistą strukturą poleceń `worse:*`).

### 4.10 phpactor — druga potwierdzona pułapka nazewnictwa: `class:list` nie istnieje
```bash
phpactor class:list --format=json
```
**Wynik próby:** błąd — `Command "class:list" is not defined. Did you mean one of these? class:copy
class:inflect class:move class:new class:reflect` — **NIE MA** ogólnego polecenia listującego klasy
projektu pod tą nazwą; realny zestaw poleceń przestrzeni `class:` to kopiowanie/przenoszenie/
tworzenie/refleksja pojedynczej, KONKRETNIE wskazanej klasy (`class:search`, przepis 4.5, jest
najbliższym odpowiednikiem "wyszukiwania" w tej przestrzeni nazw). Razem z przepisem 4.9 — DWIE
niezależnie potwierdzone pułapki nazewnictwa w tej samej sesji testowej pokazują wspólny wzorzec:
przy phpactor NIGDY nie zakładaj nazwy polecenia analogicznej do innych narzędzi PHP/IDE, zawsze
zweryfikuj przez `phpactor --help`/`phpactor NAMESPACE` (bez reszty) najpierw.

### 4.11 phpactor — `status`: diagnostyka konfiguracji projektu
```bash
phpactor status
```
**Wynik próby:** 0,1 s, raport czytelny dla człowieka: wersja (`2026.06.23.0`), pliki konfiguracyjne
sprawdzone (`✘` gdy brak — "missing is not bad", nie błąd), oraz sekcja **Diagnostics** z realnymi
ostrzeżeniami o TYM KONKRETNYM projekcie testowym: `✔ Composer detected`, `✘ Git not detected. Some
operations which would have been better scoped to your project repository will now include vendor
paths`, `✘ Path "..." is not trusted and configuration will not be loaded from it` — dobry PIERWSZY
krok diagnostyczny na nieznanym projekcie klienta przed głębszą pracą z `class:search`/`complete`,
wykrywa warunki obniżające jakość/zasięg analizy (brak repo git, nieufana ścieżka).

### 4.12 php-cs-fixer — zastosowanie na stałe (bez `--dry-run`) i kontrola składni po fakcie
```bash
php-cs-fixer fix --rules=@PSR12 zle.php
php -l zle.php
```
**Wynik próby:** `Fixed 1 of 1 files` — plik faktycznie NADPISANY na dysku (kontrast do `--dry-run`
z przepisu 4.8, które tylko POKAZUJE diff): `function suma($a,$b) {` → `function suma($a, $b)\n{`,
`return $a+$b;` → `    return $a + $b;`. Kontrola `php -l` PO zastosowaniu poprawek potwierdza
`No syntax errors detected` — automatyczne poprawki formatowania nie naruszyły poprawności składniowej
kodu, bezpieczne do stosowania w pipeline CI bez ręcznej weryfikacji każdej zmiany.

### 4.13 psalm — błędy typów w kodzie „działającym” (sprawdzone 01.10.2026)
Klasa `Zamowienia` z `$_GET['klient']` sklejanym do SQL, `echo $_GET['tytul']` i metodą
`rabat(?array $z): float { return $z['kwota'] * 0.1; }`; `psalm --no-cache --output-format=compact`
(poziom 3) → kod 2:

| Linia | Problem | Znaczenie |
|---|---|---|
| 12, 18 | `PossiblyInvalidOperand` | `$_GET[...]` może być tablicą (`?klient[]=x`) — sklejanie wywoła błąd |
| 23 | `PossiblyNullArrayAccess` | `$z` może być `null` — brak obsługi przypadku |
| 5 | `UnusedClass` | klasa nigdzie nieużyta (w bibliotece — `@psalm-api` albo wyłączenie reguły) |

`psalm --stats` → `Psalm was able to infer types for 95.4545% of the codebase` — miara postępu
typowania projektu; zapisuj ją w raporcie przed i po.

### 4.14 psalm — analiza skażeń (taint) i jej granice
```bash
psalm --no-cache --taint-analysis --output-format=json | jq -r '.[] | "\(.type) \(.file_name):\(.line_from)"'
```
Wynik dla plików próbnych:
- `TaintedHtml`, `TaintedTextWithQuotes` — `echo "<h1>" . $_GET['tytul']` (XSS);
- `TaintedSql` — `$mysqli->query("… '" . $_GET['k'] . "'")`;
- `TaintedInclude` — `include $_GET['strona']`;
- `TaintedShell` — `shell_exec('ls ' . $_GET['kat'])`.

**Granica:** to samo sklejanie SQL z `$_GET` przekazane do `PDO::query()` (przez właściwość klasy i
przez parametr funkcji) **nie** zostało zgłoszone przez Psalm 6.18.1. Brak zgłoszenia ≠ brak
podatności: uzupełnij skanem wzorców (`semgrep`, skill `semgrep`) i przeglądem — szukaj `query(` /
`exec(` ze sklejanym tekstem; poprawny wzorzec to `prepare()` + `execute([$param])`.

### 4.15 psalm — baseline dla istniejącego projektu
```bash
psalm --no-cache --set-baseline=psalm-baseline.xml   # zapisuje obecne błędy (tu 11 wpisów <code>)
psalm --no-cache; echo $?                            # 0 — stare błędy wyciszone
# nowa funkcja: function nowa(?string $s): int { return strlen($s); }
psalm --no-cache; echo $?                            # 2 — PossiblyNullArgument (linia 26)
```
Baseline w repozytorium = bramka „nie pogarszaj”: CI odrzuca nowe błędy, stare spłaca się
stopniowo (`psalm --update-baseline` po naprawach usuwa nieaktualne wpisy).

### 4.16 php-cs-fixer — bezpieczne i ryzykowne reguły osobno
```bash
php-cs-fixer fix --dry-run --diff --rules=@PER-CS src/            # styl; kod 8, gdy są zmiany
php-cs-fixer fix --dry-run --diff --allow-risky=yes \
  --rules='@PER-CS,strict_comparison,declare_strict_types,array_syntax' src/
```
Drugi diff dokłada `declare(strict_types=1);` i `$a === $b` — przegląd i testy przed zapisem.
Konfigurację trwałą trzymaj w `.php-cs-fixer.dist.php` (z `->setRiskyAllowed(true)` tylko świadomie).

## 5. Jakość, wydajność, limity, pułapki

- **`psalm` wymaga `vendor/autoload.php`** (przepis 4.3) — `composer dump-autoload` jako pierwszy,
  obowiązkowy krok na projekcie bez `vendor/`.
- **`phpactor complete` przyjmuje TYLKO `stdin` jako pierwszy argument + treść przez przekierowanie,
  offset jako DRUGI argument pozycyjny** (przepis 4.6) — dwie niezależne, potwierdzone pułapki
  składni przy pierwszym kontakcie z tym poleceniem.
- **Kod wyjścia `php-cs-fixer` 8 przy dry-run z pending fixes** — nie jest to błąd, tylko sygnał "są
  zmiany do zastosowania"; odróżniaj od prawdziwych błędów (np. nieprawidłowa składnia PHP w pliku
  wejściowym, inny kod wyjścia).
- **`psalm` na istniejącym projekcie** — setki ustaleń na starcie są normalne; poziom startowy +
  baseline (sekcja 3a, przepis 4.15) zamiast wyłączania reguł.
- **Taint analysis nie widzi wszystkiego** (przepis 4.14: `PDO::query` ze sklejanym SQL niezgłoszone)
  — łącz z `semgrep` i przeglądem.
- **Reguły ryzykowne** php-cs-fixera zmieniają semantykę — osobny commit, testy.
- **Wydajność:** wszystkie trzy narzędzia na małym pliku testowym odpowiadają w ułamkach sekund
  (0,05–0,08 s) — dla realnego projektu klienta (setki plików) `psalm` (pełna analiza typów) będzie
  najwolniejszy z trójki, `php-cs-fixer`/`phpactor` (operacje punktowe/na wybranych plikach)
  pozostaną szybkie.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **`composer`** — warunek wstępny dla `psalm` (przepis 4.3); też do instalacji zależności projektu
  przed jakąkolwiek analizą wymagającą pełnego rozwiązania typów z bibliotek zewnętrznych.
- **`frankenphp`** — po sprawdzeniu jakości kodu, uruchomienie/test rzeczywistego działania aplikacji
  PHP (patrz jego skill) jako kolejny krok weryfikacji.
- **`lefthook`** — wpięcie `php-cs-fixer --dry-run`/`psalm` jako krok pre-commit dla repozytorium
  klienta z kodem PHP.
- **Weryfikacja wyniku:** kod wyjścia `php-cs-fixer fix` (0 po zastosowaniu = sukces), kod wyjścia
  `psalm` (0 = brak błędów na ustawionym poziomie surowości, niezerowy = znalezione problemy —
  parsuj `--output-format=json` do zliczenia wg typu problemu w automatycznej bramce jakości),
  `phpactor class:search` z niepustym wynikiem jako potwierdzenie, że dana klasa jest poprawnie
  rozpoznawalna przez narzędzia (przydatne po dużej refaktoryzacji/przenosinach plików).

Trzy narzędzia tej paczki dobrze ilustrują zasadę "właściwe narzędzie do właściwej warstwy" —
pokusa sprawdzenia WSZYSTKIEGO jednym poleceniem nie ma tu odpowiednika; systematyczna kontrola
jakości kodu PHP klienta to zawsze kolejność: styl (`php-cs-fixer`) → typy (`psalm`) → nawigacja/
refaktoryzacja punktowa (`phpactor`), w tej kolejności, bo poprawienie stylu jako pierwsze ułatwia
czytanie diffu z kolejnych, semantycznych zmian.

## 7. Licencja

Wszystkie trzy narzędzia (`php-cs-fixer`, `psalm`, `phpactor`) są na licencji **MIT** — bez
ograniczeń użycia komercyjnego.
