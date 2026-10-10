---
name: zls
description: "ZLS 0.16 to serwer języka Zig (LSP przez stdio): definicja, odwołania, hover z komentarzem ///, uzupełnianie, zmiana nazwy, formatowanie jak zig fmt i diagnostyka — składnia i nieużywane zmienne zawsze, błędy typów po włączeniu enable_build_on_save. Paczka ma klienta wsadowego, więc działa bez edytora. Używaj zawsze, gdy w kodzie Zig trzeba znaleźć definicję lub wszystkie użycia funkcji, pokazać typ, zebrać błędy w wielu plikach jako listę, podejrzeć zmianę nazwy symbolu, albo gdy pada „gdzie to jest zdefiniowane”, „kto wywołuje”, „błędy w plikach .zig”. Kompilacja, testy i formatowanie plików to zig."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0923
  program: zls
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.16.0"
---

# zls

Serwer języka nie ma interfejsu poleceń poza `--version` i `env`; mówi się do niego protokołem LSP.
Agent bez edytora używa `scripts/lsp_zig.py`, który uruchamia zls, otwiera pliki, zadaje jedno
pytanie i wypisuje wynik w formacie `plik:wiersz:kolumna`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `zls` → `/danaco-nexus/danaco-programs/bin/zls` → `kod/zls/program/zls` |
| wersja | 0.16.0 — ta sama co `zig` 0.16.0; zls działa poprawnie tylko z kompilatorem swojej wersji |
| kompilator | wykrywany sam z PATH (`zig_exe_path` w `zls.json` tylko dla innej wersji) |
| pamięć i dziennik | `global_cache_dir` = `/danaco-nexus/danaco-cache/konta/<konto>/xdg/zls` (`zls env`) |
| konfiguracja | zls szuka `zls.json` tylko w `~/.config` i `/etc` — plik projektu podawaj `--config-path`; skrypt robi to sam |

Kiedy co innego: kompilacja, testy, `zig fmt --check` i `zig ast-check` na całym drzewie — `zig`
(szybciej niż sesja LSP); wyszukiwanie tekstu w wielu językach — `rg`; zmiana wzorca kodu
w wielu plikach — `ast-grep`.

## Przepisy

Pozycje w poleceniach skryptu są liczone od 1 (wiersz, kolumna), jak w edytorze.

### Wersja i miejsca konfiguracji

```bash przepis
zls --version
zls env | grep -E '"(version|global_cache_dir|config_file)"'
# oczekiwane: 0.16.0
# oczekiwane: "global_cache_dir"
# oczekiwane: "config_file": null
```

`config_file: null` znaczy, że zls nie znalazł żadnego `zls.json` — opcje dodatkowe są wyłączone.

### Definicja, typ i odwołania

```bash przepis
cp -r "$SKILL_DIR/assets/projekt/." . && L="$SKILL_DIR/scripts/lsp_zig.py"
python3 "$L" def src/main.zig 6 46
python3 "$L" hover src/main.zig 6 46 | head -1
python3 "$L" refs src/main.zig 6 46
# oczekiwane: src/obliczenia.zig:3:8
# oczekiwane: fn netto(brutto: f64, stawka: f64) f64
# oczekiwane: src/main.zig:6:46
```

Pozycja 6:46 to `netto` w wywołaniu `obliczenia.netto(…)`. Hover dołącza komentarz `///`
z deklaracji. Odwołania pytaj z miejsca użycia: w projekcie z `build.zig` zapytanie z deklaracji
(`src/obliczenia.zig 3 8`) zwróciło 10.10.2026 tylko samą deklarację.

### Podgląd zmiany nazwy

```bash przepis
cp -r "$SKILL_DIR/assets/projekt/." . && L="$SKILL_DIR/scripts/lsp_zig.py"
python3 "$L" rename src/main.zig 6 46 kwotaNetto
# oczekiwane: src/obliczenia.zig:3:8 → kwotaNetto
# oczekiwane: src/main.zig:6:46 → kwotaNetto
```

Skrypt tylko wypisuje edycje i niczego nie zapisuje. Zastosuj je edytorem albo `sd`, potem sprawdź
`rg 'netto\('`, czy nic nie zostało, i zbuduj projekt.

### Diagnostyka składni i nieużywanych zmiennych

```bash przepis
cp -r "$SKILL_DIR/assets/projekt/." . && L="$SKILL_DIR/scripts/lsp_zig.py"
printf 'const x = 5\n' > src/zly.zig
python3 "$L" diag src/zly.zig || echo "kod=$?"
# oczekiwane: src/zly.zig:1:11: zls: expected ';' after declaration
# oczekiwane: kod=1
```

`diag` bez argumentów otwiera wszystkie pliki `.zig` (bez `.zig-cache` i `zig-out`), czeka
`ZLS_CZEKAJ` sekund (domyślnie 4) i kończy się kodem 1, gdy jest choć jedna diagnostyka.

### Błędy typów przez enable_build_on_save

```bash przepis
# limit: 300
cp -r "$SKILL_DIR/assets/projekt/." . && L="$SKILL_DIR/scripts/lsp_zig.py"
sed -i 's|^pub fn main() void {|pub fn main() void {\n    const x: u8 = 300;\n    std.debug.print("{d}\\n", .{x});|' src/main.zig
echo '{"enable_build_on_save": true}' > zls.json
ZLS_CZEKAJ=20 python3 "$L" diag src/main.zig || true
# oczekiwane: type 'u8' cannot represent integer value '300'
```

Bez `zls.json` ten sam plik nie daje żadnej diagnostyki — zls sam widzi tylko błędy składni
i nieużywane zmienne. `enable_build_on_save` uruchamia w tle `zig build` projektu (potrzebny
`build.zig`); pierwsza analiza trwa kilka–kilkanaście sekund, stąd dłuższe `ZLS_CZEKAJ`.

## Klucze zls.json

| Klucz | Działanie |
|---|---|
| `enable_build_on_save` | diagnostyka z prawdziwej kompilacji `build.zig` (typy, brakujące pola) — do pętli „popraw i sprawdź” praktycznie obowiązkowa |
| `zig_exe_path` | inny kompilator niż `zig` z PATH; wersja musi zgadzać się z zls |
| `warn_style` | dodatkowe ostrzeżenia o konwencjach nazw |
| `enable_inlay_hints` | podpowiedzi typów w wierszu (edytor) |

Flagi programu: `--config-path`, `--log-file`, `--log-level err|warn|info|debug`,
`--enable-stderr-logs`, `--disable-lsp-logs`. W skrypcie `ZLS_LOG=plik` zapisuje dziennik
z poziomem `debug` — szukaj w nim `Loaded config` i `Build-On-Save is running`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `zls.json` w projekcie nie działa | zls szuka konfiguracji w `~/.config` i `/etc` | `--config-path zls.json` (skrypt dodaje sam) |
| brak błędów typów, choć `zig build` je zgłasza | wyłączone `enable_build_on_save` | włącz w `zls.json` |
| `refs` albo `rename` zwraca tylko deklarację | zapytanie z miejsca deklaracji | pytaj z miejsca użycia; kontrola `rg nazwa` |
| `def`/`hover` przez import zwraca pustkę | moduł z błędem kompilacji albo moduł nazwany z `build.zig` nierozwiązany | najpierw `zig build`; importy względne (`@import("plik.zig")`) działają zawsze |
| funkcja z błędem nie dostaje diagnostyki | Zig analizuje tylko używany kod | test z `std.testing.refAllDecls(@This())` i `zig build test` |
| pozycje rozjeżdżają się po edycji | pozycje liczone dla starej treści | pytaj po zapisaniu pliku, licz od 1 |
| diagnostyka niepełna | `ZLS_CZEKAJ` za krótkie dla build-on-save | `ZLS_CZEKAJ=20` |

## Pliki paczki

- `scripts/lsp_zig.py` — klient wsadowy (`diag`, `def`, `refs`, `hover`, `rename`); uruchamiaj
  z katalogu projektu przy każdym pytaniu do zls.
- `assets/projekt/build.zig`, `assets/projekt/src/main.zig`, `assets/projekt/src/obliczenia.zig` —
  mały projekt do przepisów; skopiuj go, gdy chcesz sprawdzić, czy zls działa, zanim zaczniesz
  na projekcie klienta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zls` · danaco-id-0923 · plik `SKILL.md`
