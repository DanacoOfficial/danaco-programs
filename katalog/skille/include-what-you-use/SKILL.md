---
name: include-what-you-use
description: "Porządkuje dyrektywy #include w C i C++ (include-what-you-use 0.23 na clang 19.1.7): dla każdego pliku wskazuje zbędne nagłówki, brakujące bezpośrednie nagłówki (symbol dostępny tylko przechodnio) i pełną listę potrzebnych; iwyu_tool przechodzi cały projekt z compile_commands.json, fix_include nanosi poprawki, -Xiwyu --error daje kod wyjścia dla CI, pliki mapowań uczą narzędzie nagłówków bibliotek. Używaj zawsze przy porządkach w #include, przy skracaniu czasu kompilacji, gdy kod przestaje się kompilować po zmianie wersji biblioteki standardowej, i przed refaktoryzacją nagłówków."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0731
  program: include-what-you-use
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.23"
---

# include-what-you-use — higiena #include w C i C++

Zasada „dołączaj to, czego używasz”: każdy plik dołącza wprost nagłówki symboli, których używa, i nic więcej.
Symbol widoczny tylko przechodnio (np. `std::pair` przez `<map>`) jest kruchy — inna wersja biblioteki
standardowej przestaje go dociągać i kod się nie kompiluje. Zbędne nagłówki wydłużają kompilację.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `include-what-you-use` (alias `iwyu`) → nakładka na `/danaco-nexus/danaco-programs/kod/iwyu/program` |
| wersja | `include-what-you-use 0.23 based on Ubuntu clang version 19.1.7` (Clang 19, nie 21 jak reszta LLVM) |
| narzędzia pakietu | `iwyu_tool` (bez `.py`), `fix_include` |
| kody wyjścia | 0 także przy sugestiach; **1 z `-Xiwyu --error`**, gdy są zmiany do zrobienia |

## Kiedy include-what-you-use, a kiedy inny program

| Zadanie | Program |
|---|---|
| zbędne i brakujące `#include` | **include-what-you-use** |
| błędy i zapachy kodu | `clang-tidy`, `cppcheck` |
| nieużywane nagłówki w edytorze (podpowiedź) | `clangd` (IncludeCleaner), `clang-include-cleaner` |
| formatowanie i kolejność bloków `#include` | `clang-format` |

## Wywołanie

iwyu działa jak kompilator: `include-what-you-use <flagi clang> plik.cpp`, więc przyjmuje `-std=`, `-I`, `-D`.
Opcje własne idą przez `-Xiwyu`: `--error` (kod 1 przy sugestiach), `--mapping_file=plik.imp`,
`--no_fwd_decls`, `--cxx17ns`, `--verbose=N`. Plik musi się kompilować — błąd kompilacji zatrzymuje analizę.

## Przepisy

### Sugestie dla jednego pliku

```bash przepis
cp "$SKILL_DIR/assets/licznik.cpp" p.cpp
include-what-you-use -std=c++17 p.cpp > wynik.txt 2>&1; echo "kod=$?"
grep -A1 -E 'should (add|remove) these lines' wynik.txt | grep -E '^#include|^- #include'
# oczekiwane: kod=0
# oczekiwane: #include <utility>  // for pair
# oczekiwane: - #include <vector>  // lines 3-3
```

Wynik idzie na stderr i kończy się sekcją `The full include-list for p.cpp:`. Bez `--error` kod wyjścia nie
mówi nic o sugestiach.

### Kontrola w CI

```bash przepis
cp "$SKILL_DIR/assets/licznik.cpp" p.cpp
include-what-you-use -Xiwyu --error -std=c++17 p.cpp > /dev/null 2>&1 || echo "kod=$?"
# oczekiwane: kod=1
```

### Cały projekt i naniesienie poprawek

```bash przepis
cp "$SKILL_DIR/assets/licznik.cpp" p.cpp
printf '[{"directory":"%s","file":"p.cpp","arguments":["clang++","-std=c++17","-c","p.cpp"]}]\n' "$PWD" > compile_commands.json
iwyu_tool -p . > iwyu.txt 2>&1
fix_include --nosafe_headers < iwyu.txt | grep -o 'IWYU edited 1 files'
grep -E '^#include' p.cpp
clang++ -std=c++17 -fsyntax-only p.cpp && echo kompiluje-sie
# oczekiwane: IWYU edited 1 files
# oczekiwane: #include <map>
# oczekiwane: #include <utility>
# oczekiwane: kompiluje-sie
```

W prawdziwym projekcie bazę daje `cmake -DCMAKE_EXPORT_COMPILE_COMMANDS=ON` albo `bear -- make`;
`iwyu_tool -p build -j 4`. `fix_include` zmienia pliki na miejscu: uruchamiaj na czystym drzewie git, przejrzyj
diff i zawsze przebuduj projekt. Bez `--nosafe_headers` nie usuwa nagłówków z plików `.h`.

### Brakujący nagłówek zatrzymuje analizę

```bash przepis
printf '#include <vector>\nint main() { std::string s = "x"; std::vector<int> v; return (int)(s.size() + v.size()); }\n' > z.cpp
include-what-you-use -std=c++17 z.cpp > z.txt 2>&1 || echo "kod=$?"
grep -o "no type named 'string' in namespace 'std'" z.txt
# oczekiwane: kod=1
# oczekiwane: no type named 'string' in namespace 'std'
```

iwyu jest frontendem Clanga: kod, który się nie kompiluje, daje błąd kompilatora zamiast sugestii. Brak
sugestii przy błędzie kompilacji nie znaczy „wszystko w porządku”.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| CI przechodzi mimo sugestii | kod 0 bez `--error` | `-Xiwyu --error` albo szukanie `should add`/`should remove` |
| błędy kompilacji zamiast sugestii | brak `-I`, `-D`, `-std` | `iwyu_tool -p` z bazą kompilacji |
| sugeruje prywatne nagłówki biblioteki (`<bits/…>`) | brak mapowania | `-Xiwyu --mapping_file=…imp` z mapą prywatny → publiczny |
| `fix_include` zepsuł kompilację | nagłówki zbiorcze, makra | przegląd diffu, przebudowa, `// IWYU pragma: keep` przy nagłówku do zachowania |
| różnice względem clang 21 | iwyu bazuje na Clang 19 | nowe rozszerzenia języka mogą nie być znane |

## Pliki paczki

- `assets/licznik.cpp` — plik ze zbędnym `<vector>` i brakującym `<utility>` do prób.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `include-what-you-use` · danaco-id-0731 · plik `SKILL.md`
