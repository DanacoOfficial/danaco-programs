---
name: git
description: "Git 2.53 na danaco-nexus: archeologia historii (log -S/-G, blame -C -M, log --follow, bisect run), bezpieczna praca z historią (reflog i odzyskiwanie, rebase bez terminala, range-diff, push --force-with-lease), duże repozytoria (partial clone + sparse-checkout, shallow, worktree), dobre commity i podsumowania zmian. Pułapki serwera: ~ zamknięty (git config --global nie działa), GIT_EDITOR=true. Sięgaj przy „kto i kiedy zmienił tę linię”, „który commit wprowadził błąd”, „cofnij/odzyskaj commit”, „sklonuj tylko część repo”, „posprzątaj historię przed PR”."
---

# git — historia, gałęzie i duże repozytoria

## 1. Kiedy git, a kiedy inne narzędzie

| Zadanie | Narzędzie |
|---|---|
| Kto/kiedy/dlaczego zmienił kod, który commit zepsuł | git (sekcje 3–4) |
| Sekrety w historii | `gitleaks git .` (skille `gitleaks`, `trufflehog`), usunięcie — `git-filter-repo` |
| Duże pliki binarne | `git-lfs` |
| Czytelny diff dla człowieka | `delta`, `difft` |
| Konflikt scalania w kodzie strukturalnym | `mergiraf` |
| GitHub: PR, Actions, wydania | `gh` |
| Interaktywna praca człowieka | `lazygit` |
| Szukanie w bieżącym stanie dużego repo | `git grep` (jednorazowo), `rg` |

## 2. Warunki na danaco-nexus (sprawdzone 02.10.2026)

- `git version 2.53.0`, `/usr/bin/git`.
- **`~` jest zamknięty do zapisu:** `git config --global …` kończy się „nie można zablokować pliku
  konfiguracyjnego …/.gitconfig: Brak dostępu”. Tożsamość i opcje ustawiaj:
  per repozytorium (`git config user.name …` — zapis w `.git/config`), jednorazowo
  (`git -c user.name=… -c user.email=… commit …`) albo zmiennymi `GIT_AUTHOR_NAME`,
  `GIT_AUTHOR_EMAIL`, `GIT_COMMITTER_NAME`, `GIT_COMMITTER_EMAIL`. Nie twórz plików w `~`.
- **`GIT_EDITOR=true` jest ustawione globalnie:** `git commit` bez `-m` dostaje pusty komunikat i
  się przerywa; `rebase -i` bez `GIT_SEQUENCE_EDITOR` przyjmuje listę bez zmian. Zawsze `-m`/`-F`,
  a dla `rebase -i` — `GIT_SEQUENCE_EDITOR` (sekcja 4.3).
- Operacje sieciowe po HTTPS z repozytoriami wymagającymi logowania: `GIT_TERMINAL_PROMPT=0`,
  inaczej git czeka na hasło bez terminala. Poświadczenia GitHub — przez `gh auth` (skill `gh`).
- Sieć jest bezpośrednia (bez pośrednika).
- Repozytoria współdzielone przez kilka sesji: nie przełączaj gałęzi we wspólnym katalogu —
  `git worktree add` (sekcja 5.3). Nie uruchamiaj `git gc`/`prune` na cudzym drzewie.

Repozytorium próbne do ćwiczeń: `scripts/generuj-repo-probne.sh <katalog>` (74 commity, plik
przeniesiony, zaplanowana regresja, gałąź `galaz-funkcji`, tagi `v0.1`, `v0.2`, `zdalne.git` z
`uploadpack.allowFilter`).

## 3. Archeologia historii

### 3.1 Kiedy pojawił się / zniknął tekst — `-S` czy `-G`

```bash
git log --oneline -S "enabled" -- plik.txt   # zmiana LICZBY wystąpień (dodanie/usunięcie)
git log --oneline -G "enabled" -- plik.txt   # każda zmieniona linia pasująca do wzorca
```

`enabled=false` → `enabled=true`: `-S` nie znajdzie nic (liczba wystąpień 1 → 1), `-G` znajdzie oba
commity. Szukasz usunięcia funkcji — `-S nazwa`; zmiany wartości — `-G`. `--all` przeszukuje też
inne gałęzie, `-p` pokazuje diff.

### 3.2 Kto napisał linię

```bash
git blame --date=short -L 40,60 -- plik.c          # zakres linii
git blame -w -C -M -- plik.c                       # pomija zmiany białych znaków, śledzi kod przeniesiony między plikami
git blame --ignore-revs-file .git-blame-ignore-revs -- plik.c   # pomija commity „formatowanie całości”
```

Sprawdzone: zwykły `blame` po `git mv` całego pliku **już** pokazuje oryginalną ścieżkę i autorów
(13 linii z `modul-c/plik.txt`, 1 z nowej ścieżki) — przenosiny całego pliku git śledzi sam. `-C`
i `-M` są potrzebne, gdy fragmenty kodu przeniesiono **między** plikami lub w obrębie pliku. Commit
z blame to dopiero początek: `git show <hash>` i opis commita/PR odpowiadają na „dlaczego”.

### 3.3 Historia pliku przez zmianę nazwy

```bash
git log --oneline --follow -- modul-c/podkatalog/przeniesiony.txt   # 14 commitów
git log --oneline -- modul-c/podkatalog/przeniesiony.txt            # 1 — historia urywa się na git mv
```

### 3.4 Który commit wprowadził błąd — `bisect run`

```bash
git bisect start HEAD v0.1               # zły, dobry
git bisect run ./modul-d/licz.sh         # test: 0 = dobry, 1–124/126–127 = zły, 125 = pomiń
git bisect reset                         # ZAWSZE na końcu
```

Wynik: „45fc9b8… is the first bad commit” po kilku krokach (log₂ zakresu; 74 commity → ≤ 7).
Zasady testu: szybki, deterministyczny, z `timeout` w środku; commit, którego nie da się zbudować z
innej przyczyny → `exit 125`; test, którego plik nie istnieje w starych commitach, zwraca 127
(„zły”) i myli wynik — trzymaj skrypt testu **poza** repozytorium (`$TMPDIR/test.sh`).

## 4. Bezpieczna praca z historią

### 4.1 Zasady

- Historię **opublikowaną** (wypchniętą, z której inni korzystają) przepisuj tylko za zgodą i
  zawsze `git push --force-with-lease` (odmówi, jeśli ktoś w międzyczasie coś dopchnął), nigdy
  `--force`.
- Przed każdą operacją przepisującą: `git branch kopia-$(date +%H%M)` — tani punkt powrotu.
- Commit atomowy: jedna zmiana logiczna, przechodzące testy, komunikat „co i dlaczego” (konwencja
  i jej kontrola: skill `commitlint`). Formatowanie, przenosiny plików i zmiany logiki — w osobnych
  commitach (blame i przegląd pozostają czytelne).

### 4.2 Odzyskiwanie: reflog

```bash
git reset --hard HEAD~3            # „zgubione” 3 commity
git reflog -3                      # HEAD@{0}: reset: moving to HEAD~3 …
git reset --hard 'HEAD@{1}'        # powrót — sprawdzone: hash identyczny z wyjściowym
```

Reflog jest lokalny i wygasa (domyślnie 90 dni); commit „usunięty” rebase'em, resetem albo
`branch -D` zwykle da się odzyskać tak samo. Zmiany nigdy niezacommitowane — nie (stąd: commituj
często, przepisuj potem).

### 4.3 Rebase bez terminala i sprawdzenie wyniku

```bash
git branch kopia
GIT_SEQUENCE_EDITOR="sed -i '2s/^pick/squash/'" git rebase -i HEAD~3     # 74 → 73 commity
git range-diff kopia~3..kopia HEAD~2..HEAD                                  # co się zmieniło w treści commitów
```

`range-diff` porównuje serie commitów przed i po rebase — dowód, że przepisanie zmieniło tylko to,
co miało (komunikaty, łączenie), a nie treść. Komunikat połączonego commita: z `GIT_EDITOR=true`
git zostawia sklejone komunikaty; własny — `git commit --amend -m "…"` po rebase.

### 4.4 cherry-pick

```bash
git cherry-pick <hash>                       # na bieżącą gałąź
git cherry-pick --abort                      # przy konflikcie, gdy commit zależy od wcześniejszych
```

`git cherry-pick -q` nie istnieje (komunikat „„-q” nie jest prawidłowym zapisem”, kod 129) — to nie
błąd gita. Przy konflikcie: `git status`, rozwiązanie (skill `mergiraf` dla kodu i plików
strukturalnych), `git add`, `git cherry-pick --continue`.

## 5. Duże repozytoria

### 5.1 Ile waży, zanim sklonujesz

`git count-objects -vH` (lokalnie) / rozmiar w API hostingu (skill `gh`). Duże `.git` przy małej
liczbie plików tekstowych → binaria w historii (`git-lfs`, `git-filter-repo`, `git-sizer` w skillu
`jakosc-i-bezpieczenstwo-repozytorium`).

### 5.2 Tylko potrzebna część

```bash
git clone --filter=blob:none --sparse URL praca      # cała historia, treść plików na żądanie
git -C praca sparse-checkout set modul-a modul-d     # w drzewie tylko te katalogi
git clone --depth 1 URL podglad                      # tylko bieżący stan
```

Sprawdzone na repo próbnym: partial + sparse → `.git` 232 KB, w drzewie tylko `modul-a`,
`modul-d`; `log`, `blame` i `bisect` działają (bloby pobierane w razie potrzeby, więc wymagają
sieci). `--depth` nie nadaje się do `bisect`, `blame` ani `log -S` (historii nie ma);
`git fetch --unshallow` dociąga resztę. Serwer źródłowy musi mieć `uploadpack.allowFilter`
(GitHub, GitLab — tak).

### 5.3 Kilka gałęzi naraz: worktree

```bash
git worktree add ../praca-funkcja galaz-funkcji
git worktree list
git worktree remove ../praca-funkcja
```

Ta sama gałąź nie może być w dwóch worktree: „fatal: 'galaz-funkcji' is already used by worktree
at …” (sprawdzone). Wzorzec dla porównań dwóch wersji, testów na starym tagu i pracy kilku sesji na
jednym repozytorium.

## 6. Podsumowanie zmian dla człowieka i programu

```bash
git diff --stat v0.1 v0.2 | tail -1        # „3 files changed, 12 insertions(+)” — do odpowiedzi
git diff --numstat v0.1 v0.2               # liczby oddzielone tabulatorem — do awk/jq
git log --oneline --no-merges v0.1..v0.2   # lista commitów wydania
git shortlog -sn v0.1..v0.2                # kto ile
git grep -n "TODO" -- '*.py'               # stan bieżący, tylko pliki śledzone
```

## 7. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `nie można zablokować pliku konfiguracyjnego …/.gitconfig` | `~` zamknięty | `git config` lokalnie, `-c`, zmienne `GIT_*` |
| „Przerwano składanie z powodu pustego komunikatu zapisu” | `GIT_EDITOR=true`, brak `-m` | `-m`/`-F plik` |
| `fatal: unable to auto-detect email address` | brak tożsamości | `-c user.email=…` lub zmienne |
| git „wisi” przy clone/fetch | czeka na hasło | `GIT_TERMINAL_PROMPT=0`, `gh auth setup-git` |
| bisect wskazuje bzdurny commit | test zwraca 127/1 z innego powodu | test poza repo, `exit 125` dla niebudowalnych |
| repo w stanie „bisecting”/odłączony HEAD | brak `bisect reset` | `git bisect reset` |
| `log -- plik` kończy się na przeniesieniu | brak `--follow` | `--follow` |
| `! [rejected] … (stale info)` przy push | ktoś dopchnął — `--force-with-lease` zadziałał | `fetch`, `range-diff`, decyzja |
| zgubione commity po reset/rebase | — | `git reflog`, `reset --hard 'HEAD@{n}'` |

## 8. Łączenie z innymi programami

- `gh` — PR, Actions, wydania, poświadczenia.
- `git-filter-repo`, `git-lfs`, `mergiraf`, `delta`, `difft`, `lazygit`, `commitlint`.
- `automatyzacja-zadan-repo` — `git-cliff` (dziennik zmian z historii).
- `jakosc-i-bezpieczenstwo-repozytorium` — `git-sizer`, `code-maat` (gorące punkty z historii).
- `lefthook` — haki pre-commit/commit-msg.
- `bramka` — szybkie testy zmienionych plików przed commitem.

Licencja: Git — GPL-2.0.
