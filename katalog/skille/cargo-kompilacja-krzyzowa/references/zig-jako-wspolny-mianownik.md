# zig jako wspólny mianownik obu narzędzi

## Dlaczego oba narzędzia w ogóle istnieją, skoro Rust ma własny cross-compiling

Standardowy Rust (`rustup target add` + `cargo build --target`) **też** potrafi kompilować
krzyżowo, ale wymaga dwóch dodatkowych elementów poza samym `rust-std`: (1) linkera potrafiącego
wygenerować binarkę dla obcej platformy, (2) — dla celów glibc — dokładnie takiej wersji `glibc`,
jaką ma docelowa maszyna (bo statyczne linkowanie glibc jest oficjalnie nieobsługiwane przez samą
glibc). Tradycyjne rozwiązanie to budowanie w kontenerze Docker z dokładnie tą starą dystrybucją —
ciężkie, wolne, niewygodne w codziennej pracy.

**zig** (sam w sobie kompilator C/C++/Zig, patrz skill `zig`) rozwiązuje oba problemy naraz: ma
**wbudowany linker** działający dla dziesiątek tripli bez dodatkowej instalacji, oraz **własne,
zbudowane od zera sysrooty glibc** dla wielu wersji historycznych — bez potrzeby kontenera z tą
starą dystrybucją. `cargo-zigbuild` i `cargo-xwin` to w istocie **cienkie warstwy integracyjne**
między Cargo a możliwościami zig-a — stąd tak podobna składnia obu wtyczek i wspólna zależność od
jednego, tego samego pliku binarnego `zig` w systemie.

## Ten sam mechanizm bez Cargo — bezpośrednio przez zig

Dla porównania (i do diagnozowania, czy problem leży w Cargo/rustup czy w samym zig): to samo, co
robi `cargo-zigbuild` pod spodem dla kodu C, da się wywołać wprost:

```
zig cc -target x86_64-linux-gnu.2.17 -o program program.c
```

Potwierdzone w skillu `zig` (przepisy dla `zig cc -target x86_64-windows`) — sam zig, niezależnie
od Cargo, kompiluje krzyżowo bez żadnych dodatkowych pobrań poza samym zig. Gdy `cargo-xwin`/
`cargo-zigbuild` zawodzi w sposób niejasny, warto sprawdzić, czy analogiczne polecenie **samego**
zig (bez Cargo pośrodku) działa — jeśli tak, problem leży w warstwie Cargo/rustup (jak w
potwierdzonym przypadku `RUSTUP_HOME` w tym skillu), nie w samym zig.

## Macierz decyzyjna: które narzędzie do którego zadania

| Potrzeba | Narzędzie |
|---|---|
| Program Rust ma działać na Windows (MSVC ABI), host to Linux | `cargo-xwin` |
| Program Rust ma działać na Windows (GNU ABI), host to Linux | `x86_64-w64-mingw32-gcc` bezpośrednio, bez żadnej z tych dwóch wtyczek (skill `windows-krzyzowo-z-linuksa`) |
| Program Rust ma działać na starszym Linuksie (starszy glibc) niż host budujący | `cargo-zigbuild --target TRIPLE.WERSJA` — **potwierdzone działające na tym serwerze** |
| Program Rust ma działać na innej architekturze CPU (np. aarch64 z hosta x86_64) | `cargo-zigbuild --target aarch64-...` — **wymaga `rust-std` dla aarch64, zablokowane na tym serwerze bez administratora** |
| Program Rust ma działać na musl zamiast glibc | `cargo-zigbuild --target ...-musl` — **jw., zablokowane** |
| Program C/C++ (nie Rust) na dowolny cel obsługiwany przez zig | `zig cc`/`zig c++` bezpośrednio (skill `zig`), bez żadnej wtyczki Cargo |

## Nowe cele Rusta (stan 02.10.2026)

Zainstalowane cele: `x86_64-unknown-linux-gnu`, `x86_64-pc-windows-msvc`. `RUSTUP_HOME`
(`/danaco-nexus/danaco-programs/kod/rust/rustup`, root 755) zmienia tylko właściciel serwera — kolejny cel
(`aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`) dodaje on (`sudo rustup target add …` z
ustawionym `RUSTUP_HOME`). Prywatna kopia toolchaina na koncie jest niepożądana (setki MB na konto).
