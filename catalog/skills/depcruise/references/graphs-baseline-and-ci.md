---
skill: depcruise
danaco-id: danaco-id-0684
program: depcruise
plik: references/graphs-baseline-and-ci.md
temat: "dependency-cruiser 18.5.0: formaty wyjścia i filtry grafu, linia bazowa i jej tryby, kontrola w CI, porównanie z madge i knip"
---

# Grafy, linia bazowa i CI

## Kiedy czytać ten plik

Czytaj, gdy dobierasz format wyjścia albo filtr grafu, wprowadzasz reguły w starym projekcie przez linię
bazową, wpinasz kontrolę w CI lub hak przed commitem albo wybierasz między depcruise, madge i knip.
Pomiary z 10.10.2026, dependency-cruiser 18.5.0, Graphviz 14.1.2.

## Formaty wyjścia (`-T`)

| Format | Zastosowanie | Kod wyjścia przy naruszeniach |
|---|---|---|
| `err` (domyślny) | lista naruszeń i podsumowanie | liczba błędów (`error`) |
| `err-long` | jak `err`, z komentarzami reguł | liczba błędów |
| `err-html` | raport HTML dla ludzi | 0 |
| `json` | pełny wynik; `summary.error`, `summary.warn`, `summary.violations`; wejście `depcruise-fmt` | 0 |
| `text` | `a → b`, po jednej zależności w wierszu | 0 |
| `dot`, `ddot` | graf modułów albo katalogów dla Graphviz | 0 |
| `archi` | graf zwinięty do warstw | 0 |
| `mermaid`, `d2` | graf do dokumentacji w Markdown lub D2 | 0 |
| `flat` | graf dot bez grupowania w katalogi (dla dużych, płaskich projektów) | 0 |
| `baseline` | lista naruszeń w formacie linii bazowej | 0 |

`-f PLIK` zapisuje wynik do pliku zamiast na stdout. Kontrola w CI musi używać `err` albo czytać
`summary.error` z JSON.

## Filtry grafu

| Opcja | Działanie |
|---|---|
| `-I, --include-only REGEX` | tylko pasujące moduły |
| `-x, --exclude REGEX` | pomija moduły |
| `-X, --do-not-follow REGEX` | moduł jest w grafie, jego zależności nie |
| `-F, --focus REGEX`, `--focus-depth N` | moduły i sąsiedzi do głębokości N |
| `-R, --reaches REGEX` | moduły i wszystko, co do nich sięga („co dotknie zmiana”) |
| `-A, --affected [REWIZJA]` | pliki zmienione od rewizji (domyślnie `main`) i ich zależni — wymaga gita |
| `-H, --highlight REGEX` | wyróżnia moduły w grafie |
| `-S, --collapse REGEX\|CYFRA` | zwija moduły do katalogów, np. `2` albo `"^pakiety/[^/]+/"` |

Rysowanie: `depcruise src -T dot | dot -Tsvg -o graf.svg`; strona z podświetlaniem ścieżek:
`… | dot -Tsvg | depcruise-wrap-stream-in-html > graf.html`. Przy setkach modułów najpierw `archi`
albo `--collapse`, potem szczegóły jednej części przez `--focus`.

## Linia bazowa

```
depcruise src --baseline                                 # zapis .dependency-cruiser-known-violations.json
depcruise src --ignore-known                             # zgłasza tylko nowe naruszenia
depcruise src --baseline --baseline-mode shrink-only     # usuwa naprawione, nie dopisuje nowych
```

- Sprawdzone: `--baseline` wypisuje `baseline  : 3 violations` i `new / same / stale`; `--ignore-known`
  kończy się kodem 0 z komunikatem `3 known violations ignored`, a nowy zakazany import daje kod 1.
- `--baseline-mode`: `full` (domyślnie, zastępuje wszystko), `shrink-only` (tylko zmniejsza — do CI po
  naprawach), `format` (przepisuje bez zmiany zawartości).
- Plik leży w katalogu uruchomienia; dołącz go do repozytorium. Przegląd zmian w pliku: lista ma się
  skracać, nowe wpisy to pogorszenie.
- Wycofywany alias `depcruise-baseline` robi to samo (w 18.5.0 zapisuje poprawny plik); w nowych
  skryptach używaj `depcruise --baseline`.

## Kontrola w CI i hak przed commitem

```
depcruise src --ignore-known                          # kod > 0 przy nowym błędzie
depcruise src -T json -f wynik.json || true           # artefakt do raportów
depcruise-fmt wynik.json -T err-html -f raport.html   # raport HTML bez ponownej analizy
```

W haku przed commitem (lefthook, pre-commit) ogranicz analizę do zmian: `depcruise src --affected
origin/main --ignore-known`. Pamięć podręczna `--cache` przyspiesza powtórki, ale zakłada
`node_modules/.cache/dependency-cruiser` w projekcie — dopisz go do `.gitignore`.

## depcruise, madge, knip — podział pracy

| Pytanie | Narzędzie |
|---|---|
| czy import jest dozwolony, czy warstwy są szczelne | `depcruise` |
| czy są cykle — jako błąd kontroli z regułą i wyjątkami | `depcruise` |
| czy są cykle — szybki przegląd bez konfiguracji, obraz grafu | `madge --circular`, `madge -i` |
| kto zależy od pliku | `madge --depends`, `depcruise --reaches` |
| czy plik, eksport albo zależność jest nieużywana | `knip` |
| czy kod jest skopiowany | `jscpd` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `depcruise` · danaco-id-0684 · plik `references/graphs-baseline-and-ci.md`
