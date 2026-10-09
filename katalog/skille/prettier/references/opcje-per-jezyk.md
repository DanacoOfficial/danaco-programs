# Opcje specyficzne dla języków i integracja — pogłębienie

## Opcje CSS/SCSS/LESS

- `singleQuote` — dotyczy też cudzysłowów w wartościach CSS (`url('...')` vs `url("...")`).
- Prettier dla CSS zawsze dodaje spację po `:` w deklaracji i normalizuje białe znaki wokół
  selektorów — to zachowanie nie jest konfigurowalne (część filozofii „opinionated" prettiera: mniej
  opcji niż np. w stylelint).
- Prettier **nie** sortuje właściwości CSS, **nie** usuwa nieużywanych selektorów, **nie** sprawdza
  poprawności wartości (np. literówki w nazwie koloru) — to wszystko zadania dla `stylelint`, nie dla
  prettiera.

## Opcje HTML

- `htmlWhitespaceSensitivity`: `css` (domyślne, respektuje CSS `display` przy decyzji łamania linii —
  ale bez faktycznej analizy arkusza stylów, tylko heurystyka na podstawie nazwy znacznika), `strict`
  (traktuje białe znaki jako znaczące wszędzie), `ignore` (ignoruje białe znaki przy formatowaniu —
  może zmienić wygląd renderowanej strony dla elementów inline, używaj ostrożnie).
- `bracketSameLine` — czy `>` zamykającego znacznika wieloliniowego ma być na tej samej linii co
  ostatni atrybut, czy na nowej (styl JSX-podobny kontra klasyczny HTML).
- Prettier dla HTML zachowuje elementy inline (np. `<p>`, `<span>`, `<a>`) w jednej linii, jeśli się
  mieszczą — zweryfikowane w przepisie 9 głównego pliku: `<div class="a"><p>tekst</p></div>` zostało
  w jednej linii mimo że `div` i `body` wokół zostały rozbite na osobne linie. To rozróżnienie
  blok/inline jest wbudowane w reguły formatera HTML, nie konfigurowalne wprost jedną flagą.

## Opcje Markdown

- `proseWrap`: `preserve` (domyślne, nie zmienia łamania linii tekstu — tylko normalizuje białe
  znaki), `always` (zawija tekst do `printWidth`), `never` (usuwa łamanie linii, tekst w jednej
  linii). Dla treści portalu Danaco, gdzie Markdown trafia dalej do generatora HTML, `preserve` jest
  zwykle bezpieczniejsze — nie zmienia semantyki tam, gdzie łamanie linii było celowe (np. w listach
  zagnieżdżonych).
- Prettier normalizuje znaczniki list (`*`, `-`, `+` → jeden spójny znak, domyślnie `-`) i numerację
  list numerowanych (poprawia błędną kolejność `1. 1. 1.` na `1. 2. 3.`, jeśli lista jest ciągła).
- Tabele Markdown są automatycznie wyrównywane kolumnowo (spacje dopełniające) — czytelne w źródle,
  nie tylko po renderowaniu.

## `.editorconfig` a Prettier

`.editorconfig` to starszy, uniwersalny standard (wspierany przez większość edytorów bez wtyczek)
kontrolujący podstawy: wcięcia (spacje/taby, szerokość), końcówki linii, kodowanie, białe znaki na
końcu linii. Prettier **domyślnie czyta `.editorconfig`**, jeśli istnieje w projekcie (od wersji 2+),
i używa go jako wartości domyślnych dla `tabWidth`/`useTabs`/`endOfLine`, o ile nie są nadpisane w
`.prettierrc`. W projektach Danaco warto mieć oba pliki spójne — `.editorconfig` dla edytora (dopóki
plik nie przejdzie przez prettiera) i `.prettierrc` jako źródło prawdy dla właściwego formatowania;
rozbieżność między nimi bywa myląca dla kogoś edytującego plik ręcznie przed uruchomieniem prettiera.

## Współdzielony `.prettierrc` dla wielu projektów Danaco

Przy ~30 projektach warto mieć jeden config bazowy publikowany jako mały pakiet npm wewnętrzny albo
kopiowany z jednego źródła prawdy:

```json
{
  "singleQuote": true,
  "semi": true,
  "printWidth": 100,
  "tabWidth": 2,
  "trailingComma": "all",
  "endOfLine": "lf"
}
```

`"endOfLine": "lf"` jest ważne przy pracy wyłącznie na Linuksie (ten serwer) — wymusza znak nowej
linii Unix niezależnie od tego, jak plik trafił do repo (np. sklonowany z systemu Windows z `crlf`);
zapobiega diffom całego pliku wynikającym tylko ze zmiany końców linii.

## Wykrywanie parsera dla nietypowych rozszerzeń

Prettier domyślnie wykrywa parser po rozszerzeniu pliku. Dla plików bez standardowego rozszerzenia
(np. skrypt konfiguracyjny `.babelrc` bez `.json`, albo plik `.flowconfig`) użyj `--parser` wprost:

```bash
prettier --parser json .babelrc
```

Dla frameworków z własną składnią plików (Vue Single File Components `.vue`, Astro `.astro`,
Svelte `.svelte`) prettier obsługuje je przez **wbudowane** parsery od pewnej wersji dla części
formatów, ale niektóre wymagają dodatkowej wtyczki (`prettier-plugin-svelte` itp.) instalowanej per
projekt — sprawdź `prettier --support-info | grep -A3 nazwa_rozszerzenia`, żeby ustalić, czy dany
format jest obsługiwany natywnie w zainstalowanej wersji, zanim zgłosisz brak wsparcia jako błąd.

## Format `.prettierrc.js` z logiką warunkową

Dla configu, który ma się różnić zależnie od typu pliku w tym samym repo (rzadki przypadek, np.
inny `printWidth` dla dokumentacji niż dla kodu), użyj pola `overrides`:

```json
{
  "printWidth": 100,
  "overrides": [
    { "files": "*.md", "options": { "printWidth": 80, "proseWrap": "always" } },
    { "files": "*.json", "options": { "printWidth": 120 } }
  ]
}
```

`overrides` jest czytelniejsze niż osobne wywołania prettiera z różnymi flagami dla różnych
katalogów — jeden config, jedna komenda `prettier --write .` dla całego projektu.

## Integracja z hookami gita (lefthook)

Na serwerze Danaco dostępny jest `lefthook` (`/danaco-nexus/danaco-programs/bin/lefthook`) do uruchamiania
kontroli przy operacjach gita — typowy wzorzec to `prettier --write` tylko na plikach faktycznie
zmienianych w commicie (staged), nie na całym repo, żeby hook przed commitem był szybki nawet w
dużym systemie web:

```yaml
pre-commit:
  commands:
    prettier:
      glob: "*.{js,ts,jsx,tsx,css,scss,md,json}"
      run: prettier --write {staged_files} && git add {staged_files}
```

Wzorcowa konfiguracja `lefthook.yml` dla projektów Danaco leży w `/danaco-nexus/danaco-programs/zasoby/wzorce/
lefthook.yml` — warto z niej wystartować zamiast pisać hook od zera, i dopasować listę poleceń
(prettier, eslint, tsc) do realnych narzędzi używanych w danym projekcie klienta.
