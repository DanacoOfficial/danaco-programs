# build.zig — wzorce systemu budowy i integracji

## Minimalny build.zig dla programu wykonywalnego (ręcznie, bez `zig init`)

```zig
const std = @import("std");

pub fn build(b: *std.Build) void {
    const target = b.standardTargetOptions(.{});
    const optimize = b.standardOptimizeOption(.{});

    const exe = b.addExecutable(.{
        .name = "program",
        .root_source_file = b.path("src/main.zig"),
        .target = target,
        .optimize = optimize,
    });
    b.installArtifact(exe);

    const run_cmd = b.addRunArtifact(exe);
    run_cmd.step.dependOn(b.getInstallStep());
    const run_step = b.step("run", "Uruchom program");
    run_step.dependOn(&run_cmd.step);
}
```

`standardTargetOptions`/`standardOptimizeOption` automatycznie dodają do `zig build` flagi
`-Dtarget=TRIPLE` i `-Doptimize=Debug|ReleaseSafe|ReleaseFast|ReleaseSmall` bez ręcznego
definiowania — użytkownik projektu wywołuje np. `zig build -Dtarget=x86_64-windows
-Doptimize=ReleaseFast` bez potrzeby znajomości wnętrza `build.zig`.

## Kompilacja krzyżowa przez sam build.zig (bez Cargo/zig cc bezpośrednio)

```
zig build -Dtarget=x86_64-windows-gnu -Doptimize=ReleaseSmall
zig build -Dtarget=aarch64-linux-gnu
zig build -Dtarget=wasm32-freestanding
```

Ten sam mechanizm co `zig cc -target`, ale zintegrowany z pełnym systemem budowy projektu
wielo­plikowego — jedna flaga `-Dtarget` przełącza cel dla **całego** projektu (wszystkich
plików źródłowych, zależności z `build.zig.zon`), nie tylko pojedynczego pliku jak w `zig cc`.

## Wiązanie z istniejącym kodem C w tym samym projekcie Zig

```zig
const lib = b.addStaticLibrary(.{
    .name = "biblioteka_c",
    .target = target,
    .optimize = optimize,
});
lib.addCSourceFile(.{ .file = b.path("src/kod.c"), .flags = &.{"-std=c11"} });
lib.linkLibC();

exe.linkLibrary(lib);
exe.addIncludePath(b.path("include"));
```

Zig potrafi kompilować i linkować kod C **w tym samym** procesie budowy co własny kod Zig — bez
osobnego kroku `make`/`cmake` dla części C projektu; `linkLibC()` dołącza standardową bibliotekę C
zgodną z docelową platformą (tą samą, której `zig cc` używa samodzielnie).

## Menedżer pakietów: dodanie zależności z internetu

```
zig fetch --save https://github.com/przyklad/biblioteka/archive/refs/tags/v1.0.0.tar.gz
```

Dopisuje wpis do `build.zig.zon` (`.dependencies.biblioteka = .{ .url = "...", .hash = "..." }`) z
automatycznie wyliczonym hashem zawartości — kolejne `zig build` pobiera i weryfikuje tę dokładną
zawartość (integralność łańcucha dostaw wbudowana w sam menedżer pakietów, analogicznie do
`Cargo.lock`/`package-lock.json`, ale z hashem **całej zawartości** paczki, nie tylko wersji).

## Diagnostyka: gdy `cargo-zigbuild`/`cargo-xwin` zawodzi niejasno

Skrócona procedura (pełny opis w skillu `cargo-kompilacja-krzyzowa`): sprowadź problem do
najmniejszego możliwego przypadku, pomijając Cargo całkowicie:

```
echo 'int main(){return 0;}' > t.c
zig cc -target TWOJ_TRIPLE -o t t.c && ./t; echo $?
```

Jeśli to się powiedzie — problem leży w warstwie Cargo/rustup (brakujący `rust-std` dla danego
triple, niepoprawna konfiguracja `Cargo.toml`/flag `--target`), nie w samym `zig`. Jeśli **to**
też zawiedzie — dopiero wtedy warto zgłębiać ewentualny problem z samym wsparciem `zig` dla danego,
mniej popularnego triple (rzadkie, ale zdarzają się luki dla bardzo egzotycznych platform).

## Zig jako pojedynczy, przenośny plik binarny — dystrybucja do innych zadań/kontenerów

Ponieważ cały kompilator to jeden statyczny plik binarny bez zależności systemowych, kopiowanie go
do innego środowiska (np. obrazu kontenera budującego, innego konta na tym samym serwerze) to
zwykłe `cp`/`scp` samego pliku `zig` — bez instalatora, bez menedżera pakietów systemowych, bez
ryzyka konfliktu wersji z inną instalacją zig na tej samej maszynie (różne wersje mogą współistnieć
jako osobne pliki binarne pod różnymi ścieżkami/nazwami, np. `zig-0.16.0`, `zig-0.15.0`).
