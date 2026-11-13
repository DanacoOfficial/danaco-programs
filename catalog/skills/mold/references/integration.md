---
skill: mold
danaco-id: danaco-id-0788
program: mold
plik: references/integration.md
temat: "Włączanie mold w gcc, CMake, Make, Meson i cargo; opcje, diagnoza użytego linkera"
---

# Integracja mold z systemami budowy

## Kiedy czytać ten plik

Czytaj go, gdy chcesz włączyć mold w istniejącej budowie, nie wiesz, który linker faktycznie zadziałał, albo potrzebujesz opcji spoza podstawowych.

## Spis treści

1. gcc i g++
2. Make
3. CMake
4. Meson
5. Rust i cargo
6. Opcje mold
7. Diagnoza

## 1. gcc i g++

`gcc -fuse-ld=mold obiekty.o -o program` (gcc 12 i nowsze). Opcje linkera przekazujesz przez `-Wl,`:
`-Wl,--thread-count=4`, `-Wl,--Map=program.map`. Dla programu zbudowanego z kilku kroków wystarczy dopisać
flagę do zmiennej, którą budowa przekazuje przy linkowaniu (`LDFLAGS`).

## 2. Make

Gdy nie możesz zmienić Makefile: `mold -run make`. W obrębie polecenia `ld` w `PATH` to mold, więc każde linkowanie
przez gcc go użyje. Gdy możesz zmienić: `LDFLAGS += -fuse-ld=mold -Wl,--thread-count=4`.

## 3. CMake

Zmienne `CMAKE_EXE_LINKER_FLAGS`, `CMAKE_SHARED_LINKER_FLAGS` i `CMAKE_MODULE_LINKER_FLAGS` z wartością
`-fuse-ld=mold` działają we wszystkich wersjach. Nowsze wersje CMake (3.29 i nowsze) mają wygodniejszy wybór linkera
zmienną `CMAKE_LINKER_TYPE=MOLD` — szczegóły generatora i uruchamiania opisuje skill programu `cmake`. Po
zmianie linkera zbuduj od zera: stare artefakty nie dowodzą niczego.

## 4. Meson

`meson setup build -Dc_link_args=-fuse-ld=mold -Dcpp_link_args=-fuse-ld=mold`, albo zmienna środowiska `CC_LD=mold`
i `CXX_LD=mold` ustawiona przy `meson setup`.

## 5. Rust i cargo

- Pojedynczy plik: `rustc --edition 2024 -C linker=cc -C link-arg=-fuse-ld=mold -o program plik.rs`.
- cargo, jednorazowo: `RUSTFLAGS="-C link-arg=-fuse-ld=mold" cargo build` albo `mold -run cargo build`.
- cargo, trwale: w `.cargo/config.toml` projektu sekcja `[target.x86_64-unknown-linux-gnu]` z
  `rustflags = ["-C", "link-arg=-fuse-ld=mold"]`.
- Zmiana `RUSTFLAGS` unieważnia pamięć podręczną cargo — pierwsza budowa po zmianie kompiluje wszystko.
- Cele Windows (cargo-xwin) i buildy zig nie używają mold.

## 6. Opcje mold

| Opcja | Znaczenie |
|---|---|
| `--thread-count=N` (`--threads=N`) | liczba wątków; `--no-threads` wyłącza wielowątkowość |
| `--Map PLIK` | mapa symboli i sekcji do pliku; `-M` wypisuje na stdout |
| `--stats` | statystyki wejścia (liczba obiektów, symboli, sekcji) |
| `--dependency-file=PLIK` | reguły zależności w formacie Make |
| `--run POLECENIE…` | uruchom polecenie, w którym `ld` to mold |
| `--warn-common` | ostrzeżenia o symbolach wspólnych |
| `-z initfirst` i inne `-z …` | jak w GNU ld |

## 7. Diagnoza

- `readelf -p .comment binarka` — wiersz `mold 2.42.1` potwierdza użycie; jego brak oznacza inny linker.
- `gcc -v -fuse-ld=mold … 2>&1 | grep collect2` pokazuje wywołanie linkera.
- Czas samego linkowania: ostatni krok budowy z `time` albo `ninja -d stats`; porównaj ze skryptem
  `porownaj-linkery.sh`, żeby wiedzieć, czy zmiana jest opłacalna.
- Błędy `undefined reference` są takie same jak w GNU ld; nowe objawy po zmianie linkera zgłaszaj jako różnice
  kolejności inicjalizacji lub brakujące zależności w kodzie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mold` · danaco-id-0788 · plik `references/integration.md`
