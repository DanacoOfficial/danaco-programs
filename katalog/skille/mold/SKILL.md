---
name: mold
description: "mold 2.42.1 to wielowątkowy linker ELF zgodny z GNU ld dla C, C++ i Rust, który skraca linkowanie dużych projektów. Sięgaj po ten skill przy zleceniach: przyspiesz linkowanie, długa budowa C++ lub Rusta, włącz mold w CMake, Makefile albo cargo, sprawdź czym zlinkowano binarkę, porównaj linkery ld, lld i mold, zapisz mapę symboli. GCC wymaga -fuse-ld=mold albo uruchomienia całej budowy przez mold -run, bo samo mold w PATH niczego nie zmienia. Mold domyślnie bierze wszystkie rdzenie, więc na serwerze współdzielonym ustaw --thread-count, a przy małych projektach najpierw zmierz, bo zysku może nie być. Cele Windows i macOS oraz przyspieszenie samej kompilacji (ccache) to inne programy."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0788
  program: mold
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.42.1"
---

# mold — szybki linker dla C, C++ i Rusta

mold zastępuje GNU ld na etapie linkowania: łączy pliki obiektowe w binarkę ELF, wykorzystując wiele wątków. W dużych
projektach (C++ z debug info, Rust z wieloma zależnościami, wiele binarek testowych) skraca sekundy i minuty
powtarzanego linkowania. Nie przyspiesza kompilacji (to ccache) i nie linkuje plików dla Windows ani macOS.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `mold` → `/danaco-nexus/danaco-programs/bin/mold`, wersja 2.42.1, zgodny z GNU ld |
| alias | `ld.mold` w tym samym katalogu |
| włączenie w gcc | `-fuse-ld=mold` (samo `mold` w PATH niczego nie zmienia) |
| podmiana ld dla całego polecenia | `mold -run POLECENIE…` — w jego obrębie `ld` to mold |
| wątki | domyślnie wszystkie rdzenie; ogranicz `-Wl,--thread-count=N` |
| dowód użycia | `readelf -p .comment binarka` zawiera wiersz `mold 2.42.1` |
| cele | tylko ELF (Linux) |

## Zasady pracy

1. **Najpierw zmierz.** W małym projekcie (około 800 obiektów, 0,4 MB) próba dała ld 0,05 s, lld 0,04 s i mold 0,29 s —
   mold zaczyna się opłacać, gdy samo linkowanie trwa sekundy. Skrypt `porownaj-linkery.sh` robi pomiar na
   syntetycznym projekcie, a na własnym zmierz ostatni krok budowy.
2. **Ogranicz wątki na serwerze współdzielonym:** `-Wl,--thread-count=4` (limit pracy agentów to najwyżej 8 wątków).
3. **Włączaj linker tam, gdzie jest wywołanie gcc lub g++:** flaga `-fuse-ld=mold` w `LDFLAGS`, `CMAKE_EXE_LINKER_FLAGS`
   albo `RUSTFLAGS`; dla cudzej budowy bez dostępu do flag użyj `mold -run make`.
4. **Sprawdź efekt `readelf -p .comment`** — brak wiersza `mold` oznacza, że linkował inny linker.
5. **Nie używaj przy budowie krzyżowej** na Windows lub macOS (cargo-xwin, zig) — tam zostaje linker celu.
6. **Po zmianie linkera uruchom testy.** Różnice w kolejności inicjalizacji obiektów globalnych C++ potrafią
   ujawnić ukryty błąd w kodzie.

## Procedura

1. Zmierz bieżące linkowanie (czas ostatniego kroku budowy).
2. Dodaj `-fuse-ld=mold` oraz `-Wl,--thread-count=4` w jednym miejscu konfiguracji budowy (`references/integracja.md`).
3. Zbuduj od zera i porównaj czas linkowania; potwierdź `readelf -p .comment`.
4. Uruchom testy; zapisz w raporcie czasy przed i po.

## Przepisy

### Przepis 1: wersja i opcje

```bash przepis
mold --version > wersja.txt
mold --help > pomoc.txt 2>&1
cut -c1-11 wersja.txt
for o in --thread-count --Map --run --stats; do grep -q -e "$o" pomoc.txt && echo "opcja $o"; done
# oczekiwane: mold 2.42.1
# oczekiwane: opcja --thread-count
# oczekiwane: opcja --run
```

### Przepis 2: linkowanie przez mold i dowód w nagłówku binarki

```bash przepis
printf '#include <stdio.h>\nint main(void) { puts("mold dziala"); return 0; }\n' > a.c
gcc -fuse-ld=mold a.c -o a_mold
gcc a.c -o a_domyslny
./a_mold
echo "mold w a_mold: $(readelf -p .comment a_mold | grep -c mold)"
echo "mold w a_domyslny: $(readelf -p .comment a_domyslny | grep -c mold || true)"
# oczekiwane: mold dziala
# oczekiwane: mold w a_mold: 1
# oczekiwane: mold w a_domyslny: 0
```

### Przepis 3: ograniczenie liczby wątków i mapa symboli

```bash przepis
printf '#include <stdio.h>\nint main(void) { puts("mapa"); return 0; }\n' > a.c
gcc -fuse-ld=mold -Wl,--thread-count=2 -Wl,--Map=a.map a.c -o a
./a
grep -m1 -o 'EHDR' a.map
grep -m1 -o 'Symbol' a.map
# oczekiwane: mapa
# oczekiwane: EHDR
# oczekiwane: Symbol
```

### Przepis 4: podmiana ld dla całego polecenia

```bash przepis
mold -run sh -c 'ld --version' > ld.txt
head -n 1 ld.txt | cut -c1-8
command -v ld.mold | grep -c ld.mold
# oczekiwane: mold 2.4
# oczekiwane: 1
```

### Przepis 5: Rust przez mold

```bash przepis
printf 'fn main() { println!("rust przez mold"); }\n' > h.rs
rustc --edition 2024 -C linker=cc -C link-arg=-fuse-ld=mold -o h_mold h.rs
rustc --edition 2024 -o h_domyslny h.rs
./h_mold
echo "mold w h_mold: $(readelf -p .comment h_mold | grep -c mold)"
echo "mold w h_domyslny: $(readelf -p .comment h_domyslny | grep -c mold || true)"
# oczekiwane: rust przez mold
# oczekiwane: mold w h_mold: 1
# oczekiwane: mold w h_domyslny: 0
```

### Przepis 6: pomiar linkowania na syntetycznym projekcie

```bash przepis
bash "$SKILL_DIR/scripts/porownaj-linkery.sh" 200 > pomiar.txt
head -n 1 pomiar.txt
grep -c '^linker mold' pomiar.txt
# oczekiwane: plików: 201, obiektów: 201
# oczekiwane: 1
```

### Przepis 7: błędne użycie skryptu

```bash przepis
bash "$SKILL_DIR/scripts/porownaj-linkery.sh" abc > /dev/null 2> blad.txt || echo "kod=$?"
cat blad.txt
# oczekiwane: kod=2
# oczekiwane: podaj dodatnią liczbę plików
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| binarka zlinkowana domyślnym ld | brak `-fuse-ld=mold` | dodaj flagę albo `mold -run` |
| `cannot find 'ld'` przy innym linkerze | gold nie jest zainstalowany | `-fuse-ld=mold` albo `lld` |
| link wolniejszy niż ld | mały projekt, koszt startu wątków | zmierz; zostaw domyślny linker |
| zajęte wszystkie rdzenie | mold domyślnie używa wszystkich | `-Wl,--thread-count=4` |
| build Windows lub macOS się nie zlinkował | mold obsługuje tylko ELF | linker celu (lld, link.exe) |
| inna kolejność inicjalizacji globali | różnice między linkerami | napraw zależność w kodzie, uruchom testy |
| cargo ignoruje linker | brak `-C link-arg=-fuse-ld=mold` w `RUSTFLAGS` albo `.cargo/config.toml` | dodaj w jednym miejscu |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/integracja.md](references/integracja.md) | gdy włączasz mold w CMake, Make, Meson albo cargo i diagnozujesz, który linker zadziałał |
| [scripts/porownaj-linkery.sh](scripts/porownaj-linkery.sh) | gdy chcesz zmierzyć linkowanie ld, mold i lld na syntetycznym projekcie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mold` · danaco-id-0788 · plik `SKILL.md`
