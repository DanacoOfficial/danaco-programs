---
name: prettier
description: "Formatuje kod i dokumenty jednolitym stylem w 23 językach bez wtyczek (Prettier 3.9.9): JavaScript, TypeScript, JSX, CSS, SCSS, Less, HTML, Vue, Angular, Markdown, MDX, JSON, YAML, GraphQL, Handlebars; --check sprawdza bez zmian (kod 1), --write zapisuje, czyta .prettierrc, .prettierignore, .gitignore i .editorconfig. Używaj przed commitem i w CI przy każdej zmianie plików JS/TS/CSS/HTML/Markdown/JSON/YAML, gdy pada „sformatuj”, „prettier --check nie przechodzi”, „ujednolić styl w repo”, „ogromny diff po formatowaniu”, „jaki parser dla tego pliku”, „ustaw .prettierrc”, także gdy użytkownik nie wymienia prettier."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0822
  program: prettier
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "3.9.9"
---

# prettier

Formater „z opinią”: parsuje plik do drzewa składni i wypisuje go od nowa, więc ten sam plik zawsze
daje ten sam wynik. Zajmuje się wyłącznie wyglądem — logiki, typów i jakości CSS nie ocenia.

## 1. Kiedy prettier, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| formatowanie JS/TS/CSS/HTML/Markdown/JSON/YAML jednym stylem, `--check` w CI | `prettier` |
| projekt ma `biome.json` albo potrzebny lint i formatowanie jednym szybkim poleceniem | `biome` |
| błędy logiczne (`==`, nieużywane zmienne, obietnice bez `await`) | `eslint` albo `oxlint` |
| typy TypeScript | `tsc --noEmit` |
| jakość CSS (kolejność właściwości, jednostki, martwe selektory) | `stylelint` (prettier tylko formatuje) |
| optymalizacja SVG | `svgo` |
| `.astro`, `.svelte`, sortowanie klas Tailwind, PHP | wtyczka `prettier-plugin-*` w projekcie albo narzędzie ekosystemu |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/prettier` → `kod/node/lib/node_modules/prettier/bin/prettier.cjs` |
| wersja | `3.9.9` |
| języki | 23 wbudowane (`prettier --support-info`); wtyczek `prettier-plugin-*` brak |
| konfiguracja globalna | brak; `--find-config-path` w pustym katalogu kończy się `Can not find configure file` |
| pamięć podręczna | tylko z `--cache`; domyślnie `node_modules/.cache/prettier` — podawaj `--cache-location` w `$TMPDIR` |
| rejestr | dział `kod`, `obowiazkowy_dla: kod, web`, `w_kontroli_jakosci: true` (polecenie `danaco-quality-check` go nie wywołuje — formatowanie pilnuje hak albo CI) |

## 3. Zasady pracy

1. Na nieznanym projekcie najpierw podgląd (`prettier plik` albo `--check`), potem `--write`.
   Pierwsze formatowanie starego kodu zrób w osobnym commicie, oddzielnie od zmiany merytorycznej.
2. W kontroli i CI tylko `--check` (kod 0/1); `--write` wyłącznie na wyraźne żądanie zmiany plików.
3. Sprawdź styl projektu, zanim go narzucisz: `.prettierrc*`, pole `"prettier"` w `package.json`,
   `.editorconfig` (czytany domyślnie). `--find-config-path plik` mówi, który plik zadziała.
4. Ignorowanie: domyślnie `.gitignore` **i** `.prettierignore`. Plik zignorowany „przechodzi” `--check`
   z kodem 0 — przy podejrzanie łatwym sukcesie sprawdź `--file-info`.
5. Wzorce podawaj w apostrofach (`'src/**/*.ts'`), żeby rozwinął je prettier, nie powłoka.
6. Kolejność kontroli web: `prettier --check` → `eslint`/`oxlint` → `tsc` → testy; przy CSS
   `stylelint` przed `prettier --write`.
7. Kody wyjścia: 0 sformatowane albo pominięte, 1 pliki do formatowania, 2 błąd składni, brak parsera,
   wzorzec bez dopasowań.

## 4. Przepisy

### Przepis 1: kontrola, podgląd, zapis

```bash przepis
printf 'const   x = {a:1,b:2}\nfunction f(a,b) {\n    return a+b\n}\n' > zly.js
prettier --check zly.js || echo "kod=$?"
prettier zly.js | head -1
prettier --write zly.js
prettier --check zly.js
# oczekiwane: [warn] zly.js
# oczekiwane: kod=1
# oczekiwane: const x = { a: 1, b: 2 };
# oczekiwane: All matched files use Prettier code style!
```

`--check` niczego nie zmienia; `prettier plik` wypisuje wynik na stdout. Po `--write` zawsze
`git diff --stat`.

### Przepis 2: wiele języków jednym wywołaniem, lista do skryptu

```bash przepis
printf '.a{color:red;background : blue}\n' > s.css
printf 'klucz:    wartosc\nlista:\n    - a\n' > c.yaml
printf '# Tytul\n* punkt   jeden\n* punkt dwa\n' > d.md
printf '{"a":1,   "b":[1,2]}\n' > d.json
prettier --list-different . || echo "kod=$?"
prettier --write . > /dev/null && cat s.css d.md
# oczekiwane: c.yaml
# oczekiwane: kod=1
# oczekiwane:   background: blue;
# oczekiwane: - punkt jeden
```

### Przepis 3: konfiguracja projektu i jej diagnoza

```bash przepis
printf '{ "singleQuote": true, "semi": false, "printWidth": 100 }\n' > .prettierrc.json
printf 'const s = "x"; const n = 1;\n' > opcje.js
prettier opcje.js
prettier --find-config-path opcje.js
prettier --no-config opcje.js
# oczekiwane: const s = 'x'
# oczekiwane: .prettierrc.json
# oczekiwane: const s = "x";
```

Konfiguracja szukana jest w górę drzewa; `--no-config` wraca do ustawień domyślnych.

### Przepis 4: ignorowanie — sukces, który niczego nie sprawdził

```bash przepis
mkdir -p dist && printf 'var   x=1\n' > dist/bundle.js
printf 'dist/\n' > .prettierignore
prettier --check 'dist/**'; echo "kod=$?"
prettier --file-info dist/bundle.js
printf 'node_modules/\n' > .gitignore && mkdir -p node_modules && printf 'var y=2\n' > node_modules/x.js
prettier --file-info node_modules/x.js
# oczekiwane: All matched files use Prettier code style!
# oczekiwane: kod=0
# oczekiwane: "ignored": true
```

Plik w `dist/` nie jest sformatowany, a `--check` daje kod 0 — bo jest ignorowany. `.gitignore`
działa tak samo bez `.prettierignore`.

### Przepis 5: stdin, parser i pliki bez parsera

```bash przepis
echo 'const a={b:1}' | prettier 2>&1 || echo "kod=$?"
echo 'interface P{name:string}' | prettier --stdin-filepath p.ts
printf 'obraz' > plik.png
prettier --check -u '*.png' && echo "pominięty"
# oczekiwane: No parser and no file path given
# oczekiwane: kod=2
# oczekiwane:   name: string;
# oczekiwane: pominięty
```

### Przepis 6: `.editorconfig` zmienia wynik

```bash przepis
printf '[*]\nindent_size = 8\n' > .editorconfig
printf 'function f(){\nreturn 1\n}\n' | prettier --stdin-filepath ec.js | sed -n 2p | cat -A
printf 'function f(){\nreturn 1\n}\n' | prettier --stdin-filepath ec.js --no-editorconfig | sed -n 2p | cat -A
# oczekiwane:         return 1;$
# oczekiwane:   return 1;$
```

Stary `.editorconfig` w repozytorium cicho nadpisuje wcięcia i szerokość, gdy `.prettierrc` ich nie
ustawia.

### Przepis 7: tylko zmienione pliki i pamięć podręczna w `$TMPDIR`

```bash przepis
git init -q . && printf 'const a=1\n' > a.js && printf 'const b = 2;\n' > b.js
git add . && git -c user.name=t -c user.email=t@t commit -qm start
printf 'const b={c:3}\n' > b.js
git diff --name-only -- '*.js' | xargs -r prettier --check || echo "kod=$?"
prettier --write --cache --cache-location "$TMPDIR/prettier-cache-$$" b.js
# oczekiwane: [warn] b.js
# oczekiwane: kod=123
# oczekiwane: b.js
```

`xargs` zamienia kod 1 polecenia na 123 — w skryptach sprawdzaj `-ne 0`, nie `-eq 1`. `--cache` nie
działa z `--stdin-filepath`.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `--check` daje kod 0 dla katalogu, który powinien mieć błędy | pliki ignorowane przez `.prettierignore` albo `.gitignore` | `--file-info plik` → `ignored` |
| potok `... \| xargs prettier --check` daje 123 | `xargs` mapuje kody 1–125 na 123 | testuj `-ne 0` |
| `[error] No parser and no file path given` (kod 2) | stdin bez języka | `--stdin-filepath plik.js` albo `--parser babel` |
| `[error] No parser could be inferred for file` (kod 2) | wzorzec objął plik bez parsera | zawęź wzorzec albo `-u` |
| `[error] No files matching the pattern were found` (kod 2) | wzorzec nic nie dopasował | popraw wzorzec albo `--no-error-on-unmatched-pattern` |
| `SyntaxError` (kod 2) | błąd składni w pliku | napraw składnię (`eslint`, `tsc`), potem formatuj |
| formatuje inaczej niż oczekujesz | `.editorconfig` albo `.prettierrc` wyżej w drzewie | `--find-config-path`, `--no-editorconfig`, `--no-config` |
| ogromny diff po pierwszym `--write` | pierwsze formatowanie starego kodu | osobny commit formatowania |
| `.astro`, `.svelte`, Tailwind bez zmian lub błąd parsera | brak wtyczek na serwerze | wtyczka w `node_modules` projektu i `"plugins"` w konfiguracji |
| ESLint i prettier cofają sobie zmiany | reguły stylistyczne w ESLint | `eslint-config-prettier` jako ostatni obiekt konfiguracji ESLint |
| w projekcie pojawił się `node_modules/.cache/prettier` | `--cache` bez lokalizacji | `--cache-location "$TMPDIR/..."` |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/opcje-per-jezyk.md` | pełna tabela opcji z wartościami domyślnymi, zachowanie dla CSS, HTML, Markdown, YAML, `overrides` w `.prettierrc`, wspólna konfiguracja, hak lefthook, wydajność |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `prettier` · danaco-id-0822 · plik `SKILL.md`
