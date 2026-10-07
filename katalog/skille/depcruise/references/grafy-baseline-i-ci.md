---
skill: depcruise
danaco-id: danaco-id-0684
program: depcruise
plik: references/grafy-baseline-i-ci.md
temat: "dependency-cruiser 18.3.1: formaty wyjścia, grafy dot mermaid archi przez Graphviz, linia bazowa znanych naruszeń i --ignore-known, kod wyjścia w CI, typowe błędy, madge i knip"
---

# Grafy, linia bazowa i CI w depcruise

**Kiedy czytać ten plik.** Sięgnij po niego, gdy rysujesz graf zależności, wprowadzasz reguły w starym projekcie z istniejącymi naruszeniami, wpinasz kontrolę w CI albo diagnozujesz nierozwiązane moduły. Pomiary z 02.10.2026 na projekcie próbnym (cztery moduły) oraz fakty z rejestru z 01.10.2026.

## Kod wyjścia

- Kod wyjścia `depcruise` równa się liczbie naruszeń o poziomie `error`; ostrzeżenia go nie zmieniają.
- W próbie projekt z jednym błędem warstwy i jednym cyklem dał podsumowanie `x 3 dependency violations (2 errors, 1 warnings). 4 modules, 4 dependencies cruised.` i kod 2.
- W CI wystarczy `depcruise src`; wyniku nie trzeba parsować.
- Czas analizy małego projektu: około 0,25 s.

## Formaty wyjścia (-T, --output-type)

| Format | Zastosowanie |
|---|---|
| `err` (domyślny) | naruszenia w tekście |
| `json` | pełny wynik do dalszej obróbki, także dla `depcruise-fmt` |
| `dot` | graf dla Graphviz |
| `archi` | graf zwinięty do katalogów (warstwy) |
| `mermaid` | graf w języku Mermaid |
| `baseline` | lista znanych naruszeń do zapisu w pliku |
| `err-html` | raport HTML |

Grafy dot wymagają Graphviz (`dot -T svg`); sam `depcruise` nie tworzy obrazów.

## Grafy

```
depcruise src --include-only '^src' --output-type dot | dot -Tsvg -o graf.svg
depcruise src --output-type archi | dot -Tsvg -o warstwy.svg
```

- Dla pięciu modułów graf `dot` miał około 8 KB i był czytelny.
- Przy dużym projekcie ogranicz graf: `--include-only`, `--collapse '^src/[^/]+'` albo graf jednej funkcji.
- Graf `archi` (zwinięty do katalogów) nadaje się do dokumentacji; regeneruj go jako część wydania.

## Linia bazowa znanych naruszeń

Stary projekt ma zwykle dziesiątki naruszeń; nie naprawisz ich naraz, ale możesz zablokować nowe.

```
depcruise src --output-type baseline > .dependency-cruiser-known-violations.json
depcruise src --ignore-known
```

- Pierwsze polecenie zapisuje obecne naruszenia; plik dołącz do repozytorium.
- Drugie zgłasza tylko nowe naruszenia: w próbie wypisało `3 known violations ignored` i zakończyło się kodem 0; po dodaniu nowego zakazanego importu zgłosiło 1 naruszenie i kod 1.
- Plik domyślnie nazywa się `.dependency-cruiser-known-violations.json` i leży w katalogu uruchomienia.
- Zmniejszaj linię bazową przy każdej naprawie: wygeneruj ją ponownie i zatwierdź mniejszy plik.
- Osobne polecenie `depcruise-baseline` (wycofywany alias) w pomiarze z 02.10.2026 zapisało pusty plik, który potem psuł `--ignore-known`; w rejestrze z 01.10.2026 zapisało plik z wykrytym cyklem. Po użyciu sprawdź, czy plik nie jest pusty (`test -s`).

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| reguła nie łapie importu | `path` to wyrażenie regularne względem katalogu uruchomienia | `^src/…`, uruchamiaj z korzenia projektu |
| moduły TypeScript nierozwiązane (`unresolvable`) | brak `tsConfig` albo aliasy ścieżek | `options.tsConfig.fileName` lub `--ts-config` |
| CI przechodzi mimo naruszeń | `severity: 'warn'` | `error` dla obowiązujących reguł |
| `known-violations … should be valid json` | pusty plik linii bazowej | wygeneruj plik poleceniem `--output-type baseline` |
| graf nieczytelny | za dużo modułów | `--include-only`, `--collapse`, `archi` |
| brak sprawdzania reguł | brak pliku konfiguracji | `depcruise --init oneshot` albo `--config` |

## Narzędzia pokrewne

- `madge` (8.0.0): szybkie rozpoznanie cykli i grafu bez reguł; domyślnie tylko `.js`, dla TypeScript `--extensions ts,tsx`.
- `knip`: nieużywane pliki, eksporty i zależności.
- `lefthook`: `depcruise src --ignore-known` przed commitem.
- `d2` i Graphviz: dokumentacja architektury obok grafu z kodu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `depcruise` · danaco-id-0684 · plik `references/grafy-baseline-i-ci.md`
