---
skill: zig
danaco-id: danaco-id-0922
program: zig
plik: references/build-zig.md
temat: "System budowy build.zig w Zig 0.16: moduły, biblioteki, kod C, cele krzyżowe, zależności i diagnoza cargo-zigbuild"
---

# build.zig w Zig 0.16

Kiedy czytać ten plik: przy pisaniu albo naprawie `build.zig`, przy przenoszeniu projektu z wersji
sprzed 0.15, przy budowie biblioteki `.a` lub `.so`, dodawaniu zależności `zig fetch` i gdy
`cargo-zigbuild` zawodzi bez jasnej przyczyny. Wzór gotowy do skopiowania: `assets/build.zig`.

## Zmiana API, która psuje stare przykłady

Od 0.15 kompilowane artefakty nie przyjmują pliku źródłowego wprost — dostają moduł:

| Przed 0.15 (nie działa w 0.16) | Zig 0.16 |
|---|---|
| `b.addExecutable(.{ .root_source_file = …, .target = …, .optimize = … })` | `b.addExecutable(.{ .name = …, .root_module = b.createModule(.{ .root_source_file = …, .target = …, .optimize = … }) })` |
| `b.addStaticLibrary(.{ … })` | `b.addLibrary(.{ .linkage = .static, .name = …, .root_module = … })` |
| `b.addSharedLibrary(.{ … })` | `b.addLibrary(.{ .linkage = .dynamic, … })` |
| `exe.linkLibC()`, `exe.addCSourceFile(…)` | `.link_libc = true` w `createModule`, `mod.addCSourceFile(…)` |

Sprawdzony objaw starego API (10.10.2026):
`error: no field named 'root_source_file' in struct 'Build.ExecutableOptions'`.

## Biblioteka statyczna i współdzielona z kodu C

```zig
const lib_mod = b.createModule(.{ .target = target, .optimize = optimize, .link_libc = true });
lib_mod.addCSourceFile(.{ .file = b.path("src/suma.c"), .flags = &.{"-std=c11"} });
b.installArtifact(b.addLibrary(.{ .linkage = .static, .name = "suma", .root_module = lib_mod }));
b.installArtifact(b.addLibrary(.{ .linkage = .dynamic, .name = "sumad", .root_module = lib_mod }));
```

Wynik `zig build`: `zig-out/lib/libsuma.a` i `zig-out/lib/libsumad.so` (sprawdzone 10.10.2026).
Nagłówki dla innych projektów: `mod.addIncludePath(b.path("include"))`.

## Opcje wywołania `zig build`

| Opcja | Działanie |
|---|---|
| `-Dtarget=x86_64-windows-gnu` | cel całego projektu (z `standardTargetOptions`) |
| `-Doptimize=ReleaseSafe` albo `--release=safe` | tryb optymalizacji (z `standardOptimizeOption`) |
| `-j4` | limit równoległych zadań — na współdzielonym serwerze zawsze ustaw |
| `--summary all` | drzewo kroków z wynikami testów i czasem |
| `test`, `run`, nazwa kroku | kroki zdefiniowane przez `b.step(…)` |

## Zależności z sieci

```bash
zig fetch --save https://github.com/autor/biblioteka/archive/refs/tags/v1.0.0.tar.gz
```

Dopisuje do `build.zig.zon` adres i skrót zawartości; `zig build` pobiera paczkę do globalnej
pamięci podręcznej i odrzuca ją, gdy skrót się nie zgadza. W `build.zig`:
`const dep = b.dependency("biblioteka", .{ .target = target, .optimize = optimize });`
i `mod.addImport("biblioteka", dep.module("biblioteka"));`. Pole `minimum_zig_version`
w `build.zig.zon` mówi, dla jakiej wersji projekt napisano — porównaj z 0.16.0.

## Diagnoza `cargo-zigbuild` i budów krzyżowych

Sprowadź problem do jednego pliku C i tego samego celu:

```bash
printf 'int main(void){return 0;}\n' > t.c
zig cc -target aarch64-linux-gnu.2.17 t.c -o t && file t
```

Gdy to działa, przyczyna leży w warstwie Rusta (brak `rust-std` dla celu w `rustup`, zła trójka
w `--target`), nie w zig. Gdy nie działa — cel nie jest wspierany przez zig albo trójka ma błąd.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zig` · danaco-id-0922 · plik `references/build-zig.md`
