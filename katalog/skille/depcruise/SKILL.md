---
name: depcruise
description: "Architektura zależności JS/TS: dependency-cruiser 18 (depcruise) — reguły warstw w .dependency-cruiser.cjs (kto komu wolno importować), cykle, sieroty, baseline znanych naruszeń (--ignore-known) jako bramka „bez nowych”, grafy przez Graphviz; madge 8 do szybkiego rozpoznania cykli i grafu bez reguł. Sięgaj przy „sprawdź cykliczne importy”, „pilnuj warstw architektury w TS”, „UI nie może importować bazy danych”, „narysuj graf modułów”, „wprowadź reguły zależności w starym projekcie”."
---

# dependency-cruiser i madge — reguły zależności JS/TS

## 1. Kiedy które

| Pytanie | Narzędzie |
|---|---|
| Czy są cykle, jak wygląda graf — szybko, bez konfiguracji | `madge` |
| Czy kod łamie zasady architektury (warstwy, granice pakietów, zakazane biblioteki) | `depcruise` z regułami |
| Nieużywane pliki, eksporty, zależności npm | `knip` (skill) — dokładniej niż „sieroty” |
| Cykle i warstwy w innych językach | Go: `go list`/`go-callvis`; Java: ArchUnit; Python: `import-linter` |

Wersje (02.10.2026): `depcruise 18.3.1`, `madge 8.0.0` (Node w `/danaco/programy/kod/node/bin`).
Grafy wymagają `dot` (Graphviz, jest w PATH).

## 2. Przepis: reguły warstw w projekcie (sprawdzone 02.10.2026)

Projekt próbny: `src/ui` → `src/domena` → `src/dane`, przy czym `dane/repo.ts` importuje z powrotem
`domena/faktura.ts` (cykl), `ui/widok.ts` sięga do `dane` bezpośrednio, `src/sierota.ts` nikt nie importuje.

```bash
madge --circular --extensions ts src            # 0,21 s: „1) dane/repo.ts > domena/faktura.ts”, kod 1
depcruise --init oneshot                         # .dependency-cruiser.cjs z zestawem reguł domyślnych
depcruise src                                    # 0,25 s: warn no-orphans (sierota), warn no-circular
```

Własna reguła warstw (dopisana na początku `forbidden` w `.dependency-cruiser.cjs`) i podniesienie
cykli do błędu:

```js
{
  name: 'ui-nie-do-danych',
  comment: 'Warstwa UI korzysta z domeny, nie z warstwy danych bezpośrednio.',
  severity: 'error',
  from: { path: '^src/ui' },
  to: { path: '^src/dane' },
},
// w regule no-circular: severity: 'error'
```

```
error ui-nie-do-danych: src/ui/widok.ts → src/dane/repo.ts
error no-circular: src/dane/repo.ts → src/domena/faktura.ts → src/dane/repo.ts
x 3 dependency violations (2 errors, 1 warnings). 4 modules, 4 dependencies cruised.
```

**Kod wyjścia = liczba błędów** (tu 2); ostrzeżenia nie zmieniają kodu. W CI wystarczy `depcruise src`.

## 3. Wprowadzanie reguł w istniejącym projekcie: baseline

Stary projekt ma zwykle dziesiątki naruszeń — nie naprawisz ich naraz, ale możesz zablokować nowe:

```bash
depcruise src --output-type baseline > .dependency-cruiser-known-violations.json   # do repozytorium
depcruise src --ignore-known          # „3 known violations ignored”, kod 0
# ktoś dodaje src/ui/nowy.ts importujący src/dane:
depcruise src --ignore-known          # „1 dependency violations (1 errors…)”, kod 1
```

`depcruise-baseline` (osobne polecenie) w tej wersji wypisało pusty plik, który potem psuł
`--ignore-known` („should be valid json”) — używaj `--output-type baseline`. Baseline zmniejszaj przy
każdej naprawie (wygeneruj ponownie i zatwierdź mniejszy plik).

## 4. Projektowanie reguł — co warto zakazać

| Reguła | Po co | Wzorzec `from` → `to` |
|---|---|---|
| warstwy | UI → domena → dane, nigdy odwrotnie ani na skróty | `^src/ui` → `^src/dane` |
| brak cykli | cykle utrudniają testy i powodują błędy inicjalizacji modułów | wbudowana `no-circular` |
| granice funkcji (feature) | moduły funkcji nie sięgają do wnętrza innych funkcji | `from: { path: '^src/features/([^/]+)/' }`, `to: { path: '^src/features/[^/]+/internal', pathNot: '^src/features/$1/' }` (grupy z `from` jako `$1` — wg dokumentacji, niesprawdzone tutaj) |
| kod testowy | produkcja nie importuje testów i mocków | wbudowana `not-to-spec` |
| zakazane pakiety | np. `moment` (przestarzały), `lodash` w całości | `to: { path: 'node_modules/moment' }` |
| zależności deweloperskie w produkcji | `devDependencies` w kodzie wydawanym | wbudowana `not-to-dev-dep` |

Zasady: każda reguła z `comment` wyjaśniającym „dlaczego” (to komunikat dla autora PR); `error`
tylko dla reguł, które zespół respektuje; nowe reguły najpierw jako `warn`. Gotowe wzorce reguł:
`references/wzorce-regul-architektury.md`.

## 5. Grafy

```bash
depcruise src --include-only '^src' --output-type dot | dot -Tsvg -o graf.svg     # 8 KB, czytelny dla 5 modułów
depcruise src --output-type archi | dot -Tsvg -o warstwy.svg                       # zwinięty do katalogów
madge --image graf.svg --extensions ts src
madge --json --extensions ts src             # mapa plik → importy, do skryptów
```

Duże projekty: graf całości jest nieczytelny — `--include-only`, `--collapse '^src/[^/]+'`, albo graf
jednej funkcji. `madge --orphans` liczy także punkty wejścia (np. widoki ładowane przez router) —
sierota ≠ martwy kod; o nieużywanych plikach rozstrzyga `knip`.

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| reguła nie łapie importu | `path` to wyrażenie regularne względem ścieżki z katalogu uruchomienia | sprawdź `^src/…`, uruchamiaj z korzenia projektu |
| moduły TS nierozwiązane (`unresolvable`) | brak `tsConfig` w opcjach albo aliasy ścieżek | `options.tsConfig.fileName`, `--ts-config` |
| CI przechodzi mimo naruszeń | `severity: 'warn'` | `error` dla obowiązujących reguł |
| `known-violations … should be valid json` | pusty plik z `depcruise-baseline` | `--output-type baseline` |
| madge nie widzi plików `.ts` | domyślnie tylko `.js` | `--extensions ts,tsx` |
| graf nieczytelny | za dużo modułów | `--include-only`, `--collapse`, `archi` |

## 7. Łączenie z innymi programami

- `knip` — nieużywane pliki/eksporty/zależności; `eslint` (`import/no-cycle` wolniejsze niż depcruise).
- `tsc` — rozwiązywanie modułów zgodne z `tsconfig`.
- `lefthook` — `depcruise src --ignore-known` na zmienionych plikach przed commitem.
- `d2`, Graphviz — dokumentacja architektury obok grafu z kodu.

Licencje: dependency-cruiser — MIT; madge — MIT.
