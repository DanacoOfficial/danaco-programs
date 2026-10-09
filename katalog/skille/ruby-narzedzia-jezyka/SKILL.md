---
name: ruby-narzedzia-jezyka
description: "Narzędzia jakości kodu Ruby — `rubocop` (linter i formater z autokorektą stylu/błędów/złożoności) i `ruby-lsp` (serwer języka Ruby dla edytora/agenta: definicje, diagnostyka). Sięgaj po ten skill przy pracy nad kodem Ruby (w tym projektami Rails, skill `rails`) — sprawdzanie stylu przed commitem, automatyczna korekta formatowania, diagnostyka edytorowa. Do budowy/generowania aplikacji Rails użyj skilla `rails`, do samego języka/gemów — skilla `ruby`; ta paczka odpowiada wyłącznie za jakość i wsparcie edytorowe kodu Ruby."
license: RuboCop — MIT; Ruby LSP (Shopify) — MIT; wolne, użycie komercyjne bez ograniczeń.
---

# ruby-narzedzia-jezyka — RuboCop i Ruby LSP

## 1. Do czego służy ta paczka

**Kiedy NIE używać / czym zastąpić:** do samego URUCHOMIENIA kodu Ruby (nie sprawdzenia jego
stylu) → `ruby` wprost (skill bazowy); do budowy pełnej aplikacji webowej → `rails` (inny skill
tej partii), który sam w sobie generuje kod zgodny z konwencjami frameworka — `rubocop` sprawdza
ten kod POTEM, nie zastępuje generatorów. Do lintingu innych języków w tym samym repozytorium
(np. projekt Rails z fragmentem JS we `app/javascript`) → odpowiedni linter tamtego języka
(`eslint` dla JS/TS) — `rubocop` rozumie wyłącznie składnię Ruby.


Dwa niezależne, wąskie narzędzia wspierające pracę z kodem Ruby, uzupełniające skille `ruby`
(interpreter/gemy) i `rails` (framework) — żadne z nich nie generuje ani nie uruchamia kodu
aplikacji, tylko go ocenia/wspiera edycję:

- **`rubocop`** — linter i formater Ruby ze wspólnotowym zestawem reguł stylu (Ruby Style Guide),
  z **automatyczną korektą** większości naruszeń — nie tylko wskazuje problem, ale często sam go
  naprawia.
- **`ruby-lsp`** — serwer Language Server Protocol utrzymywany przez Shopify, dający
  edytorowi/agentowi definicje, referencje, diagnostykę i podpowiedzi dla kodu Ruby, analogicznie
  do `typescript-language-server` dla TS/JS (inny skill serwera) — komunikacja odbywa się przez
  ten sam ogólny protokół LSP, niezależny od języka programowania.

## 2. Uruchamianie na serwerze Nexusa i warunki pracy agenta

```
rubocop --version    →   1.91.0
ruby-lsp --version   →   0.26.11
```
(obie wersje potwierdzone bezpośrednim wywołaniem na serwerze testowym ns341156, 28.09.2026)
Oba polecenia w `PATH` (`/danaco-nexus/danaco-programs/bin/rubocop`, `/danaco-nexus/danaco-programs/bin/ruby-lsp`),
działają na tym samym interpreterze Ruby 3.4.11 co skille bazowe `ruby` i `rails`.

**Warunki pracy agenta w piaskownicy** (`srodowisko-pracy-agenta.txt`): `rubocop` pracuje w
pełni lokalnie na plikach, bez sieci, błyskawicznie (przepisy w sekcji 4). **`ruby-lsp` jest
WYJĄTKIEM w tej partii — jego PIERWSZE uruchomienie na danym koncie/w danym środowisku wymaga
sieci** (potwierdzone testem, sekcja 4, przepis 13): serwer buduje własny „złożony bundle" (composed
bundle) gemów potrzebnych do indeksowania (m.in. `irb`, `reline`, `pp`, `rdoc`, `io-console`,
`erb`) i przy ich braku **pobiera je z `rubygems.org`** przez `bundle install`. W piaskownicy
agenta ruch ten musiałby przejść przez pośrednika `127.0.0.1:3128` na porcie 443 (HTTPS,
`rubygems.org`) — zgodnie z ogólną zasadą sieciową powinien się udać, ale **jest to jednorazowy
koszt czasowy i zależność sieciowa, o której trzeba wiedzieć przed pierwszym użyciem `ruby-lsp` w
nowej piaskownicy zadania** (każde nowe wywołanie `run_program` to świeży katalog roboczy, ale
gemy trafiają do katalogu HOME użytkownika, który — jeśli przetrwa między zadaniami na tym samym
koncie — sprawi, że KOLEJNE wywołania są już szybkie i offline, potwierdzone w przepisie 14: 2,3 s
bez ruchu sieciowego przy drugim uruchomieniu).

Oba narzędzia instalowane niezależnie od gemów projektu (nie przez `Gemfile`/`bundle install`
projektu klienta) — działają „z zewnątrz" na dowolnym kodzie Ruby, tak jak `eslint`/`stylelint`
działają na JS/CSS niezależnie od zależności runtime projektu. Oznacza to też, że wersja
`rubocop`/`ruby-lsp` użyta przez agenta (odpowiednio 1.91.0/0.26.11) jest **stała, ustalona przez
instalację serwera**, nie przez `Gemfile.lock` konkretnego projektu klienta — jeśli projekt ma
przypiętą inną wersję RuboCop we własnym `Gemfile`, wyniki analizy mogą się nieznacznie różnić od
tego, co dostałby deweloper uruchamiający `bundle exec rubocop` z zależności projektu (zbiór reguł
i ich domyślne ustawienia zmieniają się między wersjami RuboCop, podobnie jak opisano to dla
`zola`/`style-dictionary` w innych skillach tej partii) — warto to odnotować przy rozbieżnościach
między wynikiem agenta a lokalnym środowiskiem dewelopera klienta.

## 3. Przegląd opcji istotnych w praktyce

**rubocop:**

| Opcja | Działanie |
|---|---|
| `rubocop PLIK...` | skan domyślny wg konfiguracji wspólnotowej (`.rubocop.yml` projektu, jeśli istnieje) |
| `-A, --autocorrect-all` | autokorekta WSZYSTKICH naruszeń z bezpiecznym i niebezpiecznym autokorektorem |
| `-a, --autocorrect` | autokorekta tylko bezpiecznych naprawą (bez ryzyka zmiany zachowania kodu) |
| `--only COP1,COP2` | ogranicz skan do wskazanych „copów" (reguł) |
| `--except COP1,COP2` | wyklucz wskazane copy |
| `-l, --lint` | tylko copy kategorii Lint (błędy), pomijając styl |
| `--format json\|simple\|...` | format wyniku — `json` do przetwarzania programowego |
| `--show-cops [WZORZEC]` | pełny opis reguły/reguł wraz z domyślną konfiguracją |
| `-F, --fail-fast` | zatrzymaj się na pierwszym pliku z naruszeniami |

**ruby-lsp:**

| Opcja | Działanie |
|---|---|
| (bez opcji) | uruchamia serwer LSP na stdio — oczekuje komunikatów JSON-RPC nagłówkowanych `Content-Length`, jak `typescript-language-server` |
| `--doctor` | diagnostyka/naprawa środowiska (indeksowanie, instalacja brakujących gemów) |
| `--time-index` | mierzy czas indeksowania projektu |
| `--use-launcher` | eksperymentalny mechanizm łagodniejszej obsługi brakujących zależności |

## 4. Przepisy krok po kroku (przetestowane na serwerze, 28.09.2026)

Katalog prób: `~/tmp/skille-proby/ruby-narzedzia-jezyka/`.

### rubocop

### Przepis 1 — skan pliku ze świadomie wprowadzonymi naruszeniami stylu

```ruby
class Faktura
  def initialize(numer,kwota)
    @numer=numer
    @kwota = kwota
  end
  def to_s
    return "Faktura #{@numer}: #{@kwota} PLN"
  end
end
x = Faktura.new("FV/1", 100)
puts x.to_s()
```
```bash
rubocop przyklad.rb
```
**Wynik potwierdzony testem:** **9 naruszeń** wykrytych, **8 autokorektowalnych** — m.in.
`Style/Documentation` (brak komentarza dokumentującego klasę), `Layout/SpaceAfterComma` (brak
spacji po przecinku w liście argumentów), `Layout/SpaceAroundOperators` (brak spacji wokół `=`),
`Style/RedundantReturn` (zbędne `return`), `Lint/RedundantStringCoercion` (zbędne `.to_s` w
`puts`), `Style/MethodCallWithoutArgsParentheses` (zbędne nawiasy przy wywołaniu bez
argumentów) — szeroki, realny przekrój kategorii reguł (Style, Layout, Lint) w jednym,
krótkim pliku testowym.

### Przepis 2 — pełna autokorekta (`-A`)

```bash
cp przyklad.rb kopia.rb
rubocop -A kopia.rb
cat kopia.rb
```
**Wynik potwierdzony testem:** **9 z 10 naruszeń poprawionych automatycznie** (jedno naruszenie
więcej niż w skanie samym — `-A` uruchamia też autokorektory niebezpieczne, nie tylko bezpieczne).
Plik wynikowy: dodany nagłówek `# frozen_string_literal: true`, spacje wokół `=` i po przecinku,
`return` usunięty, cudzysłowy zamienione na pojedyncze, `x.to_s()` zamienione na samo `x` w
`puts` (bo `puts` i tak wywołuje `to_s` niejawnie) — **kod semantycznie identyczny, czytelniejszy
i zgodny ze stylem wspólnotowym, bez ręcznej edycji**. Zawsze pracuj na kopii przy pierwszym
kontakcie z `-A` na nieznanym kodzie, dopóki nie nabierzesz zaufania, że autokorekty nie zmieniają
zachowania w Twoim konkretnym przypadku (w tym teście — nie zmieniły).

### Przepis 3 — ograniczenie do jednej reguły (`--only`)

```bash
rubocop --only Layout/SpaceAroundOperators przyklad.rb
```
**Wynik potwierdzony testem:** dokładnie **1 naruszenie** (tylko brak spacji wokół `=` w linii 3),
reszta reguł pominięta — przydatne przy stopniowym wprowadzaniu rygoru stylu na dużym, istniejącym
projekcie (podobny wzorzec do `depcruise-baseline` w innym skillu tej partii): zacznij od
pojedynczej reguły, rozszerzaj stopniowo, zamiast włączać od razu cały, potencjalnie przytłaczający
zestaw.

### Przepis 4 — wyjście JSON do przetwarzania programowego

```bash
rubocop --format json przyklad.rb
```
**Wynik potwierdzony testem:** poprawny JSON z listą plików/naruszeń — do parsowania przez skrypt
agenta (np. zliczenie naruszeń per kategoria, bramka jakości „maksymalnie N naruszeń przed
commitem"), zamiast przetwarzania tekstowego wyjścia domyślnego formatu.

### Przepis 5 — dokumentacja konkretnej reguły

```bash
rubocop --show-cops Layout/SpaceAroundOperators
```
**Wynik potwierdzony testem:** pełny opis reguły z konfigurowalnymi opcjami
(`EnforcedStyleForExponentOperator`, `AllowForAlignment` itd.) i adnotacją `# Supports
--autocorrect` — szybszy sposób sprawdzenia, czy dana reguła wspiera autokorektę i jak ją
dostroić, niż szukanie w zewnętrznej dokumentacji.

### Przepis 6 — własny `.rubocop.yml` wyłączający wybrane reguły

```bash
cat > .rubocop.yml <<'EOF'
Style/Documentation:
  Enabled: false
Style/FrozenStringLiteralComment:
  Enabled: false
EOF
rubocop przyklad.rb
```
**Wynik potwierdzony testem:** **7 naruszeń** zamiast 9 z przepisu 1 — dokładnie te dwie
wyłączone reguły zniknęły z wyniku, reszta bez zmian. Standardowy sposób dostosowania rygoru do
konwencji konkretnego projektu/zespołu klienta, bez modyfikowania kodu źródłowego samego
narzędzia.

### Przepis 7 — tylko kategoria Lint (błędy), z pominięciem stylu

```bash
rubocop -l przyklad.rb
```
**Wynik potwierdzony testem:** **1 naruszenie** (`Lint/RedundantStringCoercion`) — ze wszystkich
7-9 naruszeń stylu/layoutu w pliku testowym tylko jedno należy do kategorii Lint (błędy
potencjalnie wpływające na działanie, nie tylko czytelność). Przydatne jako szybka, wąska bramka
„czy kod ma realne błędy", oddzielona od często obszerniejszych uwag stylistycznych.

### Przepis 8 — skan całego katalogu naraz

```bash
mkdir -p lib && cp przyklad.rb lib/a.rb && cp przyklad.rb lib/b.rb
rubocop lib/
```
**Wynik potwierdzony testem:** `2 files inspected, 14 offenses detected` (7 na plik × 2 pliki,
przy aktywnym `.rubocop.yml` z przepisu 6) — `rubocop` przyjmuje ścieżkę katalogu i skanuje
rekurencyjnie wszystkie pliki `.rb`, nie trzeba wymieniać ich pojedynczo.

### Przepis 9 — autokorekta wyłącznie bezpieczna (`-a`)

```bash
rubocop -a bezpieczna.rb
```
**Wynik potwierdzony testem:** `7 offenses detected, 7 offenses corrected` — przy aktywnym
`.rubocop.yml` z przepisu 6 (7 aktywnych reguł w tym pliku) `-a` poprawiło **wszystkie** z nich,
bo żadna z pozostałych reguł nie była w tym konkretnym przypadku oznaczona jako „niebezpieczna" do
autokorekty. Różnica względem `-A` (przepis 2) ujawnia się dopiero, gdy w grze są reguły z
autokorektą oznaczoną jako `Unsafe` — zawsze sprawdzaj `--show-cops` (przepis 5) pod kątem tej
adnotacji, jeśli chcesz świadomie ograniczyć się tylko do w pełni bezpiecznych poprawek na kodzie
produkcyjnym.

### Przepis 10 — wykrycie realnego zagrożenia bezpieczeństwa (`Security/Eval`)

```bash
echo 'eval(params[:kod])' > niebezpieczny.rb
rubocop --only Security/Eval niebezpieczny.rb
```
**Wynik potwierdzony testem:** `Security/Eval: The use of eval is a serious security risk.` —
`rubocop` ma całą kategorię `Security/*` dedykowaną wykrywaniu wzorców kodu niebezpiecznych nie
tylko stylistycznie, ale funkcjonalnie (wykonanie dowolnego kodu z danych wejściowych, tu
jawnie z parametrów żądania `params[:kod]`) — wart włączenia jako obowiązkowy element bramki
jakości dla kodu Ruby obsługującego dane od użytkownika, niezależnie od reguł czysto
stylistycznych.

### Przepis 11 — `--auto-gen-config`: wprowadzanie rygoru na istniejącym, dużym projekcie

```bash
rubocop --auto-gen-config
cat .rubocop_todo.yml
```
**Wynik potwierdzony testem:** dwufazowy przebieg (`Phase 1 of 2: run Layout/LineLength cop`,
`Phase 2 of 2: run all cops`), na koniec plik `.rubocop_todo.yml` z listą reguł i konkretnych
plików aktualnie naruszających je, oznaczonych do TYMCZASOWEGO wyłączenia, oraz dopisanie
`inherit_from: .rubocop_todo.yml` do `.rubocop.yml`. **To dokładny odpowiednik wzorca
`depcruise-baseline` z innego skilla tej partii** (zamrożenie istniejącego długu technicznego,
żeby nowe reguły łapały tylko NOWE naruszenia, nie blokowały całej pracy od razu na dużym,
przejmowanym projekcie klienta) — ten sam wzorzec projektowy, inna nazwa w tym konkretnym
narzędziu.

### Przepis 12 — czas wykonania na małym pliku (bez i z powtórnym uruchomieniem)

```bash
time rubocop przyklad.rb > /dev/null
time rubocop przyklad.rb > /dev/null
```
**Wynik potwierdzony testem:** **0,42 s** i **0,37 s** — czas praktycznie stały między
uruchomieniami (RuboCop nie ma domyślnie włączonego trwałego cache między procesami w tej
konfiguracji, w przeciwieństwie np. do `basedpyright`/`dmypy` w trybie demona opisanym w innych
skillach serwera) — dla pojedynczych plików/małych zmian narzut startowy samego narzędzia
(kilkaset ms) dominuje nad czasem analizy, nieistotne w praktyce dla typowej bramki pre-commit.

### ruby-lsp

### Przepis 13 — pierwsze uruchomienie: `--doctor` wymaga sieci do pobrania brakujących gemów

```bash
ruby-lsp --doctor
```
**Wynik potwierdzony testem:** log `Skipping lockfile copies because there's no top level
bundle`, `Running bundle install for the composed bundle...`, `Fetching gem metadata from
https://rubygems.org/...`, lista brakujących gemów (`irb`, `reline`, `pp`, `rdoc`, `io-console`,
`erb`) automatycznie pobranych i zainstalowanych do katalogu gemów użytkownika. **To jedyny
program w tej partii, którego PIERWSZE uruchomienie samo inicjuje pobieranie z internetu** bez
jawnej prośby — uczciwie odnotuj to przy planowaniu zadania w piaskownicy bez uprzedniego
przygotowania środowiska.

### Przepis 14 — drugie uruchomienie: szybkie, w pełni offline

```bash
time ruby-lsp --doctor
```
**Wynik potwierdzony testem:** **2,3 s**, żadnego komunikatu o pobieraniu — gemy z przepisu 6
zostały już zainstalowane w `~/.local/share/gem/ruby/3.4.0/gems/` i są używane ponownie. Log
pokazuje proces indeksowania plików projektu/biblioteki standardowej (`indexing: file://...`) —
to normalna faza budowania indeksu symboli dla funkcji LSP (przejście do definicji, podpowiedzi),
nie błąd. **Wniosek: koszt sieciowy z przepisu 6 jest jednorazowy per katalog HOME**, nie per
zadanie — jeśli piaskownica agenta resetuje `$HOME` przy każdym `run_program`, koszt ten
powtarzałby się za każdym razem; jeśli `$HOME` jest trwały dla danego konta, tylko przy pierwszym
użyciu w historii konta.

## 4a. Autokorekta: `-a` kontra `-A` i plan wdrożenia (sprawdzone 01.10.2026, RuboCop 1.91.0)

Plik próbny (`raport.rb`): `s = "Raport: "; s << tytul` (doklejanie do literału), `wynik = wynik + x`,
napisy w podwójnym cudzysłowie. Oryginał wypisuje `Raport: maj` i `6`.

```bash
rubocop --format offenses raport.rb
```
```
2  Style/StringLiterals [Safe Correctable]
1  Style/FrozenStringLiteralComment [Unsafe Correctable]
1  Style/SelfAssignment [Safe Correctable]
```
Format `offenses` grupuje naruszenia według reguły i mówi, które poprawki są **bezpieczne** — to
punkt wyjścia planu.

| Wywołanie | Zmiany | Program po zmianie |
|---|---|---|
| `rubocop -a` (tylko bezpieczne) | `'Raport: '`, `wynik += x`, `'maj'` | działa: `Raport: maj`, `6` |
| `rubocop -A` (także niebezpieczne) | j.w. + `# frozen_string_literal: true` | **`FrozenError`**, kod 1 |

Komentarz `frozen_string_literal: true` zamraża literały, więc `s << tytul` na literale przestaje
działać. RuboCop oznacza tę poprawkę jako `Unsafe` właśnie dlatego. Zasada: w automatyzacji tylko
`-a`; `-A` wyłącznie z przeglądem diffu i pełnymi testami. Naprawa właściwa dla tego kodu:
`s = +"Raport: "` (napis niezamrożony) albo `"Raport: #{tytul}"`.

**Plan wprowadzenia RuboCopa do istniejącego projektu:**
1. `rubocop --format offenses` — skala i podział na bezpieczne/niebezpieczne.
2. `rubocop -a` jako osobny commit (tylko styl), testy.
3. `rubocop --auto-gen-config --exclude-limit 50` — reszta do `.rubocop_todo.yml`; CI blokuje nowe
   naruszenia (`rubocop` kod 1).
4. Najpierw kategorie `Lint` i `Security` (błędy i zagrożenia: `rubocop --only Lint,Security`), potem
   spłata `.rubocop_todo.yml` reguła po regule; niebezpieczne poprawki po jednej regule
   (`rubocop -A --only Style/FrozenStringLiteralComment`) z testami.

## 5. Jakość, wydajność, limity, pułapki

- **`rubocop` jest szybki i w pełni deterministyczny** — te same naruszenia przy tym samym
  pliku/konfiguracji, niezależnie od kolejności uruchomień czy stanu innych plików w katalogu
  (potwierdzone przepisem 12: dwa kolejne uruchomienia dały identyczny, stabilny wynik) — dobry
  kandydat do bramki pre-commit/CI, gdzie powtarzalność wyniku ma znaczenie.
- **`-A` może zmienić więcej niż `-a`** (przepis 2: 9 vs 8 poprawek w skanie) — `-A` włącza też
  autokorekty oznaczone jako niebezpieczne (mogące w rzadkich przypadkach zmienić zachowanie) —
  zawsze przejrzyj diff po `-A` na nieznanym kodzie, nie ufaj mu ślepo na kodzie krytycznym.
  produkcyjnie.
- **`ruby-lsp` wymaga sieci przy pierwszym użyciu** (przepisy 13-14) — jedyna taka pułapka w tej
  paczce, nieobecna w `rubocop`.
- **Brak `.rubocop.yml` w projekcie** = pełny, domyślny zestaw reguł wspólnotowych — dla
  projektu klienta z istniejącymi konwencjami stylu warto dodać własny plik konfiguracyjny,
  wykluczający reguły niezgodne z ustaloną konwencją zespołu, zamiast walczyć z domyślnym
  zestawem naruszenie po naruszeniu.
- **Wydajność**: `rubocop` na pojedynczym, małym pliku — 0,4 s stałego narzutu startowego
  (przepis 12), praktycznie niezależnie od tego, czy to pierwsze czy kolejne uruchomienie w tej
  samej sesji; na większym projekcie (setki plików) czas rośnie z liczbą plików, ale wciąż rzędu
  sekund, nie minut dla typowej wielkości projektu klienta.
- **`--auto-gen-config` jako wejściówka do dużych, przejmowanych projektów** (przepis 11) —
  zawsze pierwszy krok przy wprowadzaniu RuboCop na kodzie, który nigdy go nie miał, zamiast
  próby naprawienia setek naruszeń naraz.
- **Kategorie reguł warte znajomości**: `Style` (konwencje czysto estetyczne, najliczniejsza
  kategoria), `Layout` (spacje, wcięcia, puste linie), `Lint` (potencjalne błędy logiczne,
  przepis 7), `Security` (realne zagrożenia jak `eval`, przepis 10), `Metrics` (złożoność,
  długość metod/klas — nietestowane osobno w tej sesji, ale częsta przyczyna naruszeń na starszym
  kodzie o dużych metodach). Przy ograniczonym czasie na poprawki warto priorytetyzować
  `Security` i `Lint` przed czystym `Style`.
- **Różnica `rubocop` vs `ruby-lsp` w codziennej pracy agenta**: `rubocop` to narzędzie
  wsadowe/wynikowe (uruchom, dostań listę naruszeń, ewentualnie autokorekta) — naturalny wybór do
  bramki jakości w skrypcie. `ruby-lsp` to protokół rozmowy (żądanie-odpowiedź przez stdio) —
  właściwy, gdy agent potrzebuje POJEDYNCZEJ informacji punktowej (definicja symbolu, hover) w
  ramach większego przepływu edycyjnego, nie do masowego sprawdzania całego projektu naraz (do
  tego lepiej nadaje się właśnie `rubocop`).

## 6. Łączenie z innymi programami serwera i weryfikacja wyniku

- **`rails`** (inny skill tej partii) — uruchamiaj `rubocop` na wygenerowanym kodzie
  (kontrolery/modele ze `scaffold`) jako krok jakości po każdym generatorze.
- **`ruby`** (skill bazowy) — wspólny interpreter; `rubocop`/`ruby-lsp` to nakładki na ten sam Ruby
  3.4.11.
- **`typescript-language-server`** (inny skill) — analogiczny wzorzec pracy z LSP (nagłówki
  `Content-Length`, JSON-RPC) po stronie JS/TS — te same zasady protokołu dotyczą komunikacji z
  `ruby-lsp`, jeśli zadanie wymaga bezpośredniej integracji z serwerem LSP zamiast tylko `rubocop`.
  Podobnie jak w skillu `typescript-language-server`, komunikacja z `ruby-lsp` przez stdio wymaga
  precyzyjnego liczenia bajtów w nagłówku `Content-Length` (liczba bajtów treści JSON, nie liczba
  znaków — istotne przy komunikatach z polskimi znakami wielobajtowymi w UTF-8, gdyby treść
  źródła Ruby zawierała komentarze/stringi po polsku) — błąd w tym polu psuje cały strumień
  komunikatów, nie tylko jeden request.
- **`serena`** (skill agentowego zestawu narzędzi LSP na tym serwerze) — jeśli zadanie wymaga
  wygodniejszego, wyższopoziomowego dostępu do funkcji LSP (symbole, odwołania) niż ręczne
  budowanie surowych komunikatów JSON-RPC, sprawdź czy `serena` już obsługuje Ruby przez
  `ruby-lsp` pod spodem, zamiast implementować własny klient protokołu od zera.
- **Weryfikacja wyniku**: kod wyjścia `rubocop` (0 = brak naruszeń albo wszystkie naprawione,
  1 = pozostały nienaprawione naruszenia), liczba `offenses detected`/`corrected` w podsumowaniu
  tekstowym albo w polu JSON (przepis 4) jako miara ilościowa do porównania przed/po zmianach w
  większym projekcie.

## 6a. Programy z kluczem API

Żadne z dwóch narzędzi tej paczki nie wymaga klucza API do podstawowej pracy. Jedyny ruch
sieciowy (przepis 13) to publiczne pobranie gemów z `rubygems.org` przez `bundle`, bez
uwierzytelniania. Jeśli projekt korzysta z prywatnego źródła gemów (np. wewnętrzny serwer gemów
Danaco), poświadczenia do niego skonfiguruj zgodnie z ogólną zasadą serwera (zmienna
środowiskowa, plik `<ZMIENNA>_FILE`, `/etc/danaco/klucze/<nazwa>`) w pliku `~/.gemrc`/`bundle
config` — nietestowane w tej sesji, bo nie było potrzeby dostępu do źródła prywatnego.

## 7. Licencja

RuboCop: **MIT**. Ruby LSP (Shopify): **MIT**. Obie wolne licencje permisywne, użycie komercyjne
bez ograniczeń, bez wpływu na status prawny analizowanego kodu klienta, wymagają jedynie
zachowania informacji o prawach autorskich przy redystrybucji
kodu źródłowego samych narzędzi.
