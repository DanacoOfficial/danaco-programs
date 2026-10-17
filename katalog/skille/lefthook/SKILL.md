---
name: lefthook
description: "Menedżer haków gita bez zależności od Pythona: według lefthook.yml uruchamia równolegle formatery, lintery, wykrywanie sekretów i testy przy pre-commit, commit-msg i pre-push, tylko na plikach pasujących do glob ze zmiany ({staged_files}, {push_files}), z ponownym dodaniem poprawionych plików do indeksu (stage_fixed), lokalnymi odstępstwami (lefthook-local.yml) i jednorazowym pominięciem (LEFTHOOK=0). Używaj zawsze przy zakładaniu nowego projektu (obowiązkowy krok), gdy pada „podepnij kontrolę jakości pod commit”, „git hooks”, „commit przechodzi mimo błędów lintera”, „uruchom haki na wszystkich plikach”. Projekt z .pre-commit-config.yaml obsługuje pre-commit, zadania ręczne just."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/lefthook, binarka Go), offline; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0771
  program: lefthook
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.1.14"
---

# lefthook

`lefthook install` zapisuje w `.git/hooks/` krótkie skrypty, które przy operacji gita wołają
`lefthook run <hak>`. Ten czyta `lefthook.yml` (i opcjonalny `lefthook-local.yml`), wybiera
polecenia, których `glob` pasuje do zmienionych plików, i uruchamia je (równolegle przy
`parallel: true`). Niezerowy kod któregokolwiek polecenia przerywa commit albo push.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| wersja | lefthook 2.1.14 |
| wzorzec Danaco | `/danaco-nexus/danaco-programs/zasoby/wzorce/lefthook.yml` — formatowanie Go, Pythona, web i sh, kontrola zmienionych plików, testy przy push |
| kolory | wyjście z kodami ANSI — w automacie `NO_COLOR=1` |
| tożsamość gita | `~/.gitconfig` nie powstanie — `git -c user.name=… -c user.email=…` |

Nowy projekt: skopiuj wzorzec jako `lefthook.yml`, dostosuj, `lefthook validate`, `lefthook install`,
zacommituj konfigurację.

Kiedy co innego: projekt z `.pre-commit-config.yaml` — `pre-commit`; zadania uruchamiane ręcznie —
`just`; pełna kontrola przed scaleniem — CI i `danaco-quality-check`.

## Przepisy

### Kontrola zatrzymuje commit

```bash przepis
git init -q r && cd r
printf 'pre-commit:\n  jobs:\n    - name: bez-debug\n      glob: "*.py"\n      run: "! grep -nH breakpoint {staged_files}"\n' > lefthook.yml
lefthook validate
lefthook install >/dev/null
echo 'x = breakpoint()' > a.py && git add a.py
NO_COLOR=1 git -c user.name=A -c user.email=a@example.com commit -qm test > wynik.log 2>&1 || echo "commit zatrzymany kod=$?"
grep -o 'a.py:1:x = breakpoint()' wynik.log
LEFTHOOK=0 git -c user.name=A -c user.email=a@example.com commit -qm "wyjatek" && git log --oneline | grep -c wyjatek
# oczekiwane: All good
# oczekiwane: commit zatrzymany kod=1
# oczekiwane: a.py:1:x = breakpoint()
# oczekiwane: 1
```

`LEFTHOOK=0` pomija wszystkie haki — tylko w wyjątkowej sytuacji i za zgodą; w raporcie zaznacz,
że kontrolę pominięto.

### Tylko pliki pasujące do glob i poprawki dodawane do indeksu

```bash przepis
git init -q r && cd r
printf 'pre-commit:\n  jobs:\n    - name: male-litery\n      glob: "*.txt"\n      run: "sed -i s/BLAD/blad/ {staged_files}"\n      stage_fixed: true\n' > lefthook.yml
lefthook install >/dev/null
echo 'BLAD' > a.txt && echo 'BLAD' > b.md && git add a.txt b.md
NO_COLOR=1 git -c user.name=A -c user.email=a@example.com commit -qm test >/dev/null 2>&1
git show HEAD:a.txt
git show HEAD:b.md
# oczekiwane: blad
# oczekiwane: BLAD
```

`{staged_files}` to pliki z indeksu pasujące do `glob`; `stage_fixed: true` dodaje poprawione
przez formater pliki z powrotem, więc do commitu trafia wersja po formatowaniu. Plik spoza
`glob` (`b.md`) zostaje nietknięty.

### Ręczne uruchomienie i kontrola instalacji

```bash przepis
git init -q r && cd r
printf 'pre-commit:\n  jobs:\n    - name: lista\n      run: "echo pliki: {all_files}"\n' > lefthook.yml
lefthook check-install >/dev/null 2>&1 || echo "haki niezainstalowane kod=$?"
lefthook install >/dev/null && lefthook check-install && echo "haki aktualne"
echo a > a.txt && git add a.txt
NO_COLOR=1 lefthook run pre-commit --all-files 2>&1 | grep -o 'pliki: a.txt'
# oczekiwane: haki niezainstalowane kod=1
# oczekiwane: haki aktualne
# oczekiwane: pliki: a.txt
```

`--all-files` obejmuje pliki śledzone przez git — nowy, niedodany plik nie trafi do `{all_files}`.

## Zasady konfiguracji

- Każde polecenie z `glob`, żeby uruchamiało się tylko przy zmianie właściwych plików; ciężkie
  testy na `pre-push`, nie `pre-commit`.
- Formatery z `stage_fixed: true`; lintery bez — mają zatrzymać commit.
- Ścieżki narzędzi przez `PATH` z `/danaco-nexus/danaco-programs/bin` (szablon `{sciezka}` we
  wzorcu) — haki uruchamiane z GUI albo innego konta mogą mieć okrojony `PATH`.
- Odstępstwa dewelopera w `lefthook-local.yml` (w `.gitignore`), nie w zacommitowanym pliku.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| commit przechodzi mimo błędów | haki niezainstalowane w tym klonie | `lefthook install`, `lefthook check-install` |
| polecenie się nie uruchamia | żaden zmieniony plik nie pasuje do `glob` | sprawdź `glob`, `lefthook run … --all-files` |
| poprawki formatera nie trafiły do commitu | brak `stage_fixed: true` | dodaj opcję |
| `lefthook install` nadpisał własny hak | istniejący `.git/hooks/pre-commit` | przenieś jego treść do `lefthook.yml` przed instalacją |
| `command not found` w haku | okrojony `PATH` | `PATH` w poleceniu albo szablon `{sciezka}` |
| kody kolorów w logu | domyślne kolorowanie | `NO_COLOR=1` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lefthook` · danaco-id-0771 · plik `SKILL.md`
