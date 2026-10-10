---
name: clangd
description: "Serwer języka C i C++ (clangd 21.1.8, LSP) dla edytorów i agentów: definicje, odwołania, podpowiedzi, diagnostyka kompilatora i clang-tidy w czasie pisania, indeks w tle; flagi bierze z compile_commands.json albo pliku .clangd, a --check=plik sprawdza jeden plik bez edytora i kończy się kodem 3 przy błędach. Używaj zawsze, gdy edytor lub agent nie widzi nagłówków projektu C/C++, przy konfiguracji LSP dla C/C++, przy pytaniu, czy clangd poprawnie parsuje plik, i przy nawigacji po dużym repozytorium C++. Analizę całego projektu w CI robią clang-tidy i cppcheck."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0668
  program: clangd
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.1.8"
---

# clangd — serwer języka C i C++

clangd parsuje pliki tak jak kompilator, więc jakość podpowiedzi zależy od flag. Najczęstszy problem to
„file not found” dla nagłówków projektu — prawie zawsze brak bazy kompilacji, nie błąd kodu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `clangd` → `/danaco-nexus/danaco-programs/bin/clangd`; `Ubuntu clangd version 21.1.8`; alias `clangd-21` |
| `--check` | kod 0 i `All checks completed, 0 errors`; **kod 3** i `N errors` przy błędach |
| indeks | z `--background-index` zapisuje `.cache/clangd/index` w katalogu projektu — do `.gitignore` |

## Kiedy clangd, a kiedy inny program

| Zadanie | Program |
|---|---|
| LSP dla edytora lub agenta, sprawdzenie jednego pliku | **clangd** |
| analiza całego projektu w CI | `clang-tidy`, `cppcheck` |
| baza kompilacji z Makefile | `bear` |
| formatowanie | `clang-format` |

## Skąd clangd bierze flagi

1. `compile_commands.json` w katalogu pliku albo wyżej, albo wskazany `--compile-commands-dir=build`.
2. Plik `.clangd` (YAML) w projekcie: `CompileFlags: {Add: [-Iinclude, -DX=1], Remove: [-fopenmp]}`,
   `Diagnostics: {ClangTidy: {Add: [bugprone-*]}}`.
3. Bez obu — domyślne flagi (`clang m.c`) i fałszywe błędy nagłówków.

Kompilator spoza Clang (np. `arm-none-eabi-gcc`) w bazie wymaga `--query-driver=/ścieżka/**/arm-none-eabi-*`,
żeby clangd poznał jego katalogi systemowe.

## Przepisy

Skrypt `scripts/projekt-probny.sh` tworzy `m.c`, który kompiluje się tylko z `-Iinclude`.

### Bez flag: fałszywy błąd nagłówka i kod 3

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh"
clangd --check=m.c > wynik.txt 2>&1 || echo "kod=$?"
grep -oE "\[pp_file_not_found\] Line 1: 'konfig.h' file not found|All checks completed, [0-9]+ errors" wynik.txt
# oczekiwane: kod=3
# oczekiwane: [pp_file_not_found] Line 1: 'konfig.h' file not found
# oczekiwane: All checks completed, 2 errors
```

### Z bazą kompilacji

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh"
mkdir build
printf '[{"directory":"%s","file":"m.c","arguments":["clang","-Iinclude","-c","m.c"]}]\n' "$PWD" > build/compile_commands.json
clangd --compile-commands-dir=build --check=m.c 2>&1 | tail -1 | grep -o 'All checks completed, 0 errors'
# oczekiwane: All checks completed, 0 errors
```

W prawdziwym projekcie bazę daje `cmake -DCMAKE_EXPORT_COMPILE_COMMANDS=ON` albo `bear -- make`.

### Z plikiem .clangd

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh"
printf 'CompileFlags:\n  Add: [-Iinclude]\n' > .clangd
clangd --check=m.c 2>&1 | tail -1 | grep -o 'All checks completed, 0 errors'
# oczekiwane: All checks completed, 0 errors
```

`.clangd` przydaje się, gdy bazy nie ma albo trzeba coś dodać lub usunąć z flag budowy (np. flagi GCC,
których Clang nie zna).

## Użycie jako serwer

- Edytor uruchamia `clangd` sam przez stdin i stdout; typowe argumenty: `--background-index --clang-tidy
  --header-insertion=never -j=4`.
- `--clang-tidy` dokłada diagnostykę clang-tidy z `.clang-tidy` projektu.
- `--log=verbose` pokazuje, z jakimi flagami parsowany jest plik (linia `internal (cc1) args are:`).
- `--check` nie zastępuje analizatora: „0 errors” znaczy tylko, że plik się parsuje.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `'x.h' file not found` w edytorze | brak bazy kompilacji | `bear -- make`, CMake z eksportem, `.clangd` z `-I` |
| `unknown argument` przy flagach GCC | Clang nie zna flagi z budowy GCC | `.clangd`: `CompileFlags: {Remove: [-flaga]}` |
| brak nagłówków systemowych kompilatora krzyżowego | clangd nie uruchamia nieznanych kompilatorów | `--query-driver=…` |
| `.cache/clangd` w repozytorium | indeks w tle | `.gitignore` |
| skrypt nie wykrył błędu | sprawdza się tekst zamiast kodu wyjścia | `--check` zwraca 3 przy błędach |

## Pliki paczki

- `scripts/projekt-probny.sh` — plik `m.c` z nagłówkiem w `include/`, wymagający `-Iinclude`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `clangd` · danaco-id-0668 · plik `SKILL.md`
