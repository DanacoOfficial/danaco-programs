---
skill: msvc-pakiet-chromium
danaco-id: danaco-id-0789
program: msvc-pakiet-chromium
plik: references/chromium.md
temat: "Budowa Chromium dla Windows z Linuksa: pakiet win_toolchain, chromium.env, ciopfs, nowa wersja SDK"
---

# Chromium dla Windows z Linuksa

## Kiedy czytać ten plik

Gdy trzeba zbudować Chromium albo jego forka dla Windows na tym serwerze, gdy hook `win_toolchain`
nie znajduje pakietu albo gdy nowa wersja Chromium wymaga innego Windows SDK.

## Jak Chromium korzysta z pakietu

Chromium buduje się kompilatorem `clang-cl`, ale nagłówki i biblioteki bierze z MSVC i Windows SDK.
Hook `win_toolchain` (`gclient runhooks`) pobiera je jako `<hash>.zip` z adresu w zmiennej
`DEPOT_TOOLS_WIN_TOOLCHAIN_BASE_URL`. `msvc-pakiet-chromium` składa ten plik lokalnie z plików
w `/danaco-nexus/danaco-programs/code/msvc/rozpakowane` (reguły jak `package_from_installed.py`
z depot_tools) i zapisuje `chromium.env` z adresem pakietu oraz zmienną `GYP_MSVS_HASH_<hash>`.

| Element | Wartość |
|---|---|
| pakiet | `/danaco-nexus/danaco-programs/code/msvc/pakiet-chromium/8c7fa958ee.zip` (1,35 GB) |
| zmienne | `/danaco-nexus/danaco-programs/code/msvc/pakiet-chromium/chromium.env` — wczytuj `.`, nie wypisuj |
| skrypt | `/danaco-nexus/danaco-programs/code/msvc/zbuduj-pakiet-chromium.py` |
| pobieranie pakietów VS | `/danaco-nexus/danaco-programs/code/msvc/msvc-wine` (`vsdownload.py --only-unpack`) |

`depot_tools` nie jest zainstalowany globalnie — pochodzi z drzewa Chromium
(`src/third_party/depot_tools`); `gclient`, `gn` i `autoninja` są w `PATH` dopiero po dodaniu tego
katalogu. Katalog pakietu należy do konta `danaco-official`, więc nowy pakiet składa to konto.

## Budowa (wzorzec)

```bash
# w katalogu nad src/: .gclient z target_os = ["linux", "win"]
gclient sync
. /danaco-nexus/danaco-programs/code/msvc/pakiet-chromium/chromium.env && gclient runhooks
gn gen out/win-x64 --args='target_os="win" target_cpu="x64" is_debug=false symbol_level=0 blink_symbol_level=0'
autoninja -C out/win-x64 chrome
```

Hook rozpakowuje pakiet na system plików ciopfs (bez rozróżniania wielkości liter — odpowiednik
nakładki VFS z `SKILL.md`). AppArmor pozwala montować ciopfs tylko w `/danaco-nexus/**/win_toolchain/vs_files/`,
więc drzewo Chromium musi leżeć w katalogu projektu pod `/danaco-nexus`. Checkout z historią to ok. 100 GB,
a pełna budowa trwa wiele godzin — uzgodnij ją z właścicielem przed startem i ogranicz równoległość
(`autoninja -j 8`), bo serwer jest współdzielony.

## Nowa wersja SDK

Gdy `build/vs_toolchain.py` w nowym Chromium wymaga innego `SDK_VERSION`:

1. Pobierz obraz ISO tej wersji Windows SDK od Microsoftu (1–2 GB; pobranie powyżej 10 GB wymaga
   zgody właściciela).
2. Rozpakuj instalatory MSI `msiextract` do `rozpakowane/sdk-<wersja>` obok obecnego.
3. Zmień `--sdk` i `--sdk-version` w nakładce `msvc-pakiet-chromium` i uruchom
   `msvc-pakiet-chromium --depot-tools <src/third_party/depot_tools>`.
4. W nowym `chromium.env` zmieni się nazwa zmiennej `GYP_MSVS_HASH_<hash>`.

`--noarm` pomija biblioteki ARM64 (mniejszy pakiet przy budowie tylko x64).

## Szybsze próby

Przed pełną budową sprawdź łańcuch na mniejszym celu: zbuduj samo `base_unittests` albo `chrome`
z wyłączonymi symbolami (`symbol_level=0`, `blink_symbol_level=0`). Gdy próba przejdzie, wiadomo,
że pakiet, zmienne i ciopfs działają, a błędy pełnej budowy dotyczą już kodu, nie środowiska.
Gotowe binarki Chrome do testów stron daje `chrome-for-testing` — własna budowa Chromium jest
potrzebna tylko dla zmienionego kodu przeglądarki.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `msvc-pakiet-chromium` · danaco-id-0789 · plik `references/chromium.md`
