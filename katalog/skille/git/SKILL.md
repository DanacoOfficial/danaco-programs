---
name: git
description: "Git 2.53 na danaco-nexus: archeologia historii (log -S i -G, blame, log --follow, bisect run), odzyskiwanie zgubionych commitów przez reflog, rebase bez terminala i range-diff, klony częściowe i sparse-checkout dużych repozytoriów, worktree do pracy na kilku gałęziach, podsumowania zmian (diff --stat, shortlog). Używaj zawsze, gdy pada „kto i kiedy zmienił tę linię”, „który commit wprowadził błąd”, „cofnij albo odzyskaj commit”, „sklonuj tylko część repozytorium”, „posprzątaj historię przed PR”, a także przy każdej pracy z lokalnym repozytorium, bo na tym serwerze katalog domowy jest zamknięty i git config --global nie działa."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/usr/bin/git, pakiet systemowy), bez okna; operacje zdalne wymagają sieci; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0712
  program: git
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.53.0"
---

# git — historia, gałęzie i duże repozytoria

Git 2.53.0 z pakietu systemowego (`/usr/bin/git`). Ten skill obejmuje pracę lokalną: czytanie
historii, szukanie regresji, bezpieczne przepisywanie i odzyskiwanie commitów, klony dużych
repozytoriów. GitHub (PR, Actions, wydania) obsługuje `gh`.

## Kiedy sięgać, a kiedy po inny program

| Zadanie | Program |
|---|---|
| kto, kiedy i dlaczego zmienił kod; który commit zepsuł | `git` (ten skill) |
| PR, przebiegi Actions, wydania, poświadczenia GitHub | `gh` |
| trwałe usunięcie pliku albo sekretu z całej historii | `git-filter-repo` |
| duże pliki binarne wersjonowane w repozytorium | `git-lfs` |
| czy repozytorium jest rozdęte (największe bloby, liczba referencji) | `git-sizer` |
| czytelny diff dla człowieka / diff według składni | `delta` / `difft` |
| konflikt scalania w kodzie strukturalnym | `mergiraf` |
| gorące punkty i pliki zmieniane razem | `code-maat` |
| dziennik zmian z Conventional Commits | `git-cliff` |

## Warunki na danaco-nexus

- **`~` jest zamknięty do zapisu**: `git config --global user.name x` kończy się „nie można zablokować
  pliku konfiguracyjnego …/.gitconfig: Brak dostępu”, kod 255. Tożsamość ustaw w repozytorium
  (`git config user.name …` zapisuje do `.git/config`), jednorazowo (`git -c user.name=… -c
  user.email=… commit`) albo zmiennymi `GIT_AUTHOR_NAME`, `GIT_AUTHOR_EMAIL`, `GIT_COMMITTER_NAME`,
  `GIT_COMMITTER_EMAIL`. Bez tożsamości commit kończy się „nie można wykryć automatycznie adresu e-mail”.
- **`GIT_EDITOR=true` jest ustawione dla wszystkich kont**: `git commit` bez `-m` dostaje pusty
  komunikat i się przerywa; podawaj `-m` albo `-F plik`. `rebase -i` steruj przez `GIT_SEQUENCE_EDITOR`.
- **Komunikaty są po polsku** (`LANG=pl_PL.UTF-8`). Gdy skrypt szuka tekstu w wyjściu, ustaw `LC_ALL=C`.
- Operacje HTTPS na prywatnych repozytoriach bez pomocnika poświadczeń wiszą na pytaniu o hasło —
  ustaw `GIT_TERMINAL_PROMPT=0`; poświadczenia GitHub daje `gh` (`-c credential.helper='!gh auth git-credential'`).
- Próby i klony robocze trzymaj w `$TMPDIR` albo w katalogu projektu. `rm` przenosi do kosza
  `/danaco-nexus/danaco-trash`, więc usunięte repozytorium próbne nadal zajmuje miejsce przez dobę.
- We wspólnym katalogu repozytorium nie przełączaj gałęzi pod inną sesją — użyj `git worktree add`.

Repozytorium do ćwiczeń tworzy `scripts/repo-probne.sh <katalog>`: 20 commitów, regresja
w commicie 13, plik przeniesiony `git mv`, tag `v0.1`, gałąź `funkcja` i gołe `zdalne.git`.

## Archeologia historii

`-S tekst` szuka commitów, które zmieniły **liczbę wystąpień** napisu (dodanie, usunięcie); `-G wzorzec`
— commitów, w których zmieniona linia pasuje do wzorca. Zmiana `enabled=false` na `enabled=true`
nie zmienia liczby wystąpień „enabled”, więc `-S` jej nie znajdzie, a `-G` tak.

```bash przepis
export GIT_AUTHOR_NAME=Ala GIT_AUTHOR_EMAIL=ala@example.com GIT_COMMITTER_NAME=Ala GIT_COMMITTER_EMAIL=ala@example.com
git init -q -b main . && printf 'enabled=false\n' > k.txt && git add k.txt && git commit -qm start
sed -i s/false/true/ k.txt && git commit -qam "wlacz funkcje"
echo "S: $(git log --format=%s -S enabled -- k.txt | tr '\n' ',')"
echo "G: $(git log --format=%s -G enabled -- k.txt | tr '\n' ',')"
# oczekiwane: S: start,
# oczekiwane: G: wlacz funkcje,start,
```

Historia pliku po zmianie nazwy wymaga `--follow`; bez niego urywa się na `git mv`. `git blame` sam
śledzi przeniesienie całego pliku (pokazuje starą ścieżkę); `-C -M` jest potrzebne dopiero dla
fragmentów kodu przeniesionych między plikami, `-w` pomija zmiany białych znaków,
`--ignore-revs-file .git-blame-ignore-revs` — commity „formatowanie całości”.

```bash przepis
bash "$SKILL_DIR/scripts/repo-probne.sh" p >/dev/null && cd p/repo
echo "z follow: $(git log --oneline --follow -- modul-b/opis.txt | wc -l)"
echo "bez follow: $(git log --oneline -- modul-b/opis.txt | wc -l)"
git blame --date=short modul-b/opis.txt
# oczekiwane: z follow: 2
# oczekiwane: bez follow: 1
# oczekiwane: modul-a/opis.txt (Ala Nowak
```

Commit z `blame` to dopiero początek — „dlaczego” mówi `git show <hash>` i opis PR.

## Który commit wprowadził błąd — bisect run

Test zwraca 0 dla dobrego commita, 1–124 i 126–127 dla złego, 125 dla „pomiń” (nie da się zbudować).
Trzymaj skrypt testu **poza** repozytorium: w starych commitach go nie ma, a brak pliku daje kod 127,
który bisect uzna za „zły”. Kończ zawsze `git bisect reset`, inaczej repozytorium zostaje
w odłączonym HEAD.

```bash przepis
bash "$SKILL_DIR/scripts/repo-probne.sh" p >/dev/null && cd p/repo
printf '#!/bin/sh\ngrep -q blad=0 stan.txt\n' > ../test.sh && chmod +x ../test.sh
git bisect start HEAD v0.1 >/dev/null
git bisect run ../test.sh >/dev/null
git log -1 --format='pierwszy zly: %s' refs/bisect/bad
git bisect reset >/dev/null 2>&1 && git status -sb | head -1
# oczekiwane: pierwszy zly: modul-b: zmiana 13
# oczekiwane: ## main
```

Liczba kroków to około log₂ zakresu (20 commitów — 4–5 uruchomień testu). Test ma być szybki,
deterministyczny i mieć własny `timeout`.

## Odzyskiwanie: reflog

Reflog zapisuje każde przesunięcie HEAD (lokalnie, domyślnie przez 90 dni). Commity „zgubione” przez
`reset --hard`, rebase albo `branch -D` odzyskasz stamtąd; zmian nigdy niezacommitowanych — nie.

```bash przepis
bash "$SKILL_DIR/scripts/repo-probne.sh" p >/dev/null && cd p/repo
przed=$(git rev-parse HEAD)
git reset -q --hard HEAD~3
git reflog -1 | cat
git reset -q --hard 'HEAD@{1}'
[ "$(git rev-parse HEAD)" = "$przed" ] && echo "odzyskano wszystkie commity"
# oczekiwane: reset: moving to HEAD~3
# oczekiwane: odzyskano wszystkie commity
```

Przed każdą operacją przepisującą historię załóż tani punkt powrotu: `git branch kopia-$(date +%H%M)`.
Rebase bez terminala, `range-diff`, `cherry-pick` i zasady publikacji przepisanej historii:
`references/historia-i-odzyskiwanie.md`.

## Duże repozytoria: klon częściowy, sparse, płytki, worktree

`--filter=blob:none` pobiera całą historię bez treści plików (bloby dociągane na żądanie, więc
`log`, `blame`, `bisect` działają, ale potrzebują dostępu do źródła); `--sparse` z `sparse-checkout set`
zostawia w drzewie tylko wskazane katalogi. `--depth 1` daje tylko bieżący stan — nie nadaje się do
`bisect`, `blame` ani `log -S` (`git fetch --unshallow` dociąga resztę). Serwer źródłowy musi mieć
`uploadpack.allowFilter` (GitHub i GitLab mają).

```bash przepis
bash "$SKILL_DIR/scripts/repo-probne.sh" p >/dev/null && cd p
git clone -q --filter=blob:none --sparse "file://$PWD/zdalne.git" czesc
git -C czesc sparse-checkout set modul-b
echo "w drzewie: $(ls czesc | tr '\n' ' ')"
echo "filtr: $(git -C czesc config remote.origin.partialclonefilter)"
git clone -q --depth 1 "file://$PWD/zdalne.git" plytki
echo "commitow w plytkim: $(git -C plytki rev-list --count HEAD)"
# oczekiwane: w drzewie: modul-b stan.txt
# oczekiwane: filtr: blob:none
# oczekiwane: commitow w plytkim: 1
```

Kilka gałęzi naraz bez przełączania (testy na starym tagu, porównanie wersji, praca kilku sesji):

```bash przepis
bash "$SKILL_DIR/scripts/repo-probne.sh" p >/dev/null && cd p/repo
git worktree add -q ../druga funkcja
echo "drzew: $(git worktree list | wc -l)"
LC_ALL=C git worktree add ../trzecia funkcja 2>&1 | tail -1 || true
git worktree remove ../druga && echo "usunieto worktree"
# oczekiwane: drzew: 2
# oczekiwane: is already used by worktree
# oczekiwane: usunieto worktree
```

## Podsumowanie zmian dla człowieka i programu

```bash przepis
bash "$SKILL_DIR/scripts/repo-probne.sh" p >/dev/null && cd p/repo
git diff --stat v0.1 HEAD | tail -1
git diff --numstat v0.1 HEAD -- stan.txt
echo "commitow od v0.1: $(git log --oneline --no-merges v0.1..HEAD | wc -l)"
git shortlog -sn v0.1..HEAD | cat
# oczekiwane: 3 files changed
# oczekiwane: 1	1	stan.txt
# oczekiwane: commitow od v0.1: 19
# oczekiwane: 19	Ala Nowak
```

`--numstat` (liczby rozdzielone tabulatorem) nadaje się do dalszej obróbki, `--stat` do odpowiedzi
dla człowieka. `git grep -n wzorzec -- '*.py'` przeszukuje tylko pliki śledzone w bieżącym stanie.

## Pułapki

- `git cherry-pick -q` i `git bisect reset -q` nie istnieją — „„-q” nie jest prawidłowym zapisem”, kod 129.
- Komunikat „Przerwano składanie z powodu pustego komunikatu zapisu” oznacza commit bez `-m` przy
  `GIT_EDITOR=true`, nie błąd repozytorium.
- `git log -- plik` kończy się na przeniesieniu — dodaj `--follow` (działa dla jednego pliku).
- Nie uruchamiaj `git gc --prune=now` ani `reflog expire` na cudzym repozytorium — kasuje jedyną
  drogę odzyskania commitów.
- Historię opublikowaną przepisuj tylko za zgodą właściciela repozytorium i wyłącznie
  `push --force-with-lease`, nigdy `--force`.

## Pliki paczki

- `scripts/repo-probne.sh` — uruchom, gdy potrzebujesz powtarzalnego repozytorium do prób (bisect,
  follow, klony częściowe, worktree); tworzy `<katalog>/repo` i `<katalog>/zdalne.git`.
- `references/historia-i-odzyskiwanie.md` — czytaj przed przepisywaniem historii (rebase bez
  terminala, squash, range-diff, cherry-pick, publikacja z `--force-with-lease`) i przy diagnozie
  typowych błędów gita na tym serwerze.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `git` · danaco-id-0712 · plik `SKILL.md`
