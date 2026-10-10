---
name: mise
description: "mise 2026.9 odtwarza środowisko projektu z jednego pliku mise.toml: przypięte wersje Node, Pythona, Go, Javy, Zig i setek narzędzi CLI (backendy core, aqua, npm, cargo), plik blokady mise.lock z sumami sha256, zmienne środowiskowe katalogu i zadania z zależnościami oraz pomijaniem aktualnych kroków (sources/outputs). Używaj zawsze, gdy projekt wymaga innej wersji języka niż ta na serwerze, gdy repozytorium ma mise.toml albo .tool-versions, gdy pada „przypnij wersje narzędzi”, „mise run”, „mise trust”, „zastąp Makefile prostymi zadaniami”. Środowisko i zależności Pythona to uv, same zmienne katalogu direnv, same zadania just."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0785
  program: mise
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2026.9.15"
---

# mise

mise łączy trzy role: menedżer wersji (jak nvm, pyenv, asdf), zmienne środowiskowe katalogu (jak
direnv) i uruchamiacz zadań (jak make czy just). Na tym serwerze służy do odtworzenia środowiska
konkretnego projektu klienta — programy dla agentów są już w katalogu programów i nie instaluje
się ich odpowiedników przez mise.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `mise` → `/danaco-nexus/danaco-programs/kod/mise/program/mise` |
| wersja | 2026.9.15 (ostrzeżenie o nowszej wersji pomijaj; nie uruchamiaj `mise self-update`) |
| dane konta | `/danaco-nexus/danaco-cache/konta/<konto>/local/share/mise` — każde konto pobiera wersje osobno |
| aktywacja | brak `mise activate` w powłoce agenta — używaj `mise exec`, `mise run`, `eval "$(mise env)"` |
| sieć | bezpośrednia; pobranie gotowej binarki (`jq` z aqua) trwa około 1 s |

Kiedy co innego: wersja nieistotna — program z katalogu po nazwie (`node`, `node24`, `go`,
`python3`); środowisko i pakiety Pythona — `uv`; same zmienne katalogu — `direnv`; same zadania
bez wersji narzędzi — `just` albo `make`; izolacja procesów — kontenery (mise podmienia tylko `PATH`).

## Model w pięciu punktach

1. **Zaufanie per plik.** Każdy nowy lub zmieniony `mise.toml` wymaga `mise trust`, inaczej mise
   odmawia pracy w katalogu. Przeczytaj plik przed zaufaniem: `run =` i `[env]` z cudzego
   repozytorium wykonują się na serwerze.
2. **`install` ≠ `use`.** `mise install x@1` tylko pobiera; `mise use x@1` pobiera i dopisuje
   do `[tools]`.
3. **Backend decyduje o koszcie.** `mise registry jq` → `aqua:jqlang/jq asdf:…`. `core:` i `aqua:`
   to gotowe binarki (sekundy); `cargo:` i `go:` kompilują (minuty) — wtedy `nice` i `timeout`.
4. **Bez powłoki interaktywnej:** `mise exec -- polecenie`, `eval "$(mise env)"`, `mise run zadanie`.
5. **Kolejność konfiguracji:** globalny `config.toml` → `mise.toml` (repozytorium) →
   `mise.local.toml` (w `.gitignore`) → zmienne środowiska; `mise config` pokazuje aktywne pliki.

## Przepisy

Przepisy izolują mise skryptem `scripts/izoluj.sh` (dane w `./.mise-izolacja`) i korzystają ze
wzoru `assets/mise.toml` (jq 1.8.1, zmienna `NAZWA`, zadania `gen` i `test`).

### Zaufanie, instalacja, lista

```bash przepis
. "$SKILL_DIR/scripts/izoluj.sh" && cp "$SKILL_DIR/assets/mise.toml" .
mise ls > przed.txt 2>&1 || true; grep -o 'are not trusted' przed.txt
mise trust 2>&1
mise install 2>/dev/null
mise ls 2>/dev/null | tr -s ' ' | cut -d' ' -f1,2
# oczekiwane: are not trusted
# oczekiwane: mise trusted
# oczekiwane: jq 1.8.1
```

### Zadania z zależnością i pomijaniem aktualnych kroków

```bash przepis
. "$SKILL_DIR/scripts/izoluj.sh" && cp "$SKILL_DIR/assets/mise.toml" . && mise trust 2>/dev/null && mise install 2>/dev/null
echo '{"x":7}' > dane.json
mise run test 2>&1 | grep -E '^\[gen\] \$|test OK'
mise run test 2>&1 | grep -o 'sources up-to-date, skipping'
echo '{"x":8}' > dane.json
mise run test > /dev/null 2>&1 || echo "kod=$?"
# oczekiwane: [gen] $ jq -r .x dane.json > wynik.txt
# oczekiwane: test OK
# oczekiwane: sources up-to-date, skipping
# oczekiwane: kod=1
```

`depends` uruchamia `gen` przed `test`; `sources`/`outputs` pomijają krok, gdy wynik jest nowszy
od źródeł; błąd zadania przechodzi na kod wyjścia. `mise tasks` wypisuje zadania z opisami.

### Plik blokady i instalacja tylko z niego

```bash przepis
. "$SKILL_DIR/scripts/izoluj.sh" && cp "$SKILL_DIR/assets/mise.toml" . && mise trust 2>/dev/null && mise install 2>/dev/null
mise lock 2>&1 | grep -o 'Lockfile written'
grep -c 'sha256' mise.lock
mise install --locked 2>&1 | grep -o 'all tools are installed'
# oczekiwane: Lockfile written
# oczekiwane: 7
# oczekiwane: all tools are installed
```

`mise.lock` ma sumy i adresy dla siedmiu platform (także macOS i arm64) — trafia do repozytorium.
W CI: `mise install --locked` (albo `MISE_LOCKED=1`) odmawia instalacji spoza blokady.

### Jednorazowe użycie i zmienne projektu

```bash przepis
. "$SKILL_DIR/scripts/izoluj.sh" && cp "$SKILL_DIR/assets/mise.toml" . && mise trust 2>/dev/null && mise install 2>/dev/null
mise exec -- jq --version
mise env 2>/dev/null | grep -c '^export NAZWA='
mise registry jq 2>/dev/null | grep -o 'aqua:jqlang/jq'
# oczekiwane: jq-1.8.1
# oczekiwane: 1
# oczekiwane: aqua:jqlang/jq
```

`mise exec narzędzie@wersja -- polecenie` pobiera i uruchamia wersję raz, bez zmian w `mise.toml`.
`mise exec -g` nie istnieje (`-g` mają tylko `use` i `install`).

## Zasady dla plików trafiających do repozytorium klienta

- Wersje dokładne (`22.23.3`), nie `22` ani `latest`.
- `mise.lock` śledzony; `mise.local.toml` i `.env` w `.gitignore`.
- Sekrety nigdy w `mise.toml` — `_.file = ".env"` w `[env]` albo `mise.local.toml`. `mise env`
  wypisuje także sekrety z `.env`: nie wklejaj jego wyniku do raportu, licz tylko wiersze.
- Zadanie: jedna czynność z sensownym kodem wyjścia; `sources`/`outputs` dla kroków kosztownych,
  bez `outputs` dla kroków z efektem ubocznym (wdrożenie); `depends` zamiast łańcucha `&&`.
- Instaluj tylko to, czego projekt używa: jq i Node 22 to razem około 205 MB.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Config files in … are not trusted` (także „error parsing config file”) | plik bez `trust` | przeczytaj plik, `mise trust` |
| `WARN x installed but not activated` | `install` zamiast `use` | `mise use x@wersja` |
| narzędzie nadal z `/usr/bin` | wywołanie bez `mise exec` lub `mise env` | `mise exec -- …` |
| `mise ls` pokazuje `(missing)` | wpis w `mise.toml`, brak plików | `mise install` |
| instalacja trwa minuty i zajmuje CPU | backend `cargo:` albo `go:` | `mise registry x`, wybierz `aqua:`; inaczej `nice … timeout` |
| różne wersje u różnych osób | wersja pływająca albo brak blokady | wersje dokładne, `mise lock`, `--locked` |
| zadanie nic nie robi mimo zmian | `outputs` nowsze od źródeł | `mise run --force zadanie` |
| `Permission denied` przy zapisie | zapis do `~` albo katalogu programów | zmienne `MISE_*_DIR` (`scripts/izoluj.sh`) |

## Pliki paczki

- `scripts/izoluj.sh` — wczytaj przez `.` przed próbą albo pracą jednorazową, żeby całe dane mise
  trafiły do jednego katalogu, który potem usuniesz.
- `assets/mise.toml` — wzór pliku projektu z narzędziem, zmienną i zadaniami; kopiuj jako start.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mise` · danaco-id-0785 · plik `SKILL.md`
