# Kategorie reguł, SCSS/LESS i współdzielony config — pogłębienie

## Kategorie reguł stylelint

**Błędy realne (włączaj zawsze, niezależnie od zestawu bazowego):**
- `color-no-invalid-hex` — nieprawidłowy zapis koloru hex (np. `#ggg`, `#12`).
- `declaration-block-no-duplicate-properties` — zduplikowana właściwość w tym samym bloku (ostatnia
  wygrywa po cichu, zwykle nieintencjonalne).
- `no-duplicate-selectors` — ten sam selektor zdefiniowany osobno w kilku miejscach pliku (rozprasza
  style tego samego elementu, utrudnia utrzymanie).
- `unit-no-unknown` — nieznana jednostka (np. literówka `10xp` zamiast `10px`).
- `no-invalid-position-at-import-rule` — `@import` w złym miejscu pliku (musi być na początku, przed
  innymi regułami, poza wyjątkami).
- `named-grid-areas-no-invalid` — niespójne nazwy obszarów w CSS Grid (`grid-template-areas`).

**Konwencje/spójność (dobre dla dużych zespołów/wielu projektów, mniej krytyczne pojedynczo):**
- `value-keyword-case` — wielkość liter słów kluczowych (`blue` vs `BLUE`) — zweryfikowane w
  przepisie 4 głównego pliku jako jedyna reguła złapana przez `stylelint-config-standard` w prostym
  teście.
- `selector-class-pattern` — wymuszony wzorzec nazewnictwa klas (np. kebab-case) — przydatne do
  spójności między wieloma projektami Danaco.
- `no-descending-specificity` — selektor o niższej specyficzności zdefiniowany po selektorze o
  wyższej specyficzności celującym w te same właściwości — częste źródło „dlaczego mój styl się nie
  stosuje" u osób mniej doświadczonych z CSS.

**Ograniczające (włączaj świadomie, mogą być zbyt rygorystyczne dla istniejącego kodu):**
- `declaration-no-important` — zakaz `!important` — dobre dla nowych projektów budowanych od zera z
  jasną hierarchią specyficzności, problematyczne przy przejmowaniu starego kodu klienta pełnego
  `!important` jako łatek.
- `max-nesting-depth` (SCSS/LESS) — limit głębokości zagnieżdżenia selektorów — zapobiega
  nieczytelnym, głęboko zagnieżdżonym regułom SCSS.

## SCSS i LESS — różnice w obsłudze

Stylelint sam z siebie rozumie tylko czysty CSS. Dla SCSS/LESS trzeba dodatkowej paczki składni
(`postcss-scss` albo `postcss-less`) i flagi `--custom-syntax`:

```bash
npm install -D postcss-scss
stylelint --custom-syntax postcss-scss '**/*.scss'
```

Alternatywnie, w pliku configu można ustawić `overrides` per rozszerzenie, żeby nie podawać
`--custom-syntax` ręcznie za każdym razem:

```json
{
  "extends": "stylelint-config-standard-scss",
  "overrides": [
    { "files": "**/*.scss", "customSyntax": "postcss-scss" }
  ]
}
```

Istnieje też gotowy zestaw `stylelint-config-standard-scss` (rozszerzenie standardowego configu o
reguły specyficzne dla SCSS — np. poprawność składni `@mixin`/`@include`, konwencje nazewnictwa
zmiennych `$zmienna`) — preferuj go zamiast ręcznego składania `standard` + `postcss-scss`, jeśli
projekt intensywnie korzysta z funkcji SCSS.

## Reguły specyficzne dla tokenów projektowych Danaco

Dla projektów korzystających ze wspólnego systemu tokenów (np. wygenerowanych przez `style-dictionary`
albo `terrazzo`), warto wymusić używanie zmiennych CSS zamiast twardo wpisanych wartości:

```json
{
  "rules": {
    "declaration-property-value-disallowed-list": {
      "/^color$|^background-color$/": ["/^#/", "/^rgb/"]
    }
  }
}
```

Ta reguła zgłasza błąd, gdy `color`/`background-color` ma wartość zaczynającą się od `#` lub `rgb`
zamiast odwołania do zmiennej (`var(--kolor-tekst)`) — wymusza spójność z paletą marki zamiast
rozjeżdżających się odcieni wpisywanych ręcznie w różnych plikach.

## Współdzielony config dla wielu projektów Danaco

Analogicznie do wzorca opisanego w skillu `eslint`, warto mieć jeden bazowy `.stylelintrc.json`
importowany/rozszerzany przez każdy projekt zamiast kopiowania reguł:

```json
// .stylelintrc.json konkretnego projektu
{
  "extends": ["stylelint-config-standard", "../wspolne/stylelint-bazowy.json"]
}
```

Gdzie `stylelint-bazowy.json` zawiera reguły specyficzne dla marki Danaco (nazewnictwo klas, zakaz
twardych kolorów, limity zagnieżdżenia SCSS) — jedna zmiana w pliku bazowym propaguje się do
wszystkich projektów przy następnym uruchomieniu lintera, bez ręcznej synchronizacji kopii.

## Debugowanie „reguła nie działa mimo że jest w extends"

1. Sprawdź, czy zestaw bazowy (`stylelint-config-standard` itp.) faktycznie zawiera tę regułę —
   różne zestawy (`standard`, `recommended`, `standard-scss`) mają różny zakres; `recommended`
   zawiera mniej reguł niż `standard` (tylko błędy, bez konwencji stylistycznych).
2. Sprawdź kolejność w `"extends"`, gdy jest ich kilka — późniejszy wpis może nadpisywać regułę z
   wcześniejszego na `null`/wyłączoną.
3. Sprawdź `"overrides"` — blok z dopasowaniem `files` może wyłączać regułę tylko dla części plików,
   co bywa mylące przy testowaniu na pojedynczym pliku spoza tego wzorca.
4. `--custom-syntax` błędnie dobrany do formatu pliku maskuje realne błędy jako błędy parsowania
   (patrz sekcja SCSS/LESS powyżej) — zawsze pierwszy podejrzany trop przy „dziwnych" błędach na
   plikach SCSS/LESS.

## Integracja z edytorem a wynik w automatyzacji Nexusa

Edytory (VS Code i podobne) uruchamiają stylelint przez wtyczkę LSP na bieżąco, pokazując błędy w
locie. To wygodne dla dewelopera, ale **nie zastępuje** uruchomienia `stylelint` z wiersza poleceń w
bramce jakości Nexusa — wtyczka edytora może używać innej (starszej/nowszej) wersji stylelint albo
innego configu niż ten w repozytorium, jeśli deweloper ma coś ustawionego globalnie w swoim edytorze.
Źródłem prawdy dla automatyzacji agenta jest zawsze wywołanie `stylelint` z katalogu projektu na
serwerze, z configem faktycznie leżącym w repozytorium — nie założenie „w edytorze było czysto".

## Reguły przestarzałe i migracja między wersjami

Stylelint intensywnie rozwija się między wersjami głównymi — reguły bywają przenoszone do wtyczek
zewnętrznych albo zastępowane nowymi o innej nazwie (np. starsze reguły `*-no-empty-source` czy
niektóre reguły „stylistyczne" zostały wydzielone z rdzenia w nowszych wersjach, podobnie jak w
ESLint 9+ opisanym w skillu `eslint`). Jeśli config projektu klienta pochodzi ze starszej wersji
stylelint (np. `stylelint@14`) i zawiera reguły, których zainstalowana na serwerze wersja 17 już nie
zna, `stylelint` zgłasza błąd `Unknown rule` przy starcie, zanim w ogóle zacznie lintować pliki —
sprawdź `stylelint --print-config plik.css` (analogicznie do `eslint --print-config`), żeby zobaczyć
efektywny, rozwinięty zestaw reguł i wychwycić te, które nie istnieją w bieżącej wersji. Napraw przez
usunięcie nieznanej reguły z configu albo zastąpienie jej aktualnym odpowiednikiem z dokumentacji
migracji danej wersji — nie ignoruj błędu flagą globalnego wyciszenia, bo to zwykle ukrywa też inne,
realne literówki w nazwach reguł.
