---
name: create-tauri-app
description: "Zakłada nowy projekt aplikacji Tauri 2: katalog src-tauri (Rust), interfejs z wybranego szablonu (vanilla, react, vue, svelte, solid, preact, angular, leptos, yew, dioxus i inne, także w TypeScript), menedżer pakietów (npm, pnpm, yarn, bun, cargo), identyfikator aplikacji, tryb nieinteraktywny (-y). Używaj zawsze, gdy trzeba rozpocząć aplikację desktopową lub mobilną w Tauri, przy „nowa aplikacja tauri”, „szkielet tauri”, „create-tauri-app”. Wspólne typy Rust i TypeScript daje typeshare, budowę pakietów program tauri."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1296
  program: create-tauri-app
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "4.8.0"
---

# create-tauri-app: szkielet aplikacji Tauri

create-tauri-app generuje strukturę projektu: `package.json`, katalog interfejsu (`src`, `index.html`, `vite.config.ts`), `src-tauri` z `Cargo.toml`, `tauri.conf.json` i kodem Rust. Z `-y` pomija pytania; wymagane są nazwa, szablon (`-t`), menedżer (`-m`) i identyfikator (`--identifier`). Nie instaluje zależności ani nie buduje — kolejne kroki (`npm install`, `npm run tauri dev`) wykonujesz sam. Wybór szablonu interfejsu nie wpływa na część napisaną w Rust, więc szkielet można później przenieść na inną bibliotekę interfejsu bez zmiany poleceń w `src-tauri`.

## Kiedy ten program, a kiedy inny

| Zadanie | Program |
|---|---|
| nowy szkielet aplikacji Tauri | **create-tauri-app** |
| budowa, uruchomienie i pakowanie aplikacji Tauri | `tauri` |
| wspólne typy Rust i TypeScript | `typeshare` |
| szkielet z własnego szablonu | `copier`, `cookiecutter` |
| aplikacja Electron | `electron` |

## Przepisy

### Aplikacja w TypeScript bez pytań

`-y` pomija pytania; wynik to pełna struktura z `src-tauri`.

```bash przepis
create-tauri-app probna -m npm -t vanilla-ts --identifier pl.danaco.probna -y > /dev/null 2>&1
ls probna probna/src-tauri | grep -E '^(package.json|Cargo.toml|tauri.conf.json)$'
# oczekiwane: package.json
# oczekiwane: Cargo.toml
# oczekiwane: tauri.conf.json
```

### Identyfikator i nazwa produktu

Identyfikator (odwrócona domena) trafia do `tauri.conf.json` i do nazw pakietów.

```bash przepis
create-tauri-app probna -m npm -t vanilla-ts --identifier pl.danaco.probna -y > /dev/null 2>&1
grep -E '"identifier"|"productName"' probna/src-tauri/tauri.conf.json
# oczekiwane: "identifier": "pl.danaco.probna"
# oczekiwane: "productName": "probna"
```

### Szablon React z TypeScript

Inny szablon interfejsu, ta sama część Rust.

```bash przepis
create-tauri-app aplikacja -m npm -t react-ts --identifier pl.danaco.aplikacja -y > /dev/null 2>&1
grep -E '"react"' aplikacja/package.json
ls aplikacja/src-tauri/src
# oczekiwane: "react"
# oczekiwane: main.rs
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak instalacji zależności po utworzeniu | program tylko tworzy pliki | `npm install` w katalogu projektu; budowa Rust wymaga `cargo` |
| pytania blokują skrypt | tryb interaktywny | `-y` razem z `-m`, `-t` i `--identifier` |
| katalog docelowy nie jest pusty | program odmawia | `-f` wymusza utworzenie w niepustym katalogu |
| Tauri 1 zamiast 2 | wersję wybiera `--tauri-version` | domyślnie najnowsza stabilna (2) |
| `tauri android init` wymaga SDK Androida | kroki mobilne z komunikatu końcowego | najpierw `npm run tauri dev` na desktopie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `create-tauri-app` · danaco-id-1296 · plik `SKILL.md`
