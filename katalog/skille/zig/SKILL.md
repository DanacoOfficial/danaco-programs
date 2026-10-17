---
name: zig
description: "Zig 0.16 kompiluje programy w języku Zig i jest kompilatorem krzyżowym C i C++ bez osobnych toolchainów: zig cc -target dla Windows, aarch64, musl (statycznie) i starszego glibc (x86_64-linux-gnu.2.17), system budowy build.zig, testy z wykrywaniem wycieków pamięci, zig fmt, translate-c. Używaj zawsze, gdy trzeba zbudować binarkę C dla innej platformy albo starego Linuksa, statyczny plik bez zależności, program lub test w Zig, gdy pada „skompiluj na Windows z Linuksa”, „binarka na stary serwer”, „statyczna binarka”, „build.zig”. Kompilacja natywna C na ten serwer to gcc lub clang, Rust na inne cele to cargo-zigbuild."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0922
  program: zig
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.16.0"
---

# zig

Zig to język, ale na serwerze najczęściej przydaje się jako kompilator krzyżowy C: jeden plik
z wbudowanymi nagłówkami i źródłami libc dla dziesiątek celów. Ten plik podaje sprawdzone
wywołania, różnice API wersji 0.16 względem przykładów z sieci i pułapki.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `zig` → `/danaco-nexus/danaco-programs/bin/zig` → `kod/zig/program/zig` |
| wersja | 0.16.0 (`zig version`), host `x86_64-linux-gnu.2.43` |
| pamięć podręczna | globalna `$XDG_CACHE_HOME/zig` (`/danaco-nexus/danaco-cache/konta/<konto>/xdg/zig`), lokalna `.zig-cache/` w projekcie |
| czas | pierwsza kompilacja libc dla nowego celu: kilka–kilkanaście sekund na wielu rdzeniach; kolejne z pamięci |

Kiedy co innego: kompilacja C/C++ na ten serwer w istniejącym projekcie — `gcc`, `clang`, `cmake`;
Rust na inne platformy — `cargo-zigbuild` (używa zig pod spodem) albo `cargo-xwin`; instalator
Windows — `makensis`; podpowiedzi w edytorze dla Zig — `zls`.

## Przepisy

### Program w Zig i test z wykrywaniem wycieku

```bash przepis
cp "$SKILL_DIR/assets/main.zig" "$SKILL_DIR/assets/suma.c" .
zig test main.zig suma.c -lc 2>&1 | tail -1
cat > w.zig <<'EOF'
const std = @import("std");
test "wyciek" {
    const a = std.testing.allocator;
    const w = try a.alloc(u8, 4);
    try std.testing.expect(w.len == 4);
}
EOF
zig test w.zig > w.log 2>&1 || echo "kod=$?"; grep -o '1 tests leaked memory' w.log
# oczekiwane: All 1 tests passed.
# oczekiwane: kod=1
# oczekiwane: 1 tests leaked memory
```

`std.testing.allocator` oblewa test, gdy pamięć nie zostanie zwolniona — bez valgrinda. Funkcja,
która alokuje, przyjmuje `std.mem.Allocator`; zwolnienie zapisuj zaraz po alokacji (`defer`),
a w funkcji zwracającej zasób `errdefer`.

### Binarka C na inne platformy jednym kompilatorem

```bash przepis
# limit: 600
printf '#include <stdio.h>\n#include <math.h>\nint main(void){printf("sqrt=%%.3f\\n", sqrt(2.0));return 0;}\n' > c.c
zig cc -target x86_64-linux-musl -O2 c.c -o c_musl && ./c_musl
file c_musl | grep -o 'statically linked'
zig cc -target aarch64-linux-musl -O2 c.c -o c_arm && file c_arm | grep -o 'ARM aarch64'
zig cc -target x86_64-windows-gnu -O2 c.c -o c.exe && file c.exe | grep -o 'PE32+ executable'
# oczekiwane: sqrt=1.414
# oczekiwane: statically linked
# oczekiwane: ARM aarch64
# oczekiwane: PE32+ executable
```

Cel podawaj pełną trójką `arch-os-abi`. `musl` daje plik statyczny, uruchamialny na każdym
Linuksie tej architektury i w obrazie `FROM scratch`. Plik `.exe` sprawdzisz bez Windows przez
`wine` albo w strefie `maszyna-windows`.

### Binarka na stary Linux (wybrana wersja glibc)

```bash przepis
printf '#include <stdio.h>\n#include <math.h>\nint main(void){printf("sqrt=%%.3f\\n", sqrt(2.0));return 0;}\n' > c.c
zig cc -target x86_64-linux-gnu.2.17 -O2 c.c -o c_217 -lm && ./c_217
objdump -T c_217 | grep -oE 'GLIBC_[0-9.]+' | sort -Vu | tail -1
# oczekiwane: sqrt=1.414
# oczekiwane: GLIBC_2.2.5
```

Zwykłe `gcc` na tym serwerze wiąże z glibc 2.43 i plik nie uruchomi się na starszym systemie
(„version GLIBC_2.34 not found”). Sufiks `.2.17` w celu ogranicza symbole do wskazanej wersji.

### Projekt build.zig z kodem C, test i budowa krzyżowa

```bash przepis
# limit: 600
mkdir -p src && cp "$SKILL_DIR/assets/build.zig" . && cp "$SKILL_DIR/assets/main.zig" "$SKILL_DIR/assets/suma.c" src/
zig build -j4 run 2>&1 | tail -1
# opcja-spoza-pomocy: --summary — pomoc zig build --help
zig build -j4 test --summary all 2>&1 | grep -o 'run test 1 pass'
zig build -j4 -Dtarget=x86_64-windows-gnu -Doptimize=ReleaseSmall && ls zig-out/bin/
# oczekiwane: suma=5
# oczekiwane: run test 1 pass
# oczekiwane: program.exe
```

`assets/build.zig` używa API 0.16 (`b.createModule`, `.root_module`). Przykłady z sieci
z `.root_source_file` bezpośrednio w `addExecutable` albo z `addStaticLibrary` są dla wersji
sprzed 0.15 i nie skompilują się — szczegóły w `references/build-zig.md`.

### Formatowanie i kontrola składni jako kontrola

```bash przepis
printf 'const std = @import("std");\npub fn main() void {\n        std.debug.print("x\\n", .{});\n}\n' > b.zig
zig fmt --check b.zig || echo "fmt-kod=$?"
zig fmt b.zig >/dev/null && zig fmt --check b.zig && echo sformatowany
printf 'const std = @import("std")\n' > z.zig
zig ast-check z.zig > a.log 2>&1 || head -1 a.log
# oczekiwane: fmt-kod=1
# oczekiwane: sformatowany
# oczekiwane: expected ';' after declaration
```

`zig fmt --check` nie zmienia plików i wypisuje nazwy niesformatowanych — do CI i pre-commit.
`zig ast-check` sprawdza składnię bez kompilacji.

### Nagłówek C jako kod Zig

```bash przepis
printf 'int dodaj(int a, int b) { return a + b; }\n' > p.h
zig translate-c p.h > p.zig && grep -o 'pub export fn dodaj' p.zig
# oczekiwane: pub export fn dodaj
```

`translate-c` pisze na stdout i nie zna `-o` — przekieruj wynik do pliku.

## Tryby optymalizacji

| `-O` | Kontrole (przepełnienie, granice tablic) | Kiedy |
|---|---|---|
| `Debug` (domyślny) | tak, panika ze stosem | praca i testy |
| `ReleaseSafe` | tak | wydania — panika zamiast cichego błędu |
| `ReleaseFast` | nie (zachowanie niezdefiniowane) | obliczenia po testach w Safe i pomiarze zysku |
| `ReleaseSmall` | nie | narzędzia, gdzie liczy się rozmiar; dodaj `-fstrip` |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `no field named 'root_source_file'` w `build.zig` | API sprzed 0.15 | `b.createModule(.{ .root_source_file = … })` i `.root_module` |
| kod z sieci się nie kompiluje | Zig przed 1.0 zmienia API co wersję | sprawdź `minimum_zig_version` w `build.zig.zon`; tutaj 0.16.0 |
| `unrecognized parameter: '-o'` | `translate-c` pisze na stdout | `zig translate-c p.h > p.zig` |
| `-target windows` odrzucony | niepełny cel | pełna trójka `x86_64-windows-gnu` |
| pierwsza kompilacja celu zajmuje wszystkie rdzenie | budowa libc w pamięci podręcznej | `nice`, `zig build -j4`; kolejne kompilacje są szybkie |
| test przechodzi, a kod wyjścia 1 | wyciek wykryty przez `std.testing.allocator` | zwolnij pamięć (`defer`) |
| `zig fmt` zmienił plik, a tego nie chciałeś | bez `--check` formatuje w miejscu | `--check` w CI |

`.zig-cache/` i `zig-out/` w projekcie można usunąć w całości — `zig build` odtworzy je.

## Pliki paczki

- `assets/build.zig` — wzór `build.zig` dla 0.16 (moduł, kod C, kroki `run` i `test`); kopiuj
  do nowego projektu zamiast `zig init`, gdy projekt łączy Zig z C.
- `assets/main.zig`, `assets/suma.c` — program próbny do wzoru i przepisów.
- `references/build-zig.md` — czytaj przy pisaniu lub naprawie `build.zig`, zależnościach
  `zig fetch`, budowie biblioteki i diagnozie `cargo-zigbuild`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zig` · danaco-id-0922 · plik `SKILL.md`
