---
skill: watchmedo
danaco-id: danaco-id-0914
program: watchmedo
plik: references/polecenia-i-restart-procesu.md
temat: "Polecenia watchmedo: shell-command, auto-restart, log, tricks-generate-yaml, kiedy watchexec, środowisko manim, łączenie z budową projektu"
---

# Polecenia watchmedo i restart procesu

**Kiedy czytać ten plik.** Sięgnij po niego, gdy wybierasz między `shell-command`, `auto-restart` i `log`, gdy chcesz restartować skrypt po zmianie plików albo zastanawiasz się, czy nie lepiej użyć `watchexec`. Fakty z rejestru (watchdog 6.0, zweryfikowano 2026-10-01) i prób z 28.09.2026.

## Podpolecenia

| Podpolecenie | Do czego |
|---|---|
| `shell-command` | uruchamia polecenie powłoki przy zdarzeniu pasującym do wzorca |
| `auto-restart` | uruchamia proces i restartuje go po zmianie plików |
| `log` | tylko wypisuje zdarzenia, bez uruchamiania niczego |
| `tricks-generate-yaml` | generuje plik YAML z konfiguracją gotowych handlerów zdarzeń |

## `shell-command`

```
watchmedo shell-command -p "*.txt" -c "echo ZDARZENIE ${watch_event_type}" katalog
watchmedo shell-command --patterns="*.scss" --command='sass styl.scss styl.css' .
```

- `-p`, `--patterns` zawęża pliki, `-c`, `--command` podaje polecenie powłoki.
- Wewnątrz polecenia dostępne są `${watch_src_path}` i `${watch_event_type}`.
- Ostatni argument to katalog do obserwowania.
- Jako lekki obserwator kompilacji `shell-command` zastępuje pełny bundler w prostych projektach; pamiętaj o wielokrotnym wyzwalaniu przy kosztownych poleceniach.

## `auto-restart`

```
watchmedo auto-restart -d src -p '*.py' -R -- python serwer.py
```

- `-d` wskazuje katalog, `-p` wzorzec plików, `-R` włącza rekurencję.
- Po dwóch myślnikach podaje się polecenie, które ma być uruchomione i restartowane.
- Środowisko `watchmedo` pochodzi z `manim`, więc w `auto-restart -- python` wskaż interpreter projektu, a nie domyślny z `PATH`.

## `log`

```
watchmedo log -v --patterns="*.txt" katalog
```

Wypisuje zdarzenia (utworzenie, zmiana, usunięcie, przeniesienie) na standardowe wyjście. Dobry pierwszy krok, gdy nie wiadomo, jakie zdarzenia generuje system plików.

## `tricks-generate-yaml`

```
watchmedo tricks-generate-yaml --help
```

- Generuje plik konfiguracyjny YAML dla predefiniowanych handlerów zdarzeń zamiast budowania długiego polecenia `shell-command` za każdym razem.
- Przydatne przy powtarzalnych, złożonych konfiguracjach (wiele wzorców, wiele akcji).
- Konfiguracja YAML jest czytelniejsza do przechowania w repozytorium projektu.

## Kiedy `watchexec` zamiast `watchmedo`

| Potrzeba | Narzędzie |
|---|---|
| prosty restart lub testy po zmianie plików | `watchexec` (szybszy, rozumie `.gitignore`) |
| niezależność od Pythona | `watchexec` |
| zdarzenia z podziałem na typy, YAML tricks | `watchmedo` |
| ciągły nasłuch w projekcie klienta | narzędzia projektu (`nodemon`, `vite`) |

## Środowisko

- Polecenie `watchmedo` pochodzi z pakietu `watchdog` w środowisku wideo i `manim` (zależność `manim`), a nie jest celowo zainstalowanym narzędziem.
- Może zniknąć przy przebudowie tego środowiska.
- Ścieżka programu: `/danaco-nexus/danaco-programs/video/manim/srodowisko/bin/watchmedo`.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `auto-restart` używa złego Pythona | domyślny interpreter z `PATH` | wskaż interpreter projektu |
| polecenie uruchamia się wielokrotnie | wiele zdarzeń na zapis | `--drop`, filtr po typie zdarzenia |
| brak zdarzeń z podkatalogów | brak `-R` | dodaj `-R` |
| proces nie kończy się | brak `timeout` | `timeout SEKUNDY watchmedo …` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `watchmedo` · danaco-id-0914 · plik `references/polecenia-i-restart-procesu.md`
