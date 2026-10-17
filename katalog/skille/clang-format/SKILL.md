---
name: clang-format
description: "Formatuje kod C, C++, Objective-C, Java, JavaScript, JSON, Protobuf i C# (clang-format 21.1.8) według pliku .clang-format albo stylu LLVM, Google, Chromium, Mozilla, WebKit, GNU, Microsoft: -i zapisuje, --dry-run --Werror sprawdza w CI z kodem 1, git clang-format formatuje tylko zmienione linie, clang-format-diff działa na łatce, // clang-format off wyłącza fragment. Używaj zawsze, gdy trzeba sformatować pliki C/C++, ustawić styl projektu, dodać kontrolę formatowania do CI lub haka albo poprawić styl tylko w zmienionych liniach starego repozytorium."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0666
  program: clang-format
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.1.8"
---

# clang-format — formatowanie C i C++

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `clang-format` → `/danaco-nexus/danaco-programs/bin/clang-format`; `Ubuntu clang-format version 21.1.8` |
| aliasy | `clang-format-21`, `git-clang-format` (podpolecenie `git clang-format`), `clang-format-diff` |
| kody wyjścia | 0 przy formatowaniu na stdout i `-i`; **1 z `--dry-run --Werror`, gdy coś trzeba zmienić** |

## Kiedy clang-format, a kiedy inny program

| Zadanie | Program |
|---|---|
| styl C, C++, Objective-C, Protobuf | **clang-format** |
| błędy i zapachy kodu C/C++ | `clang-tidy`, `cppcheck` |
| Rust, Go | `cargo-fmt`, `gofmt` |
| JavaScript, TypeScript, JSON w projekcie webowym | `prettier`, `biome` |

## Opcje

| Opcja | Działanie |
|---|---|
| `-i` | zapis na miejscu (bez kopii) |
| `--style=file` (domyślnie) | najbliższy `.clang-format` w górę drzewa; bez pliku — po cichu styl LLVM |
| `--style=Google`, `--style='{BasedOnStyle: LLVM, IndentWidth: 4}'` | styl wbudowany albo w wierszu |
| `--dry-run --Werror` | tylko kontrola, błąd `code should be clang-formatted [-Wclang-format-violations]` |
| `--assume-filename=x.cpp` | język dla danych ze stdin |
| `--lines=10:20`, `--offset/--length` | tylko fragment pliku |
| `-dump-config` | pełna konfiguracja wybranego stylu |
| `--fallback-style=none` | bez `.clang-format` nie formatuj |

## Przepisy

### Kontrola w CI i zapis

```bash przepis
printf 'BasedOnStyle: LLVM\n' > .clang-format
printf 'int  main( ){return 0;}\n' > a.c
clang-format --dry-run --Werror a.c 2> kontrola.txt || echo "kod=$?"
grep -c 'code should be clang-formatted' kontrola.txt
clang-format -i a.c && cat a.c
clang-format --dry-run --Werror a.c && echo czysto
# oczekiwane: kod=1
# oczekiwane: 5
# oczekiwane: int main() { return 0; }
# oczekiwane: czysto
```

Bez `--dry-run --Werror` clang-format zawsze zwraca 0 — kontrola by nie działała.

### Styl projektu w .clang-format

```bash przepis
printf 'int*p;\nvoid f(){if(p){return;}}\n' > s.cpp
clang-format --style=LLVM s.cpp | head -1
printf 'BasedOnStyle: Google\nIndentWidth: 4\nColumnLimit: 100\n' > .clang-format
clang-format s.cpp | head -1
clang-format s.cpp | grep -c '^        return;' 
clang-format -style=llvm -dump-config | grep -E '^(ColumnLimit|IndentWidth):'
# oczekiwane: int *p;
# oczekiwane: int* p;
# oczekiwane: 1
# oczekiwane: ColumnLimit:     80
# oczekiwane: IndentWidth:     2
```

Punkt wyjścia dla nowego projektu: `clang-format -style=llvm -dump-config > .clang-format`, potem zmień
`BasedOnStyle`, `IndentWidth`, `ColumnLimit`. Zastany styl projektu wygrywa — nie zmieniaj go przy okazji
innej pracy.

### Tylko zmienione linie w starym repozytorium

```bash przepis
printf 'BasedOnStyle: LLVM\n' > .clang-format
git init -q . && git config user.email t@t && git config user.name t
printf 'int  stary( ){return 0;}\n' > b.c && git add . && git commit -qm start
printf 'int  stary( ){return 0;}\nint   nowy( int a ){return a+1;}\n' > b.c
git clang-format --diff > zmiany.diff || echo "kod=$?"
grep '^[-+][a-z]' zmiany.diff
# oczekiwane: kod=1
# oczekiwane: -int   nowy( int a ){return a+1;}
# oczekiwane: +int nowy(int a) { return a + 1; }
```

Stara linia zostaje bez zmian. `git clang-format --diff` kończy się kodem 1, gdy są zmiany — nadaje się wprost do haka przed commitem. Formatowanie całego repozytorium zrób raz, osobnym commitem dopisanym do
`.git-blame-ignore-revs`. Bez `--diff` `git clang-format` zapisuje zmiany w plikach.

### Fragment wyłączony z formatowania i stdin

```bash przepis
printf 'BasedOnStyle: LLVM\n' > .clang-format
printf '// clang-format off\nint macierz[2][2] = { {1,0},\n                     {0,1} };\n// clang-format on\nint  x;\n' > m.c
clang-format m.c | sed -n '2p;5p'
printf 'int  main( ){return 0;}' | clang-format --assume-filename=x.cpp
# oczekiwane: int macierz[2][2] = { {1,0},
# oczekiwane: int x;
# oczekiwane: int main() { return 0; }
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kontrola zawsze przechodzi | brak `--dry-run --Werror` | dodaj obie flagi |
| inny styl niż w projekcie | brak `.clang-format` w drzewie, domyślnie LLVM | plik w korzeniu repozytorium; `--fallback-style=none` |
| obcy styl (np. Chromium) w katalogu bez `.clang-format` | plik stylu w katalogu nadrzędnym, np. w `$TMPDIR` | własny `.clang-format` w katalogu pracy; `clang-format --dump-config plik \| grep BasedOnStyle` pokaże użyty styl |
| plik nadpisany bez możliwości cofnięcia | `-i` bez kopii | najpierw `--dry-run` albo czyste drzewo git |
| `$?` = 141 przy `clang-format … \| head` | SIGPIPE w potoku | bez potoku albo `${PIPESTATUS[0]}` |
| ogromny diff w starym repozytorium | formatowanie całości | `git clang-format` na zmienionych liniach |
| różne wyniki u członków zespołu | inne wersje clang-format | jedna wersja w CI i hakach (tu 21.1.8) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `clang-format` · danaco-id-0666 · plik `SKILL.md`
