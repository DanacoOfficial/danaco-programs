# Wzorce reguł architektonicznych dla projektów Danaco — pogłębienie

## Wzorzec warstw dla aplikacji web (UI → logika → dane)

Klasyczny podział trójwarstwowy, egzekwowany kompletem reguł:

```js
export default {
  forbidden: [
    {
      name: "ui-tylko-przez-logike",
      severity: "error",
      comment: "Prezentacja nie może pomijać warstwy logiki biznesowej",
      from: { path: "^src/ui" },
      to: { path: "^src/dane", pathNot: "^src/logika" },
    },
    {
      name: "dane-nie-zaleza-od-ui",
      severity: "error",
      comment: "Warstwa danych nie może wiedzieć o istnieniu UI (odwrócona zależność)",
      from: { path: "^src/dane" },
      to: { path: "^src/ui" },
    },
    {
      name: "logika-nie-zalezy-od-ui",
      severity: "error",
      comment: "Logika biznesowa niezależna od konkretnej prezentacji — testowalna w izolacji",
      from: { path: "^src/logika" },
      to: { path: "^src/ui" },
    },
    {
      name: "no-circular",
      severity: "error",
      from: {},
      to: { circular: true },
    },
  ],
  options: {
    doNotFollow: { path: "node_modules" },
    tsPreCompilationDeps: true,
  },
};
```

`tsPreCompilationDeps: true` każe depcruise analizować importy typu `import type` w TypeScript jako
realne zależności do reguł (przydatne, gdy chcesz też ograniczyć, skąd wolno importować same typy, nie
tylko wartości runtime).

## Wzorzec „feature folders" (moduły funkcjonalne, nie warstwy techniczne)

Dla projektów zorganizowanych wokół funkcji biznesowych zamiast warstw technicznych (częste w
większych systemach web Danaco z 200+ podstronami pogrupowanymi w niezależne sekcje):

```js
export default {
  forbidden: [
    {
      name: "brak-bezposrednich-zaleznosci-miedzy-funkcjami",
      severity: "warn",
      comment: "Funkcje/moduły powinny komunikować się przez warstwę wspólną, nie bezpośrednio",
      from: { path: "^src/funkcje/([^/]+)/" },
      to: {
        path: "^src/funkcje/([^/]+)/",
        pathNot: "^src/funkcje/\\1/", // wyklucza importy WEWNĄTRZ tej samej funkcji (dozwolone)
      },
    },
  ],
  options: {},
};
```

Użycie `\\1` (odwołanie do grupy przechwytującej z `from.path`) w `pathNot` pozwala wyrazić regułę
„moduły w różnych folderach funkcji nie powinny się bezpośrednio importować, ale wewnątrz tej samej
funkcji — owszem" bez wypisywania osobnej reguły dla każdej pary folderów.

## Reguły dla monorepo z wieloma pakietami

```js
export default {
  forbidden: [
    {
      name: "brak-cyklicznych-zaleznosci-miedzy-pakietami",
      severity: "error",
      from: { path: "^pakiety/([^/]+)/" },
      to: { path: "^pakiety/([^/]+)/", circular: true },
    },
    {
      name: "pakiet-ui-nie-importuje-bezposrednio-z-node_modules-pakietu-backend",
      severity: "error",
      comment: "Współdzielenie kodu między pakietami tylko przez jawnie eksportowane API",
      from: { path: "^pakiety/panel-klienta" },
      to: { path: "^pakiety/serwer-api/src", pathNot: "^pakiety/serwer-api/src/index" },
    },
  ],
  options: { exoticRequireStrings: [] },
};
```

## Ograniczenia niezwiązane z warstwami — moduły zabronione całkowicie

Dependency-cruiser sprawdza też zależności do pakietów npm, nie tylko własnego kodu — przydatne do
wymuszenia decyzji technologicznych w skali projektu:

```js
export default {
  forbidden: [
    {
      name: "brak-moment-js",
      severity: "error",
      comment: "moment.js jest przestarzały i ciężki — używaj natywnego Intl/date-fns w projektach Danaco",
      from: {},
      to: { path: "^node_modules/moment" },
    },
    {
      name: "tylko-jeden-klient-http",
      severity: "warn",
      comment: "Projekt ma używać fetch (wbudowane w Node/przeglądarkę), nie axios — spójność między projektami",
      from: {},
      to: { path: "^node_modules/axios" },
    },
  ],
};
```

Tego typu reguły pomagają utrzymać spójność technologiczną między ~30 projektami Danaco bez ręcznego
przeglądu każdego PR pod kątem „czy ktoś znów dodał zależność, której świadomie unikamy".

## Wizualizacja jako dokumentacja żywa (nie statyczny diagram)

Zamiast ręcznie rysować diagram architektury w narzędziu graficznym (który się dezaktualizuje przy
każdej zmianie kodu), wygeneruj go z rzeczywistego kodu i odśwież automatycznie:

```bash
depcruise src --no-config -T archi -f architektura.dot
dot -Tsvg architektura.dot -o architektura.svg
```

`-T archi` (w odróżnieniu od zwykłego `-T dot`) generuje **uproszczony** graf wysokiego poziomu —
grupuje moduły w foldery/warstwy zamiast pokazywać każdy pojedynczy plik, co daje czytelny diagram
architektury nawet dla dużego projektu, gdzie pełny graf plik-po-pliku byłby nieczytelną plątaniną
linii. Dołącz taki wygenerowany SVG do dokumentacji projektu (np. przez `dokumentacja`/
`architektura-i-dokumentacja` z zestawu paczek Danaco) i regeneruj go jako część procesu wydania, nie
jako jednorazowy, szybko nieaktualny obrazek.

## Reguły `orphan` — moduły bez żadnych połączeń

Osobna, użyteczna kategoria reguł w dependency-cruiser (obok `forbidden` dla kierunków importu) to
wykrywanie modułów-sierot:

```js
export default {
  forbidden: [
    {
      name: "no-orphans",
      severity: "warn",
      comment: "Plik bez żadnych importów ani odwołań — prawdopodobnie martwy",
      from: { orphan: true, pathNot: ["^src/index\\.", "\\.test\\.", "\\.config\\."] },
      to: {},
    },
  ],
};
```

To częściowo pokrywa się z tym, co wykrywa `knip` dla nieużywanych plików — różnica w tym, że
`depcruise` robi to jako efekt uboczny tej samej analizy grafu użytej już do reguł architektury, bez
osobnego narzędzia, kosztem mniej precyzyjnego rozpoznawania punktów wejścia frameworków (knip ma do
tego dedykowane pluginy, patrz skill `knip`). Dla pełnej, dedykowanej analizy martwego kodu nadal
preferuj `knip`; reguła `orphan` w depcruise jest bardziej dodatkowym sygnałem przy okazji sprawdzania
architektury niż zamiennikiem.
