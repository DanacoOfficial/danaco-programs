---
name: pre-commit
description: "Menedżer haków git z pliku .pre-commit-config.yaml (framework pre-commit): formatery i lintery przed commitem, przy komunikacie commitu albo przed push, każdy hak we własnym środowisku instalowanym z repozytorium haków (wersja przypięta w rev, cache konta) albo z narzędziami serwera (language: system, pygrep); przebieg na całym repozytorium (run --all-files), pomijanie haków (SKIP), aktualizacja wersji (autoupdate). Używaj zawsze, gdy projekt ma .pre-commit-config.yaml, gdy pada „uruchom pre-commit”, „zaktualizuj haki pre-commit”, „dlaczego hak pre-commit nie działa”, także w repozytoriach klientów z ekosystemu Pythona. Nowe projekty Danaco dostają lefthook, zadania ręczne just, kontrolę testów danaco-quality-check."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/pre-commit); haki z repozytoriów wymagają sieci przy pierwszej instalacji, language: system działa offline; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0821
  program: pre-commit
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "4.6.2"
---

# pre-commit

`pre-commit install` zapisuje hak w `.git/hooks/`, który przy commicie woła `pre-commit run` na
plikach z indeksu. Dla haka z zewnętrznego repozytorium (`repo: https://…`, `rev: v1.2.3`) program
klonuje je i buduje środowisko (Python, Node, Go…) w swoim cache — wersje narzędzi są takie same u
wszystkich. Haki `repo: local` z `language: system` używają poleceń z `PATH` serwera, bez instalacji.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| wersja | pre-commit 4.6.2 |
| cache | `$XDG_CACHE_HOME/pre-commit` w pamięci konta; inny: `PRE_COMMIT_HOME` |
| sieć | potrzebna przy pierwszej instalacji haka z repozytorium; `language: system` i `pygrep` — offline |
| tożsamość gita | `git -c user.name=… -c user.email=…` (`~/.gitconfig` nie powstanie) |

Kiedy co innego: nowy projekt Danaco — `lefthook` (wzorzec w `zasoby/wzorce`, bez instalowania
środowisk); zadania uruchamiane ręcznie — `just`; testy i pełna kontrola przed scaleniem — `danaco-quality-check`.

## Przepisy

Przepisy używają haków lokalnych, więc działają bez sieci.

### Hak blokuje commit, SKIP go pomija

```bash przepis
export PRE_COMMIT_HOME="$PWD/cache"
git init -q r && cd r
printf 'repos:\n  - repo: local\n    hooks:\n      - id: bez-breakpoint\n        name: bez breakpoint\n        entry: "breakpoint\\\\("\n        language: pygrep\n        types: [python]\n' > .pre-commit-config.yaml
pre-commit install >/dev/null
echo 'x = breakpoint()' > a.py && git add -A
git -c user.name=A -c user.email=a@example.com commit -qm test > wynik.log 2>&1 || echo "commit zatrzymany kod=$?"
grep -o 'a.py:1:x = breakpoint()' wynik.log
SKIP=bez-breakpoint git -c user.name=A -c user.email=a@example.com commit -qm wyjatek >/dev/null 2>&1 && git log --oneline | grep -c wyjatek
# oczekiwane: commit zatrzymany kod=1
# oczekiwane: a.py:1:x = breakpoint()
# oczekiwane: 1
```

`pygrep` to hak-wyrażenie regularne bez żadnego środowiska — dobry do zakazanych wzorców
(`breakpoint(`, `console.log`, klucze w kodzie). `SKIP=id` pomija wskazane haki — tylko wyjątkowo
i z adnotacją w raporcie.

### Narzędzie serwera i przebieg na całym repozytorium

```bash przepis
export PRE_COMMIT_HOME="$PWD/cache"
git init -q r && cd r
cat > .pre-commit-config.yaml <<'EOF'
repos:
  - repo: local
    hooks:
      - id: koniec-wiersza
        name: koniec wiersza
        entry: python3 dopisz.py
        language: system
        files: '\.txt$'
EOF
printf 'import sys\nfor p in sys.argv[1:]:\n    if not open(p).read().endswith("\\n"):\n        open(p, "a").write("\\n")\n' > dopisz.py
printf 'bez nowej linii' > a.txt && printf 'ok' > b.md && git add -A
pre-commit run --all-files > wynik.log 2>&1 || echo "poprawiono pliki kod=$?"
grep -o 'files were modified by this hook' wynik.log || cat wynik.log
tail -c 1 a.txt | od -An -c | tr -d ' '
tail -c 1 b.md
pre-commit run --all-files 2>&1 | grep -o 'Passed'
# oczekiwane: poprawiono pliki kod=1
# oczekiwane: files were modified by this hook
# oczekiwane: \n
# oczekiwane: Passed
```

Hak, który zmienia pliki, kończy przebieg kodem 1 („files were modified”) — zmiany trzeba
przejrzeć i dodać do indeksu, a drugi przebieg przechodzi. `files` (regex) i `types` wybierają
pliki; `run` bez `--all-files` sprawdza tylko pliki z indeksu.

### Kontrola konfiguracji i sprzątanie cache

```bash przepis
export PRE_COMMIT_HOME="$PWD/cache"
git init -q r && cd r
printf 'repos:\n  - repo: local\n    hooks:\n      - id: echo\n        name: echo\n        entry: "true"\n        language: system\n' > .pre-commit-config.yaml
pre-commit validate-config && echo "konfiguracja poprawna"
printf 'repos:\n  - repo: local\n    hooks:\n      - id: zly\n' > zly.yaml
pre-commit validate-config zly.yaml >/dev/null 2>&1 || echo "zla konfiguracja kod=$?"
pre-commit clean 2>&1 | grep -o 'Cleaned'
# oczekiwane: konfiguracja poprawna
# oczekiwane: zla konfiguracja kod=1
# oczekiwane: Cleaned
```

## Haki z repozytoriów

```yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v5.0.0
    hooks:
      - id: trailing-whitespace
      - id: check-yaml
```

Pierwsze uruchomienie klonuje repozytorium i buduje środowisko (sekundy, kilka MB w cache).
`pre-commit autoupdate` podnosi `rev` do najnowszych tagów (`--freeze` — skróty commitów); po
aktualizacji uruchom `run --all-files`, bo nowa wersja formatera potrafi zmienić całe
repozytorium. W CI ustaw `PRE_COMMIT_HOME` na katalog zachowywany między przebiegami.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| commit przechodzi mimo konfiguracji | brak `pre-commit install` w tym klonie | `pre-commit install` |
| nowy plik nie jest sprawdzany | poza indeksem | `git add` albo `run --all-files` |
| pierwsze uruchomienie wisi albo pada | pobieranie repozytorium haka bez sieci | `language: system` / `pygrep` albo sieć |
| `files were modified by this hook`, kod 1 | hak naprawił pliki | przejrzyj, `git add`, ponów commit |
| zniknął hak lefthook | `pre-commit install` nadpisał `.git/hooks/pre-commit` | jeden menedżer haków na repozytorium |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pre-commit` · danaco-id-0821 · plik `SKILL.md`
