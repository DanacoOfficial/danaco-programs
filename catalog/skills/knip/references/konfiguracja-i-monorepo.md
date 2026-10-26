---
skill: knip
danaco-id: danaco-id-0765
program: knip
plik: references/konfiguracja-i-monorepo.md
temat: "Konfiguracja knip.json, wtyczki frameworków, monorepo, fałszywe alarmy, piaskownica i przegląd wielu projektów"
---

# Konfiguracja, monorepo i fałszywe alarmy

## Kiedy czytać ten plik

Czytaj, gdy zakładasz `knip.json` od podstaw, raport zawiera podejrzanie dużo „Unused files”,
pracujesz w monorepo z `workspaces`, analizujesz cudze repozytorium albo przygotowujesz okresowy
przegląd wielu projektów naraz.

## Gdzie knip szuka konfiguracji

`-c, --config PLIK` albo kolejno: `knip.json`, `knip.jsonc`, `.knip.json`, `.knip.jsonc`, `knip.ts`,
`knip.js`, `knip.config.ts`, `knip.config.js`, pole `knip` w `package.json`. Plik `.ts` wymaga
środowiska, które go wykona — w projektach na Bun użyj `knip-bun`.

## Najważniejsze pola `knip.json`

| Pole | Do czego |
|---|---|
| `entry` | dodatkowe punkty wejścia (globy): skrypty migracji, pliki ładowane dynamicznie |
| `project` | pliki brane pod uwagę przy szukaniu nieużywanych (domyślnie wszystkie źródła) |
| `ignore` | pliki wyłączone z raportu |
| `ignoreDependencies` | zależności używane poza kodem (np. wtyczka wymieniona tylko w konfiguracji PostCSS) |
| `ignoreBinaries` | binarki ze skryptów, których nie ma w zależnościach (np. globalne narzędzia) |
| `ignoreExportsUsedInFile` | nie zgłaszaj eksportu używanego w tym samym pliku |
| `include`, `exclude` | typy zgłoszeń jak w opcjach `--include`, `--exclude` |
| `workspaces` | ustawienia dla każdego pakietu monorepo |

Wzorzec aplikacji:

```json
{
  "$schema": "https://unpkg.com/knip@6/schema.json",
  "entry": ["src/index.ts", "skrypty/migracja-*.ts"],
  "project": ["src/**/*.ts", "skrypty/**/*.ts"],
  "ignoreDependencies": ["autoprefixer"],
  "ignoreExportsUsedInFile": true
}
```

Każdy wpis `ignore*` opisz w repozytorium (dlaczego jest bezpieczny) — inaczej kolejna osoba nie odróżni
świadomego wyjątku od zapomnianego martwego kodu. Gdy knip wypisze „Configuration hints” (np. zbędny
wzorzec `entry`, który i tak wykrył), usuń go; `--treat-config-hints-as-errors` robi z podpowiedzi błąd.

## Wtyczki frameworków

knip ma wbudowane wtyczki, które same dodają punkty wejścia i pliki konfiguracyjne: Vite
(`vite.config.*`, `index.html`), Next.js (`pages/`, `app/`), Vitest i Jest (pliki `*.test.*`,
`*.spec.*`), Playwright, ESLint, Prettier, Storybook, Astro, Svelte, Nuxt i dziesiątki innych.
Wtyczka włącza się, gdy pakiet frameworka jest w zależnościach. Gdy nie wczyta konfiguracji (brak
`node_modules`), część raportu to fałszywe alarmy — najpierw `npm ci`, potem analiza.

## Monorepo

```json
{
  "workspaces": {
    ".": { "entry": ["skrypty/*.js"] },
    "pakiety/*": { "entry": ["src/index.ts"], "project": ["src/**/*.ts"] }
  }
}
```

`knip` analizuje cały graf naraz (wykrywa też zależność między pakietami), `--workspace pakiety/b`
zawęża raport do jednego pakietu (nazwa, katalog albo glob, `!` wyklucza), `--strict` liczy tylko
bezpośrednie zależności bieżącego pakietu. Biblioteki publikowane na zewnątrz mają eksporty używane poza
repozytorium — dla nich rozważ `"exclude": ["exports", "types"]` zamiast wyciszania każdego eksportu.

## Typowe fałszywe alarmy

| Sytuacja | Rozwiązanie |
|---|---|
| import dynamiczny `` import(`./tryby/${n}.js`) `` | `entry: ["src/tryby/*.js"]` |
| plik uruchamiany ręcznie (migracja, seed) | dopisz do `entry` |
| eksport tylko dla testu w tym samym katalogu | `ignoreExportsUsedInFile: true` |
| typ publikowany dla konsumentów biblioteki | JSDoc `/** @public */` albo `exclude: ["types"]` |
| eksport wewnętrzny oznaczony `@internal` | `--tags=-internal` wyłącza takie eksporty z raportu |
| element enumu używany przez `Object.values` | `/** @public */` przy enumie |

Nagły wysyp „Unused files” po zmianie `knip.json` zwykle oznacza za wąskie `entry` albo `project`,
nie realny martwy kod — najpierw sprawdź konfigurację.

## Obce repozytorium

knip wykonuje pliki konfiguracyjne projektu (wcześniejsza próba: `vitest.config.ts` z `writeFileSync`
zapisał plik poza projektem). Cudzy kod analizuj w kopii w `$TMPDIR`, najlepiej w piaskownicy
`bwrap` z systemem tylko do odczytu i bez sieci:

```bash
bwrap --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --setenv TMPDIR /tmp \
  --bind "$PWD" "$PWD" --unshare-all --die-with-parent knip --no-progress --reporter compact
```

Zapis jest wtedy możliwy tylko w katalogu projektu, a próba zapisu poza nim kończy się `EROFS`.

## Przegląd wielu projektów

knip rzadko pasuje do haka przed commitem (liczy cały graf przy każdym commicie). Lepsze jest zadanie
okresowe, np. raz w miesiącu, zbierające liczby z raportów JSON:

```bash
for p in */; do
  [ -f "$p/package.json" ] || continue
  (cd "$p" && nice knip --reporter json --no-exit-code 2>/dev/null) | python3 -c "
import json, sys
d = json.load(sys.stdin)['issues']
print('$p', 'pliki:', sum(len(i.get('files', [])) for i in d), 'eksporty:', sum(len(i.get('exports', [])) for i in d), 'zależności:', sum(len(i.get('dependencies', [])) for i in d))"
done
```

Sekwencja porządków w jednym projekcie: `knip --dependencies` → `npm uninstall …` → `knip --files` →
przegląd → `knip --fix --fix-type exports,types` → formater → lint → `tsc --noEmit` → testy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `knip` · danaco-id-0765 · plik `references/konfiguracja-i-monorepo.md`
