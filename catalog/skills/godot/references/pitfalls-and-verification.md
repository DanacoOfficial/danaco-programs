---
skill: godot
danaco-id: danaco-id-0020
program: godot
plik: references/pitfalls-and-verification.md
temat: "Pułapki Godot na serwerze i weryfikacja wyniku"
---
# Pułapki Godot na serwerze i weryfikacja wyniku

Kiedy czytać ten plik: gdy `godot` kończy się błędem, zawiesza się (kod 124 z `timeout`), wypisuje
niezrozumiały komunikat, albo przed oddaniem wyniku — żeby sprawdzić kod wyjścia, obraz i eksport.

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Identifier "Koszyk" not declared in the current scope` w świeżym projekcie | rejestr klas `class_name` jest tworzony przy imporcie | `godot --headless --path . --import` przed pierwszym uruchomieniem |
| proces nie kończy się, kod 124 z `timeout` | skrypt nie wywołuje `quit()` albo skrypt sceny głównej ma błąd składni | jawne `quit()` lub `get_tree().quit()`; `--check-only --script` przed uruchomieniem; zawsze `timeout -k 3 N` |
| zrzut ekranu zawiesza proces w `--headless` | sterownik atrapa nie produkuje klatki do przechwycenia | zrzuty tylko bez `--headless`: `xvfb-run -a godot --rendering-driver opengl3 ...` |
| zrzut 3D pod Xvfb czeka na `frame_post_draw` do limitu czasu | skrypt uruchomiony bez `project.godot`, więc renderer `forward_plus` zamiast `gl_compatibility` | uruchom w katalogu z `project.godot` (`renderer/rendering_method="gl_compatibility"`) i z `--path .` |
| `Unable to start the timer because it's not inside the scene tree` | węzeł `Timer` dodany do `root` w `_init()` skryptu `SceneTree` | użyj `create_timer(s)` albo scenę z `_ready()` |
| `This project doesn't have an export_presets.cfg file` | brak pliku presetów w katalogu głównym projektu | napisz plik ręcznie albo skopiuj `assets/export_presets.cfg` |
| `Invalid export preset name: X` | nazwa w poleceniu nie zgadza się z `name=` w presecie | użyj nazwy z listy wypisanej w komunikacie |
| `Przygotuj szablon: Podana ścieżka eksportu nie istnieje` | katalog docelowy nie istnieje | `mkdir -p` przed eksportem |
| `Couldn't find the given section "preset.0" and key "include_filter"` | preset bez kluczy `include_filter` i `exclude_filter` | dodaj oba klucze (mogą być puste) |
| plik `.pck` wielokrotnie większy niż gra | `export_filter="all_resources"` obejmuje każdy plik w katalogu projektu, także zrzuty, filmy i `extension_api.json` | trzymaj pliki robocze poza projektem albo wpisz je w `exclude_filter` |
| `--check-only` nie wykonuje sceny, a oczekiwano wykonania | opcja z `--script` tylko parsuje i kończy | do uruchomienia użyj samego `--script` |
| ostrzeżenia ALSA o braku karty dźwiękowej pod Xvfb | brak urządzenia audio na serwerze | nieszkodliwe; silnik przełącza się na sterownik atrapę; filtruj wyjście `grep` |
| komunikat `Could not set V-Sync mode` | llvmpipe nie obsługuje zmiany V-Sync | nieszkodliwe |
| wersja Web z wątkami pokazuje pustą stronę | brak nagłówków COOP i COEP na serwerze | `variant/thread_support=false` albo nagłówki po stronie serwera |
| `.exe` po eksporcie ma starą ikonę | `modify_resources=false` pomija zmianę zasobów | `rcedit` albo `llvm-rc` i `modify_resources=true` |
| scena `.tscn` nie wczytuje się, komunikat `Parse Error ... at: _parse_node_tag` | błąd składni w pliku sceny edytowanym ręcznie lub generowanym | komunikat wskazuje numer wiersza; popraw plik, uruchom ponownie |
| wynik testu raz przechodzi, raz nie | użycie `randf()` i czasu bez ustalonego ziarna | `RandomNumberGenerator` z `seed = 12345`; ten sam seed daje tę samą sekwencję |
| pliki `.uid` pojawiają się obok skryptów | import w 4.4 i nowszych nadaje stałe identyfikatory | zatwierdzaj je razem ze skryptami |

Ogólna zasada diagnozy: kod wyjścia 1 i komunikat `ERROR:` z numerem wiersza oznaczają błąd
w projekcie; kod 124 oznacza zawieszenie wykryte przez `timeout`; kod 0 bez oczekiwanego wyjścia
oznacza, że skrypt nie dotarł do wypisania wyniku (sprawdź `--quiet` i filtry `grep`).


## Weryfikacja wyniku

1. **Kod wyjścia**: 0 po jawnym `quit()`; 1 z `quit(1)` przy nieudanych testach; 124 z `timeout`
   oznacza zawieszenie.
2. **Treść wyjścia**: wypisane `print()` jako główny kanał dowodu; w testach wiersz podsumowania
   (`wynik: 0 błędów`).
3. **Brak `ERROR:` i `Parse Error:`** w wyjściu przy plikach edytowanych poza edytorem graficznym.
4. **Obraz**: zrzut sprawdzony programowo (kolor piksela, rozmiar) i obejrzany; film sprawdzony
   poleceniem `file` (liczba klatek na sekundę, kodek).
5. **Eksport**: `ls -l` pliku wynikowego, uruchomienie `--headless --quit-after 3` dla Linuksa,
   kontrola kompletu plików Web, test na platformie docelowej dla Windows.
6. **Zgodność wersji**: `godot --headless --version` i `--dump-extension-api` przed użyciem klasy
   lub metody z cudzej instrukcji; Godot 4.x nie gwarantuje zgodności projektów między wersjami
   mniejszymi.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `godot` · danaco-id-0020 · plik `references/pitfalls-and-verification.md`
