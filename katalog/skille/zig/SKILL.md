---
name: zig
description: "Kompilator i zestaw narzędzi języka Zig — pełny system budowy (build.zig), drop-in kompilator krzyżowy C/C++ (zig cc/c++) na dziesiątki platform bez osobnego toolchaina, testy, formatowanie, konwersja C→Zig. Sięgaj po ten skill przy ”skompiluj/przetestuj program w Zig”, ”skompiluj ten kod C na inną platformę (Windows/inne glibc/inna architektura) bez instalowania osobnego kompilatora krzyżowego”, ”sformatuj kod Zig”, ”skonwertuj nagłówek C na Zig”. To narzędzie stoi też pod spodem `cargo-xwin`/`cargo-zigbuild` (skill `cargo-kompilacja-krzyzowa`) — gdy któreś z nich zawodzi w niejasny sposób, testowanie bezpośrednio samym `zig` pomaga ustalić, czy problem leży w Cargo, czy w samym zig."
license: Zig (kompilator, biblioteka standardowa) — MIT. Zweryfikowane przez `zig version` i testy uruchomieniowe na tym serwerze, patrz sekcja 7.
---

# zig — kompilator, system budowy i uniwersalny toolchain krzyżowy

## 1. Do czego służy i kiedy sięgać

Zig to jednocześnie: (1) samodzielny język programowania niskiego poziomu (konkurent/następca C),
(2) **pełnoprawny kompilator C/C++** (`zig cc`/`zig c++`) z wbudowanym wsparciem dla dziesiątek
platform docelowych bez potrzeby instalowania osobnych toolchainów krzyżowych, (3) **system budowy**
(`build.zig`, deklaratywny w samym Zig, zamiast Makefile/CMake) z wbudowanym menedżerem pakietów
(`zig fetch`). Na serwerze Nexusa to narzędzie pełni podwójną rolę: samodzielny język do
uruchamiania/kompilowania kodu Zig, oraz **fundament** dla wyższych warstw kompilacji krzyżowej
Rust (`cargo-xwin`, `cargo-zigbuild` — skill `cargo-kompilacja-krzyzowa`), które wewnętrznie
delegują pracę linkera/sysrootu właśnie do zig.

**Mocne strony:**
- **Jeden statyczny plik binarny** dostarcza kompilator C/C++ z sysrootami dla dziesiątek platform
  (Linux różne libc/wersje, Windows, macOS, WASM, wiele architektur CPU) — potwierdzone testem:
  `zig cc -target x86_64-windows` produkuje poprawny plik PE bez żadnej dodatkowej instalacji.
  Klasyczne, ciężkie toolchainy krzyżowe (mingw, mnóstwo pakietów `gcc-*-linux-gnu`) stają się
  zbędne dla wielu prostych przypadków.
- Wbudowany framework testowy (`zig test`) bez zewnętrznej biblioteki.
- `zig fmt` — kanoniczne formatowanie kodu Zig, jeden, niekonfigurowalny styl (jak `gofmt` dla Go) —
  koniec dyskusji o stylu formatowania w zespole.
- System budowy (`build.zig`) to **zwykły kod Zig**, nie osobny język DSL (jak Makefile/CMake) —
  pełna moc języka programowania dostępna też w logice budowy projektu.

**Kiedy NIE używać i czym zastąpić:**
- Duży, istniejący projekt C/C++ z rozbudowanym, działającym systemem CMake/Meson → zig jako
  **linker/kompilator** można podłączyć punktowo (`CC=zig cc`), ale przepisywanie całego systemu
  budowy na `build.zig` rzadko się opłaca dla projektu, który już ma dojrzały CMake.
- Kompilacja krzyżowa Rust przez wysokopoziomowy interfejs Cargo → `cargo-xwin`/`cargo-zigbuild`
  (skill `cargo-kompilacja-krzyzowa`) — cieńsza integracja z ekosystemem Rust niż ręczne wywoływanie
  `zig` wprost do linkowania kodu Rust.
- Produkcyjny, dojrzały, wieloletni projekt wymagający stabilnego API języka → Zig przed wersją 1.0
  (obecnie **0.16.0** na tym serwerze) **nie gwarantuje** stabilności API między wersjami —
  świadome ryzyko dla długoterminowych projektów, akceptowalne dla narzędzi wewnętrznych/skryptów.

## 2. Uruchamianie na serwerze Nexusa

```
$ zig version
0.16.0
```

Pojedynczy plik binarny `/danaco-nexus/danaco-programs/bin/zig` (`/danaco-nexus/danaco-programs/kod/zig/...` w nowym układzie
katalogów), zero zależności zewnętrznych, praca w pełni bezokienna, wyłącznie CPU. Kompilacja
krzyżowa **nie wymaga** żadnego pobierania — sysrooty dla wspieranych platform są wbudowane w sam
plik binarny kompilatora (stąd jego duży rozmiar w porównaniu do typowych narzędzi CLI, ale zero
sieci potrzebnej w trakcie pracy).

`zig build` tworzy katalog `.zig-cache/` (cache przyrostowej kompilacji, analogiczny do `target/`
Cargo) i `zig-out/` (finalne artefakty) w katalogu projektu — oba bezpiecznie usuwalne, `zig build`
odtworzy je od nowa.

## 3. Przegląd poleceń istotnych w praktyce

| Polecenie | Znaczenie |
|---|---|
| `zig build-exe PLIK.zig` | kompiluje pojedynczy plik do samodzielnego pliku wykonywalnego |
| `zig run PLIK.zig` | kompiluje i od razu uruchamia, bez zostawiania pliku wynikowego na dysku |
| `zig build-lib PLIK.zig -femit-bin=NAZWA.a` | biblioteka statyczna (`.a`); `-dynamic` dla `.so` |
| `zig build [KROK]` | uruchamia logikę zdefiniowaną w `build.zig` bieżącego projektu (bez argumentu: krok domyślny, zwykle kompilacja) |
| `zig init` | scaffolding nowego projektu: `build.zig`, `build.zig.zon` (manifest pakietu/zależności), `src/main.zig`, `src/root.zig` |
| `zig test PLIK.zig` | uruchamia bloki `test "nazwa" { ... }` w pliku — wbudowany framework testowy |
| `zig fmt PLIK.zig` (albo katalog) | formatuje w miejscu do kanonicznego stylu; `zig fmt --check` tylko sprawdza, bez modyfikacji (kod wyjścia niezerowy przy niesformatowanym pliku) |
| `zig ast-check PLIK.zig` | szybka kontrola składniowa bez pełnej kompilacji — błyskawiczna pętla zwrotna edytora |
| `zig cc`/`zig c++` | drop-in zamiennik `gcc`/`g++`/`clang`/`clang++` z pełnym wsparciem `-target TRIPLE` |
| `zig translate-c PLIK.h` | konwersja nagłówka/źródła C na kod Zig (wynik na **stdout** — przekieruj `>` do pliku, flaga `-o` **nie istnieje** dla tego podpolecenia) |
| `zig fetch --save URL` | dodaje zależność do `build.zig.zon` bieżącego projektu (menedżer pakietów) |
| `zig ar`/`objcopy`/`objdump`/`ranlib`/`dlltool`/`lib`/`rc` | drop-in zamienniki odpowiednich narzędzi binutils/MSVC dla platformy docelowej wskazanej w `-target` |

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Testy w `zig/proby/`.

### Przepis 1 — kompilacja i uruchomienie pojedynczego pliku

```
cat > hello.zig <<'EOF'
const std = @import("std");
pub fn main() void {
    std.debug.print("Hello Danaco Zig\n", .{});
}
EOF
zig build-exe hello.zig
./hello
```
**Wynik potwierdzony testem:** `Hello Danaco Zig` — kompilacja i uruchomienie w ułamku sekundy,
bez żadnej konfiguracji projektu (pojedynczy plik wystarcza).

### Przepis 2 — zig jako drop-in kompilator C (natywnie)

```
cat > hello.c <<'EOF'
#include <stdio.h>
int main(){ printf("Hello z zig cc\n"); return 0; }
EOF
zig cc -o hello_c hello.c
./hello_c
```
**Wynik potwierdzony testem:** `Hello z zig cc` — `zig cc` kompiluje zwykły kod C bez żadnej
różnicy w codziennym użyciu względem `gcc`/`clang`, w pełni kompatybilny wiersz poleceń.

### Przepis 3 — zig cc jako kompilator krzyżowy na Windows, jedną flagą

```
zig cc -target x86_64-windows -o hello_win.exe hello.c
file hello_win.exe
```
**Wynik potwierdzony testem:** `hello_win.exe: PE32+ executable for MS Windows 6.00 (console),
x86-64, 7 sections` — ten sam plik źródłowy C, **jedna dodatkowa flaga** `-target`, zero
dodatkowej instalacji toolchaina Windows (kontrast z osobnym pakietem `mingw-w64`, skill
`windows-krzyzowo-z-linuksa`, który wymaga instalacji dedykowanego kompilatora per platforma
docelowa — zig ma to wszystko wbudowane w jeden plik).

### Przepis 4 — testy jednostkowe wbudowanym frameworkiem

```
cat > test1.zig <<'EOF'
const std = @import("std");
test "dodawanie" {
    try std.testing.expectEqual(@as(i32, 4), 2 + 2);
}
EOF
zig test test1.zig
```
**Wynik potwierdzony testem:** `1/1 test1.test.dodawanie...OK` / `All 1 tests passed.` — zero
zależności zewnętrznych (żadnego odpowiednika `pytest`/`cargo test` do doinstalowania), framework
testowy jest częścią samego kompilatora.

### Przepis 5 — kanoniczne formatowanie kodu

```
cat > brzydki.zig <<'EOF'
const std = @import("std");
pub fn main() void {
        std.debug.print("zle wciecia\n", .{});
}
EOF
zig fmt brzydki.zig
cat brzydki.zig
```
**Wynik potwierdzony testem:** wcięcie 8 spacji zmienione na kanoniczne 4 — `zig fmt` modyfikuje
plik **w miejscu** bez potrzeby żadnej konfiguracji (analogicznie do `gofmt`/`rustfmt`, jeden,
niekonfigurowalny styl całego ekosystemu).

### Przepis 6 — ast-check: błyskawiczna kontrola składni bez pełnej kompilacji

```
cat > zly.zig <<'EOF'
const std = @import("std")
pub fn main() void {
    std.debug.print("brak srednika powyzej\n", .{});
}
EOF
zig ast-check zly.zig
```
**Wynik potwierdzony testem:** `zly.zig:1:27: error: expected ';' after declaration` — dokładna
lokalizacja błędu składniowego (brakujący średnik), bez uruchamiania pełnej kompilacji/linkowania —
przydatne jako szybka bramka w edytorze/pre-commit hook dla plików `.zig`, zanim w ogóle spróbujesz
pełnego `zig build`.

### Przepis 7 — scaffolding pełnego projektu (`zig init`) i system budowy

```
mkdir projekt && cd projekt
zig init
cat build.zig.zon
zig build
zig build run
```
**Wynik potwierdzony testem:** `zig init` utworzył `build.zig` (8487 B, logika budowy gotowa do
rozbudowy), `build.zig.zon` (manifest pakietu z polami `name`/`version`/`fingerprint`/
`minimum_zig_version`/`dependencies`/`paths`, bogato skomentowany), `src/main.zig`, `src/root.zig`.
`zig build` zakończone bez błędu, `zig build run` wypisało domyślny tekst szablonu (`All your
codebase are belong to us.`) i wskazówkę `Run zig build test to run the tests.` — kompletny,
działający szkielet projektu z jednego polecenia, gotowy do dalszej rozbudowy.

### Przepis 8 — biblioteka statyczna (`.a`) do linkowania z innym projektem

```
zig build-lib hello.zig -femit-bin=libhello.a
file libhello.a
```
**Wynik potwierdzony testem:** `libhello.a: current ar archive` — poprawny format archiwum
statycznego, gotowy do linkowania z projektem C/C++ (`gcc program.c -L. -lhello`) albo z innym
projektem Zig (`zig build-exe program.zig libhello.a`).

### Przepis 9 — translate-c: konwersja nagłówka C na kod Zig (wynik na stdout)

```
cat > prosty.h <<'EOF'
int dodaj(int a, int b) {
    return a + b;
}
EOF
zig translate-c prosty.h > prosty.zig
```
**Potwierdzona pułapka testem:** `zig translate-c prosty.h -o prosty.zig` **kończy się błędem**
`error: unrecognized parameter: '-o'` — w odróżnieniu od `zig build-exe`/`build-lib` (gdzie `-o`
działałoby jako skrót), podkomenda `translate-c` **nie ma** flagi `-o`; wynik trafia zawsze na
**stdout**, przekieruj go jawnie (`>`) do pliku docelowego. **Wynik potwierdzony testem** po
poprawce (przekierowanie zamiast `-o`):
```zig
pub export fn dodaj(arg_a: c_int, arg_b: c_int) c_int {
    var a = arg_a;
    _ = &a;
    var b = arg_b;
    _ = &b;
    return a + b;
}
```
Poprawnie przetłumaczona funkcja C na idiomatyczny (choć nieco rozwlekły — jawne `_ = &zmienna;`
tłumaczy się jako obejście ostrzeżenia Zig o niemodyfikowanej zmiennej `var`) kod Zig, gotowy jako
punkt startowy do ręcznego dopracowania przy migracji istniejącego kodu C do Zig.

### Przepis 10 — bramka stylu bez modyfikacji plików (`zig fmt --check`)

```
zig fmt --check niesformatowany.zig
echo "exit przed: $?"
zig fmt niesformatowany.zig
zig fmt --check niesformatowany.zig
echo "exit po: $?"
```
**Wynik potwierdzony testem:** `exit przed: 1` (plik wypisany na wyjściu jako niesformatowany, ale
**nie zmodyfikowany**), po `zig fmt` (bez `--check`, modyfikuje w miejscu) — `exit po: 0`. Dokładnie
ten wzorzec (`--check` w CI, zwykłe `zig fmt` lokalnie/w hooku pre-commit) jest standardem w
całym ekosystemie narzędzi tej klasy (`gofmt -l`, `rustfmt --check`, `black --check`).

### Przepis 11 — zig jako zamiennik `ar` (archiwizacja obiektów)

```
zig build-obj hello.zig -femit-bin=hello.o
zig ar rcs libhello2.a hello.o
file libhello2.a
```
**Wynik potwierdzony testem:** `libhello2.a: current ar archive` — `zig ar` (drop-in zamiennik
`ar` z binutils) poprawnie zarchiwizował plik obiektowy `.o` wygenerowany osobno przez `zig
build-obj`, dokładnie tą samą składnią (`rcs`) co klasyczny `ar` — przydatne, gdy docelowa
platforma nie ma zainstalowanego `binutils`, ale ma `zig`.

### Przepis 12 — zig cc: kompilacja krzyżowa C na inną architekturę CPU (nie tylko inny OS)

```
zig cc -target aarch64-linux-gnu -O2 -o hello_arm hello.c
file hello_arm
```
**Wynik potwierdzony testem:** `hello_arm: ELF 64-bit LSB executable, ARM aarch64, ... interpreter
/lib/ld-linux-aarch64.so.1, for GNU/Linux` — kompilacja **kodu C** na architekturę ARM64 z hosta
x86_64 zadziałała bez żadnej dodatkowej instalacji, w pełnej analogii do przepisu 3 (Windows) —
potwierdza, że ograniczenie „nowa architektura wymaga dodatkowej instalacji” opisane w skillu
`cargo-kompilacja-krzyzowa` dotyczy **wyłącznie** `rust-std` (biblioteki standardowej Rust, warstwa
`rustup`), nie samego `zig`/kompilacji kodu C — `zig` ma sysrooty dla wielu architektur wbudowane
od razu, niezależnie od tego, czy zainstalowany jest jakikolwiek dodatkowy target Rusta.

## 4a. Idiomy i decyzje, które decydują o jakości (sprawdzone 01.10.2026, Zig 0.16.0)

**Zasady pisania kodu Zig:**
- **Alokator jako parametr.** Funkcja, która alokuje, przyjmuje `std.mem.Allocator` i zwraca
  `![]T`; wywołujący decyduje o strategii (arena dla krótkiego zadania, `DebugAllocator` w trybie
  debug, `std.testing.allocator` w testach).
- **`defer` / `errdefer`.** Zwolnienie zasobu zaraz po jego zdobyciu: `defer a.free(w)`. Wewnątrz
  funkcji zwracającej zasób — `errdefer a.free(wynik)`: zwolni tylko, gdy dalszy kod zwróci błąd.
- **Błędy to wartości.** `try` przekazuje błąd wyżej, `catch |err| …` obsługuje na miejscu,
  `catch unreachable` tylko tam, gdzie błąd jest logicznie niemożliwy (w ReleaseFast staje się UB).
- **Arytmetyka:** domyślne `+` sprawdza przepełnienie (Debug, ReleaseSafe); świadome zawijanie
  `+%`, nasycanie `+|`, jawna kontrola `std.math.add(u8, a, b)` zwracająca błąd.
- **Testy w tym samym pliku** (`test "…" {}`) z `std.testing.allocator` — test przy okazji sprawdza
  wycieki pamięci.

**Przepis 13 — test wykrywający wyciek pamięci.**
```zig
const std = @import("std");
fn powiel(a: std.mem.Allocator, tekst: []const u8, n: usize) ![]u8 {
    const wynik = try a.alloc(u8, tekst.len * n);
    errdefer a.free(wynik);
    for (0..n) |i| @memcpy(wynik[i * tekst.len ..][0..tekst.len], tekst);
    return wynik;
}
test "powiel zwalnia pamięć" {
    const a = std.testing.allocator;
    const w = try powiel(a, "ab", 3);
    defer a.free(w);
    try std.testing.expectEqualStrings("ababab", w);
}
test "wyciek wykryty" {
    const a = std.testing.allocator;
    const w = try powiel(a, "x", 2);          // brak free
    try std.testing.expectEqual(@as(usize, 2), w.len);
}
```
`zig test wyciek.zig` → oba testy `OK`, ale potem `[DebugAllocator] (err): memory address … leaked`
ze stosem wskazującym `wyciek.zig:4:30` (alokacja) i `wyciek.zig:19:25` (wywołanie w teście),
`1 tests leaked memory.`, **kod 1**. Wyciek oblewa test — bez valgrinda.

**Przepis 14 — tryb budowy: bezpieczeństwo kontra szybkość i rozmiar.**
Program dodający 10 do `u8 = 250` w pętli:

| `-O` | Wynik | Rozmiar | Z `-fstrip` |
|---|---|---|---|
| `Debug` | `panic: integer overflow` | 10,2 MB | — |
| `ReleaseSafe` | `panic: integer overflow` | 3,5 MB | — |
| `ReleaseFast` | `x=4` (przepełnienie niewykryte — zachowanie niezdefiniowane) | 3,7 MB | 217 KB |
| `ReleaseSmall` | `x=4` | 133 KB | 133 KB |

Decyzja: domyślnie **ReleaseSafe** dla wydań (kontrole zostają, panika zamiast cichego błędu);
`ReleaseFast` tylko dla kodu obliczeniowego po testach w trybie Safe i pomiarze zysku
(`hyperfine`); `ReleaseSmall` + `-fstrip` dla narzędzi, gdzie liczy się rozmiar.

**Przepis 15 — binarka C działająca na starym Linuksie.**
```bash
zig cc -O2 c.c -o c_gnu -lm                                 # wymaga GLIBC_2.34 (glibc hosta)
zig cc -O2 -target x86_64-linux-gnu.2.17 c.c -o c_217 -lm   # najwyższy symbol GLIBC_2.2.5
zig cc -O2 -target x86_64-linux-musl c.c -o c_musl          # statyczna, bez glibc, 1,3 MB
objdump -T c_gnu | grep -oE 'GLIBC_[0-9.]+' | sort -Vu | tail -1
```
Wszystkie trzy wypisują `sqrt=1.414`. Wybór: znany najstarszy system klienta → `-target
…-gnu.<wersja>`; nieznany system albo kontener `FROM scratch` → `musl` (statycznie).
Ten sam mechanizm wykorzystują `cargo-zigbuild` i budowy krzyżowe z innych skilli.

## 5. Jakość, wydajność, limity, typowe błędy

- **`translate-c` nie ma flagi `-o`** (przepis 9) — jedyna z podkomend testowanych w tym skillu,
  gdzie przyzwyczajenie z `build-exe`/`build-lib` (gdzie `-o`/`-femit-bin` jest naturalne) prowadzi
  do błędu; zawsze przekierowanie stdout dla tej konkretnej podkomendy.
- **Zig przed 1.0 nie gwarantuje stabilności API** między wersjami mniejszymi (0.15→0.16 potrafi
  łamać istniejący kod `build.zig`) — dla narzędzi wewnętrznych Danaco to akceptowalne ryzyko, dla
  długoterminowych projektów klienta warto to jawnie odnotować w dokumentacji projektu.
  Potwierdzona na tym serwerze wersja: **0.16.0**.
  Sprawdzaj `minimum_zig_version` w `build.zig.zon` projektów pobranych z zewnątrz — mogą wymagać
  innej wersji `zig` niż zainstalowana tutaj.
- **`.zig-cache/`/`zig-out/` bywają spore dla większych projektów** — bezpiecznie usuwalne w całości
  (`rm -rf .zig-cache zig-out`), `zig build` odtworzy je od podstaw kosztem czasu ponownej
  kompilacji.
- **Kompilacja krzyżowa przez `zig cc` działa "za darmo" tylko dla kodu C/C++** — dla **własnego**
  kodu Zig kompilowanego krzyżowo (`zig build-exe -target ...`) ograniczenia dotyczą tego, czy
  biblioteka standardowa Zig sama wspiera dany cel (w praktyce wspiera bardzo szeroki zakres, szerszy
  niż `rust-std` w standardowej dystrybucji Rust — stąd `cargo-zigbuild` w ogóle ma sens jako
  pomost dla Rusta, patrz skill `cargo-kompilacja-krzyzowa`).
- **Wydajność:** kompilacja/uruchomienie trywialnego programu — poniżej 100 ms; pełny `zig init` +
  `zig build` pierwszego, pustego projektu szablonowego — sekundy (buduje też bibliotekę standardową
  dla danego celu przy pierwszym użyciu, kolejne kompilacje tego samego celu korzystają z cache i są
  szybsze).

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **Fundament dla kompilacji krzyżowej Rust**: `cargo-xwin`/`cargo-zigbuild` (skill
  `cargo-kompilacja-krzyzowa`) używają `zig` jako linkera/dostawcy sysrootu pod spodem — gdy któreś
  z tych narzędzi zawodzi w sposób niejasny, sprawdź **najpierw** analogiczne polecenie samego
  `zig cc -target ...` na prostym pliku C — jeśli to działa, problem leży w warstwie Cargo/rustup
  (jak potwierdzony przypadek `RUSTUP_HOME` w tamtym skillu), nie w samym zig.
- **Test skompilowanej krzyżowo binarki Windows**: `zig cc -target x86_64-windows ...` → `xvfb-run
  -a wine plik.exe` (skill `windows-krzyzowo-z-linuksa`) jako szybki test uruchomieniowy bez
  prawdziwego Windows.
- **Weryfikacja wyniku bez GUI:**
  - `file plik_wynikowy` — potwierdzenie architektury/formatu (PE dla Windows, ELF dla Linux, Mach-O
    dla macOS) zgodnego z żądanym `-target`.
  - `zig build test` (jeśli projekt ma testy zdefiniowane w `build.zig`) jako bramka jakości przed
    uznaniem zmiany za gotową.
  - `zig fmt --check .` (kod wyjścia niezerowy przy niesformatowanym pliku) jako bramka stylu w
    CI/pre-commit, bez modyfikowania plików (w odróżnieniu od zwykłego `zig fmt .`).

## 7. Licencja

Zig (kompilator i biblioteka standardowa): **licencja MIT** — w pełni wolna, użycie komercyjne bez
ograniczeń. Wbudowane sysrooty/nagłówki dla platform docelowych (np. fragmenty nagłówków Windows
SDK potrzebne do `-target ...-windows`) pochodzą z odrębnych, publicznie dostępnych źródeł zgodnie
z ich własnymi licencjami (projekt Zig dba o to, by były to źródła wolne do redystrybucji w tym
charakterze) — nie ogranicza to zwykłego użycia `zig` do kompilacji własnego kodu.
