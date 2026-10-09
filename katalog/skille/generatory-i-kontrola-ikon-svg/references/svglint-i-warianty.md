# Uzupełnienie: pełny wzorzec reguł svglint i warianty pozostałych narzędzi

## Pełny wzorzec konfiguracji `attr` (z oficjalnej dokumentacji pakietu)

Plik `README.md` pakietu `svglint` (zainstalowany pod
`/danaco-nexus/danaco-programs/web/kontrola-stron/program/node_modules/svglint/README.md`) pokazuje pełny wzorzec
reguły `attr` z trzema kluczami specjalnymi, których nie widać z samego `--help`:

```js
module.exports = {
  rules: {
    attr: [
      {
        // Wymagane atrybuty na samym <svg>, w konkretnej kolejności
        role: "img",
        viewBox: "0 0 24 24",
        xmlns: "http://www.w3.org/2000/svg",
        "rule::selector": "svg",     // zakres reguły — bez tego sprawdza WSZYSTKIE elementy
        "rule::whitelist": true,     // błąd też przy DODATKOWYCH atrybutach spoza listy
        "rule::order": true,         // wymusza podaną kolejność atrybutów w źródle
      },
      {
        // <title> nie powinien mieć żadnych atrybutów
        "rule::selector": "svg > title",
        "rule::whitelist": true,
      },
    ],
    elm: { "svg > title": 1 },
  },
};
```

Trzy klucze specjalne warte zapamiętania (żaden nie jest oczywisty z samego kodu reguły):
- `rule::selector` — selektor CSS-podobny (biblioteka `cheerio`) ograniczający, do których węzłów
  reguła się w ogóle stosuje. **Zawsze dodawaj przy regule `attr`, chyba że naprawdę chcesz sprawdzić
  każdy element drzewa.**
- `rule::whitelist` — gdy `true`, obecność JAKIEGOKOLWIEK atrybutu spoza wymienionych w tej regule
  jest błędem (nie tylko brak wymaganych) — przydatne do wymuszenia „czystych" ikon bez zbędnych
  atrybutów stylu/edytora.
- `rule::order` — gdy `true`, atrybuty muszą wystąpić w źródle SVG dokładnie w podanej kolejności —
  rygorystyczne, zwykle warte włączenia tylko dla w pełni zautomatyzowanego pipeline'u eksportu (np.
  zawsze ten sam eksporter Figmy), nie dla ikon poprawianych ręcznie.

## Inne reguły dostępne w svglint (z tej samej dokumentacji, nietestowane bezpośrednio w tym skillu)

- `custom: [(reporter, $, ast) => {...}]` — reguła w czystym JavaScript z dostępem do drzewa jako
  obiektu `cheerio` (`$`) — do logiki niewyrażalnej deklaratywnie, np. „maksymalna liczba węzłów
  `<path>` na plik" (kontrola złożoności ikony) albo „zakaz koloru spoza palety marki" (przeszukanie
  wszystkich `fill`/`stroke` pod kątem dozwolonych wartości HEX).
- `valid: true` — sprawdza tylko, czy plik jest poprawnym, parsowalnym SVG/XML, bez dalszych reguł
  strukturalnych — użyteczne jako pierwszy, tani filtr przed cięższymi regułami.

## Warianty svg-sprite nieprzetestowane bezpośrednio (z dokumentacji narzędzia)

Ten skill testuje wyłącznie tryb `--symbol` (najczęstszy wybór dla nowoczesnej strony). Pozostałe trzy
tryby z tego samego narzędzia, do wyboru zależnie od wymogu projektu klienta:

- `--stack --stack-dest KATALOG` — wszystkie ikony w jednym pliku SVG jako osobne `<svg>` ukryte przez
  `<style>` (`:target`/klasa), pokazywane przez CSS zamiast `<use>` — technika starsza, przydatna gdy
  trzeba wsparcia dla przeglądarek bez pełnej obsługi `<use xlink:href>` między dokumentami (rzadkie
  dziś, ale bywa wymagane w systemach korporacyjnych klienta).
- `--css --css-dest KATALOG` — generuje sprite w stylu rastrowym: jeden plik SVG jako „tło" plus arkusz
  CSS z `background-position` dla każdej ikony jako klasy — pasuje do starszych systemów CSS opartych
  na sprite'ach rastrowych, migrowanych 1:1 na wektor.
- `--view --view-dest KATALOG` — fragmenty adresowane przez `<svg><use href="sprite.svg#id"></use></svg>`
  z `<view>` zamiast `<symbol>` — rzadziej używane, głównie tam, gdzie `<symbol>` nie jest wspierany,
  a potrzebna jest możliwość niezależnego skalowania każdego wycinka przez `viewBox` widoku.

Wybór trybu **nie zmienia** wejścia (te same pliki SVG źródłowe) ani czasu wykonania (rzędu
dziesiątek–stu milisekund dla typowego zestawu) — tylko strukturę pliku wyjściowego i sposób użycia
w HTML/CSS.

## fantasticon — formaty zasobów nietestowane bezpośrednio

Oprócz przetestowanego `css`+`html`, `-g` przyjmuje też:
- `scss`/`sass` — te same reguły co `css`, ale jako zmienne/mixiny Sass (`$icon-strzalka: "\f101";`),
  do włączenia w istniejący system budowania stylów opartych na preprocesorze zamiast czystego CSS.
- `json` — mapa `{"strzalka": "f101", ...}` — do użycia programowego (np. komponent React czytający
  kod punktu z JSON zamiast trzymać go w CSS na sztywno).
- `ts` — deklaracja TypeScript z tymi samymi parami nazwa→kod, z typowaniem — do projektów
  TypeScript chcących uniknąć „magicznych stringów" nazw ikon w kodzie.

Wybór `-t` (formaty fontu) wpływa na zgodność wsteczną: `eot` tylko dla bardzo starego IE, `woff`/
`woff2` dla wszystkiego nowoczesnego (sam `woff2` wystarcza w 2026 r. dla niemal każdej realnej
publiczności), `ttf`/`svg` jako format pośredni/kompatybilność z bardzo starymi systemami wbudowanymi
(rzadko potrzebne w projektach webowych Danaco).
