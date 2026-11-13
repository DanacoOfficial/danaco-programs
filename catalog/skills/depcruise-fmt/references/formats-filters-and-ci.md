---
skill: depcruise-fmt
danaco-id: danaco-id-0686
program: depcruise-fmt
plik: references/formats-filters-and-ci.md
temat: "Formaty i filtry depcruise-fmt 18.5.0, struktura wyniku JSON dependency-cruiser, raporty w CI"
---

# Formaty, filtry i CI

## Kiedy czytać ten plik

Czytaj, gdy dobierasz format raportu do odbiorcy, łączysz filtry w widok jednej części systemu,
potrzebujesz pól wyniku JSON do własnego skryptu albo budujesz krok CI, który z jednej analizy tworzy
kilka artefaktów.

## Dobór formatu

| Odbiorca, cel | Format | Dalej |
|---|---|---|
| log CI, terminal | `err` | z `-e` jako kontrola |
| przegląd w przeglądarce, artefakt CI | `err-html` | `-f raport.html` |
| dokumentacja w Markdown | `mermaid` | blok ```` ```mermaid ````, obraz przez `mmdc` |
| dokumentacja architektury | `archi` | `dot -Tsvg` |
| szczegółowy graf modułów | `dot` (z katalogami), `flat` (bez grupowania) | `dot -Tsvg`, `depcruise-wrap-stream-in-html` |
| graf katalogów | `ddot` | `dot -Tsvg` |
| diagram D2 | `d2` | `d2 graf.d2 graf.svg` |
| dalsza obróbka po filtrze | `json` | `jq`, ponownie `depcruise-fmt` |

Format `text` (`a → b` w wierszu) nie jest wymieniony w pomocy `depcruise-fmt`, ale działa (sprawdzone
10.10.2026) — przydaje się do szybkiego podglądu wyniku filtra.

## Filtry

| Opcja | Działanie | Przykład |
|---|---|---|
| `-I, --include-only REGEX` | tylko pasujące moduły | `'^src'` |
| `-x, --exclude REGEX` | pomija moduły | `'/test/'` |
| `-F, --focus REGEX` | moduły i ich bezpośredni sąsiedzi | `'^src/ui'` |
| `-R, --reaches REGEX` | moduły i wszystko, co do nich sięga | `'^src/domena/faktura'` |
| `-H, --highlight REGEX` | wyróżnienie w grafie | `'^src/dane'` |
| `-S, --collapse REGEX\|CYFRA` | zwinięcie do katalogów | `2`, `'^pakiety/[^/]+/'` |

Kolejność pracy na dużym projekcie: `archi` całości → `--collapse 2` → `--focus` jednego obszaru →
`--reaches` modułu, który zmieniasz. Wyrażenia działają na ścieżkach z pola `modules[].source`.

## Struktura wyniku JSON

| Pole | Treść |
|---|---|
| `modules[]` | `source`, `dependencies[]` (`resolved`, `dependencyTypes`, `circular`, `valid`, `rules`), `dependents`, `orphan`, `valid` |
| `summary.violations[]` | naruszenia: `type`, `from`, `to`, `rule.name`, `rule.severity` |
| `summary.error`, `summary.warn`, `summary.info` | liczby naruszeń według poziomu |
| `summary.advisedExitCode` | kod, którym zakończyłby się `depcruise -T err` |
| `summary.totalCruised`, `summary.totalDependenciesCruised` | liczba modułów i zależności |
| `summary.optionsUsed`, `summary.ruleSetUsed` | konfiguracja użyta przy analizie |

Kontrola bez `depcruise-fmt`: `jq -e '.summary.error == 0' wynik.json`.

## CI: jedna analiza, kilka artefaktów

```
depcruise src --ignore-known -T json -f wynik.json || true
depcruise-fmt wynik.json -T err -e                          # kontrola (kod niezerowy przy błędach)
depcruise-fmt wynik.json -T err-html -f raport.html         # artefakt dla przeglądu
depcruise-fmt wynik.json -T archi -f warstwy.dot && dot -Tsvg warstwy.dot -o warstwy.svg
```

`--ignore-known` przy zbieraniu JSON sprawia, że także raporty pomijają znane naruszenia z linii bazowej.
Zapisuj `wynik.json` jako artefakt — pozwala odtworzyć dowolny widok bez ponownej analizy, także po
scaleniu gałęzi.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `depcruise-fmt` · danaco-id-0686 · plik `references/formats-filters-and-ci.md`
