---
name: just
description: "Uruchamia nazwane zadania projektu z pliku justfile: parametry z wartościami domyślnymi i zmienną liczbą argumentów, zależności między zadaniami, zmienne i polecenia w odwrotnych apostrofach, wczytywanie .env, bezpieczna powłoka (set shell z -euo pipefail), zadania z shebangiem, potwierdzenie zadań niszczących, lista zadań z opisami jako dokumentacja (just --list), podgląd bez wykonania (--dry-run). Używaj zawsze, gdy pada „zrób zadania projektu”, „skróty do testów, budowy i wydania”, „justfile albo Makefile do poleceń”, „jakie zadania ma ten projekt”, także gdy repozytorium ma justfile. Budowa przyrostowa według czasów plików to make, haki git lefthook i pre-commit, dziennik zmian git-cliff."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/just, pakiet systemowy), offline; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0762
  program: just
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.45.0"
---

# just

Wykonuje „przepisy” (zadania) z pliku `justfile` w katalogu bieżącym albo nadrzędnym. W
przeciwieństwie do `make` nie śledzi czasów plików — każde zadanie wykonuje się zawsze, a składnia
nie ma pułapek tabulatorów i zmiennych automatycznych. `just --list` z komentarzami nad zadaniami
jest dokumentacją projektu dla człowieka i agenta.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| wersja | just 1.45.0 (pakiet systemowy) |
| powłoka | domyślnie `sh -cu`; ustaw `set shell := ["bash", "-euo", "pipefail", "-c"]` |
| bez nazwy zadania | wykonuje **pierwsze** zadanie w pliku — dawaj tam `default: @just --list` |

Kiedy co innego: budowa przyrostowa według zależności plików — `make`; haki git — `lefthook`,
`pre-commit`; CHANGELOG i numer wersji — `git-cliff`; wersje narzędzi projektu — `mise`;
uruchamianie przy zmianie plików — `watchexec -- just test`.

## Przepisy

Wzorzec `assets/justfile`: bezpieczna powłoka, `.env`, zmienna z gita, zadania z parametrami,
zależności i `[confirm]`.

### Lista zadań, parametry i zależności

```bash przepis
git init -q . && cp "$SKILL_DIR/assets/justfile" justfile
just --list
just buduj
just buduj prod
just buduj tryb=prod
just test -k szybkie
# oczekiwane: buduj tryb="dev" # budowa z parametrem domyślnym
# oczekiwane: buduje tryb=dev
# oczekiwane: buduje tryb=prod
# oczekiwane: buduje tryb=tryb=prod
# oczekiwane: testy -k szybkie
```

Parametry podaje się pozycyjnie (`just buduj prod`): zapis `tryb=prod` trafia do parametru jako
cała wartość (`tryb=tryb=prod`). `nazwa=wartość` przed nazwą zadania nadpisuje tylko zmienne
globalne justfile (`just wersja=1.0 wydanie`). `*args` przyjmuje dowolną liczbę argumentów.
Polecenia są wypisywane na stderr przed wykonaniem — `@` na początku wiersza to wyłącza.

### Zależności, podgląd i błąd w zadaniu

```bash przepis
git init -q . && cp "$SKILL_DIR/assets/justfile" justfile
just wydanie 2>&1 | grep -v '^echo'
just --dry-run wydanie 2>&1 | grep -c echo
printf 'zepsute:\n    echo przed\n    false\n    echo po\n' >> justfile
just zepsute 2>&1 | grep -E '^(przed|po)$|failed' || echo "kod=${PIPESTATUS[0]}"
# oczekiwane: testy
# oczekiwane: buduje tryb=prod
# oczekiwane: wydanie
# oczekiwane: 3
# oczekiwane: przed
# oczekiwane: error: Recipe `zepsute` failed on line
```

Zależności (`wydanie: test (buduj "prod")`) wykonują się najpierw. Pierwszy błędny wiersz
przerywa zadanie z kodem 1 — `po` się nie wypisało. `--dry-run` pokazuje polecenia bez
wykonania.

### Potwierdzenie i zadanie z shebangiem

```bash przepis
git init -q . && cp "$SKILL_DIR/assets/justfile" justfile
just usun </dev/null 2>&1 | grep -o 'was not confirmed' || true
just --yes usun
printf '\n# wiele wierszy w jednej powłoce\nkatalog:\n    #!/usr/bin/env bash\n    set -euo pipefail\n    mkdir -p tmp && cd tmp\n    pwd | grep -o "tmp$"\n' >> justfile
just katalog
# oczekiwane: was not confirmed
# oczekiwane: usunieto
# oczekiwane: tmp
```

Każdy wiersz zwykłego przepisu działa w osobnej powłoce, więc `cd` nie przechodzi do następnego
wiersza; przepis z shebangiem wykonuje się jako jeden skrypt. `[confirm]` dla agenta oznacza, że
zadanie wymaga zgody właściciela — nie dodawaj `--yes` z własnej inicjatywy.

## Zasady dobrego justfile

- Komentarz nad każdym zadaniem (pojawia się w `--list`), nazwy czasownikowe, krótkie zadania.
- `set shell := ["bash", "-euo", "pipefail", "-c"]` — bez tego błąd w potoku przechodzi niezauważony.
- Sekrety tylko przez `.env` (w `.gitignore`) i `set dotenv-load`, nigdy w justfile.
- Narzędzia z `PATH`, bez ścieżek bezwzględnych; dłuższa logika do `scripts/` projektu.
- Zadania niszczące i wydania oznacz `[confirm]`; wypychanie tagów i publikacja tylko na zlecenie.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| uruchomiło się nie to zadanie | bez nazwy wykonuje pierwsze w pliku | `default: @just --list` na początku |
| `cd` nie działa w kolejnym wierszu | osobna powłoka na wiersz | przepis z shebangiem |
| błąd w potoku nie przerywa zadania | domyślne `sh -cu` | `set shell` z `pipefail` |
| `Recipe … was not confirmed`, kod 1 | `[confirm]` bez potwierdzenia | zgoda właściciela, potem `--yes` |
| mieszane wcięcia, błąd składni | spacje i tabulatory w jednym przepisie | jednolite wcięcie |

## Pliki paczki

- `assets/justfile` — skopiuj jako `justfile` nowego projektu: bezpieczna powłoka, `.env`, lista
  zadań, parametry, zależności, `[confirm]`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `just` · danaco-id-0762 · plik `SKILL.md`
