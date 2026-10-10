---
skill: ast-grep
danaco-id: danaco-id-0631
program: ast-grep
plik: references/porownanie-narzedzi.md
temat: "Kiedy ast-grep, a kiedy comby, jscodeshift, openrewrite, serena, semgrep lub linter; pomiar na tym samym zadaniu w 478 miejscach"
---

# ast-grep a comby, jscodeshift, openrewrite, serena i inne narzędzia

Kiedy czytać ten plik: gdy zadanie nie pasuje wprost do reguły ast-grep albo gdy trzeba wybrać
narzędzie do masowej zmiany i uzasadnić wybór.

## Pomiar na tym samym zadaniu

Zadanie: zmiana wywołania `createHttpTestServer(t)` i `createHttpTestServer(t, {…})` na wersję z obiektem w 478
miejscach 26 plików TypeScript (projekt `ky`, `references/przepisy-migracje.md`, przypadek 3).

| Narzędzie | Czas | Zmienione miejsca | Rozmiar definicji zmiany | Uwagi |
|---|---|---|---|---|
| ast-grep (2 reguły YAML) | 0,10 s | 478 | 20 wierszy YAML | wynik czysty, bez zmian formatowania |
| comby (2 szablony z `-rule`) | 0,91 s | 476 | 2 wiersze | opuścił 2 wywołania w `retry.ts` po literale regex z apostrofem |
| jscodeshift (codemod JS) | 0,72 s | 478 | 15 wierszy JavaScript | przepisał wywołania wielowierszowo: 1478 dodanych wierszy zamiast 478, potrzebny prettier |

Zdanie dla comby jest reprodukowalne bez plików: `printf "const a = /I'm a Teapot/;\nfoo(1);\n" | comby 'foo(:[a])' 'bar(:[a])' -stdin -stdout -matcher .ts`
zostawia `foo(1)`, bo apostrof w literale regex otwiera w jego leksykalnym modelu napis. `ast-grep` parsuje
ten sam kod i zmienia `foo(1)` (przepis w `SKILL.md`).

## Wybór

| Zadanie | Narzędzie | Dlaczego |
|---|---|---|
| ta sama zmiana lub zakaz w wielu plikach, język z gramatyką | **ast-grep** | drzewo, reguły z testem, `fix`, CI |
| język lub format bez gramatyki tree-sitter (szablony, konfiguracje, rzadkie języki) | **comby** | szablony z dziurami `:[x]` rozumieją nawiasy i napisy w wielu językach, bez gramatyki |
| zmiana wymagająca logiki w kodzie (zależna od kilku węzłów, dopisanie importu, obliczenia) w JS lub TS | **jscodeshift** | pełne API drzewa i JavaScript; wymaga formatera po zmianie |
| migracje Javy i JVM (Spring, JUnit, wersje języka) | **openrewrite** | gotowe, wersjonowane przepisy, model typów Javy; projekty Maven |
| rename symbolu, usunięcie nieużywanego symbolu, odwołania | **serena**, `gopls rename` | znają typy i zakresy; ast-grep zmieni wszystkie metody `Close` o tej nazwie |
| gotowe zestawy reguł bezpieczeństwa z analizą przepływu | **semgrep** | tysiące reguł społeczności, taint |
| reguła istnieje w linterze języka | **ruff**, **eslint**, **golangci-lint** z `--fix` | zna typy i `requires-python`; patrz przypadek `httpx` |
| zwykły tekst bez struktury | `rg` i `sd` | szybciej i prościej |

## Kiedy ast-grep nie wystarcza (z pomiarem)

- **Typy.** Dwie metody `Close()` na dwóch typach to ten sam wzorzec; ast-grep zmieni obie. Rename
  jednego symbolu: `gopls rename` albo `serena`. Kontrola: kompilator zgłosi, że zmieniłeś za dużo.
- **Importy.** Poprawka nie dopisuje ani nie usuwa importów: `goimports -w`, `ruff --select F401 --fix`,
  `eslint --fix` / organizer importów.
- **Wersja języka.** `any` w module `go 1.12` (15 poprawnych składniowo zmian, 4 pakiety bez
  kompilacji w `cobra` 1.0.0).
- **Makra.** Rust: wywołania w argumentach makr są niewidoczne (30 z 93 `.unwrap()` w `fd`).
- **Logika.** „Zamień tylko jeśli drugi argument jest literałem napisowym o danej długości” zrobi
  `constraints` z regexem, ale „oblicz nową nazwę z dwóch argumentów i dopisz import” to już codemod JS.

## Kiedy comby bije ast-grep

Format bez parsera: `.hcl`, `.toml`, szablony `.tmpl`, Dockerfile, Makefile, pliki konfiguracji — ast-grep
ma 28 języków (Bash, Go, TS, Tsx, Python, Rust, Java, Kotlin, C, C++, C#, Html, Css, Json, Yaml, Hcl,
Lua, Nix i inne; lista w `opcje-i-srodowisko.md`), a comby działa wszędzie z matcherem `.generic`. Zadanie
szybkie, jednorazowe, bez testu reguły i bez CI to też domena comby; zawsze `-diff` przed `-in-place`.

## OpenRewrite i serena: gdzie nie uruchamiano

Dla `openrewrite` i `serena` paczka nie ma pomiaru na tym samym zadaniu (Maven i serwery języka to osobne
środowiska); wybór opiera się na opisach programów i charakterze zadania: Java na Mavenie to
`openrewrite dryRun`, rename z typami i zasięgiem to `serena` (odwołania do symbolu wskazuje `find_referencing_symbols`).
Obie ścieżki zakończ kompilacją i testami, tak jak po ast-grep.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ast-grep` · danaco-id-0631 · plik `references/porownanie-narzedzi.md`
