---
name: i18next-cli
description: "Zarządza kluczami tłumaczeń i18next w kodzie JavaScript, TypeScript i React (i18next-cli 1.74.4): extract wyciąga wywołania t() do plików JSON z formami liczby mnogiej według CLDR (dla polskiego _one, _few, _many, _other), status pokazuje procent przetłumaczenia i kończy się kodem 1 przy brakach, extract --ci wykrywa klucze dodane w kodzie bez aktualizacji zasobów, lint znajduje tekst na sztywno w JSX, sync wyrównuje strukturę języków, rename-key zmienia klucz w kodzie i plikach, types generuje definicje TypeScript. Używaj zawsze, gdy projekt używa i18next albo react-i18next i trzeba wyciągnąć klucze, sprawdzić kompletność tłumaczeń, dodać kontrolę i18n do CI albo znaleźć nieprzetłumaczony tekst, także gdy użytkownik nie wymienia i18next-cli. Tłumaczenia gettext w Pythonie obsługuje pybabel, pliki PO translate-toolkit."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0730
  program: i18next-cli
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.74.4"
---

# i18next-cli

Narzędzie wiersza poleceń ekosystemu i18next: czyta kod statycznie, znajduje wywołania `t()`
i utrzymuje pliki zasobów JSON wszystkich języków. Rozumie wyłącznie konwencje i18next — projekt
z `next-intl`, `lingui` albo `vue-i18n` wymaga innych narzędzi.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/i18next-cli` — nakładka `sh` na `kod/node/bin/i18next-cli` (Node 26) |
| wersja | 1.74.4 |
| konfiguracja | `i18next.config.js` albo `.ts` w katalogu projektu; `-c` wskazuje inną ścieżkę |
| sieć | potrzebna tylko w `locize-*` i `localize` (usługa Locize z kluczem API) |

## Kiedy i18next-cli, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| klucze `t()` w JS, TS, React z i18next | `i18next-cli` |
| tłumaczenia gettext aplikacji Pythona | `pybabel` |
| konwersje PO, XLIFF, JSON, kontrola jakości tłumaczeń | `translate-toolkit` |
| nieużywane pliki i zależności projektu JS | `knip` |
| samo wyszukanie tekstu w kodzie | `rg` |

## Zasady pracy

1. Konfigurację przygotuj przed pierwszym `extract`. Bez niej program zadaje pytanie interaktywne,
   a bez terminala kończy się `ExitPromptError: User force closed the prompt`.
2. Pierwszy język w `locales` jest głównym: `extract` wpisuje mu klucz jako wartość domyślną,
   pozostałym pusty tekst, `sync` dopasowuje do niego strukturę pozostałych.
3. Dla polskiego `extract` tworzy cztery formy liczby mnogiej (`_one` 1, `_few` 2–4 i 22–24, `_many`
   0, 5–21, 25, `_other` ułamki) — przetłumacz wszystkie.
4. Klucze muszą być statyczne: `t(`stan.${stan}`)` nie zostanie wyciągnięte i użytkownik zobaczy
   surowy klucz. Zamiast tego jawna mapa wywołań `t('stan.oplacona')`.
5. `extract` i `sync` zapisują pliki zasobów, `sync` usuwa klucze nieobecne w języku głównym —
   uruchamiaj na czystym drzewie gita i przeglądaj diff.
6. Kontrola w CI: `extract --ci` (kod 1, gdy kod ma klucze bez zasobów), `lint`, `status` (kod 1 przy
   brakach tłumaczeń).

## Przepisy

### Konfiguracja i ekstrakcja z polską liczbą mnogą

```bash przepis
mkdir -p src
printf 'export default {\n  locales: ["en", "pl"],\n  extract: {\n    input: ["src/**/*.{js,jsx,ts,tsx}"],\n    output: "locales/{{language}}/{{namespace}}.json"\n  }\n};\n' > i18next.config.js
printf 'export function Koszyk({ t, n }) {\n  return [t("koszyk.tytul"), t("koszyk.produkty", { count: n })];\n}\n' > src/koszyk.js
i18next-cli extract 2>&1 | grep -o 'Extraction complete'
jq -c '.koszyk | keys' locales/pl/translation.json
jq -c '.koszyk | keys' locales/en/translation.json
# oczekiwane: Extraction complete
# oczekiwane: ["produkty_few","produkty_many","produkty_one","produkty_other","tytul"]
# oczekiwane: ["produkty_one","produkty_other","tytul"]
```

### Status jako kontrola kompletności

```bash przepis
mkdir -p src
printf 'export default { locales: ["en", "pl"], extract: { input: ["src/**/*.js"], output: "locales/{{language}}/{{namespace}}.json" } };\n' > i18next.config.js
printf 'export const k = (t) => [t("koszyk.tytul")];\n' > src/k.js
i18next-cli extract > /dev/null
i18next-cli status > wynik.txt 2>&1 || echo "kod=$?"
grep -o 'Incomplete translations detected' wynik.txt
jq '.koszyk.tytul = "Koszyk"' locales/pl/translation.json > p.json && mv p.json locales/pl/translation.json
i18next-cli status | grep -o '100% (1/1 keys)'
# oczekiwane: kod=1
# oczekiwane: Incomplete translations detected
# oczekiwane: 100% (1/1 keys)
```

### Klucz dodany w kodzie bez zasobów i tekst na sztywno

```bash przepis
mkdir -p src
printf 'export default { locales: ["en", "pl"], extract: { input: ["src/**/*.{js,jsx}"], output: "locales/{{language}}/{{namespace}}.json" } };\n' > i18next.config.js
printf 'export const k = (t) => t("koszyk.tytul");\n' > src/k.js
i18next-cli extract > /dev/null
printf 'export const n = (t) => t("nowy.klucz");\n' > src/n.js
i18next-cli extract --ci > ci.txt 2>&1 || echo "ci kod=$?"
printf 'export function P() { return <button title="Koszyk">Dodaj do koszyka</button>; }\n' > src/p.jsx
i18next-cli lint > lint.txt 2>&1 || grep -o 'Found hardcoded string: "Dodaj do koszyka"' lint.txt
# oczekiwane: ci kod=1
# oczekiwane: Found hardcoded string: "Dodaj do koszyka"
```

`extract --ci` zapisuje brakujące klucze i zwraca 1 — w CI wynik to sygnał „uruchom extract lokalnie
i zatwierdź zasoby”. `lint` widzi tekst w JSX (treść i atrybuty), ale nie zwykłe stałe napisowe w `.js`.

### Klucz dynamiczny ginie, zmiana nazwy klucza

```bash przepis
mkdir -p src
printf 'export default { locales: ["en", "pl"], extract: { input: ["src/**/*.js"], output: "locales/{{language}}/{{namespace}}.json" } };\n' > i18next.config.js
printf 'export const s = (t, st) => t(`stan.${st}`);\nexport const z = (t) => t("koszyk.tytul");\n' > src/s.js
i18next-cli extract > /dev/null
jq -c '.stan // "brak klucza stan"' locales/pl/translation.json
i18next-cli rename-key koszyk.tytul koszyk.naglowek > /dev/null
grep -o 'koszyk.naglowek' src/s.js
jq -c '.koszyk | keys' locales/en/translation.json
# oczekiwane: "brak klucza stan"
# oczekiwane: koszyk.naglowek
# oczekiwane: ["naglowek"]
```

### Synchronizacja usuwa klucze spoza języka głównego

```bash przepis
mkdir -p locales/en locales/pl
printf 'export default { locales: ["en", "pl"], extract: { input: ["src/**/*.js"], output: "locales/{{language}}/{{namespace}}.json" } };\n' > i18next.config.js
printf '{"a": "A"}\n' > locales/en/translation.json
printf '{"a": "A po polsku", "stary": "zostanie usunięty"}\n' > locales/pl/translation.json
i18next-cli sync > /dev/null
jq -c '.' locales/pl/translation.json
# oczekiwane: {"a":"A po polsku"}
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ExitPromptError: User force closed the prompt` | brak `i18next.config.js` | utwórz konfigurację przed `extract` |
| w interfejsie surowy klucz `stan.oplacona` | klucz z szablonu z parametrem | jawne wywołania `t('stan.…')` |
| „2 produktów” albo brak formy | przetłumaczone tylko `_one` i `_other` | uzupełnij `_few` i `_many` |
| zniknęło tłumaczenie po `sync` | klucz nieobecny w języku głównym | dodaj klucz do kodu i `extract`, potem `sync` |
| `lint` nie widzi tekstu | stała napisowa poza JSX | przegląd kodu albo `instrument --dry-run` |
| CI przechodzi mimo nowych kluczy | brak `extract --ci` w kontroli | `extract --ci && lint && status` |

## Pliki paczki

- `references/konfiguracja-i-typy.md` — czytaj, gdy rozszerzasz `i18next.config.js` (przestrzenie
  nazw, separatory, wartości domyślne, funkcje), generujesz typy TypeScript (`types`), migrujesz
  konfigurację `i18next-parser` albo oceniasz `instrument` i `localize`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `i18next-cli` · danaco-id-0730 · plik `SKILL.md`
