---
name: gh
description: "GitHub CLI 2.100.0 na serwerze Danaco — pull requesty, issues, wydania, GitHub Actions (gh run, gh workflow, logi nieudanych kroków), klonowanie prywatnych repozytoriów i dowolne zapytania REST i GraphQL (gh api, --jq, --paginate, --cache). Konto admin jest zalogowane jako DanacoGroup (zakresy tokenu: gist, read:org, repo) — polecenia zapisujące działają na prawdziwych, prywatnych repozytoriach, więc wykonuj je tylko na wyraźne zlecenie. Sięgaj po ten skill przy „utwórz albo przejrzyj pull request (gh pr create, gh pr view)”, „logi nieudanego przebiegu GitHub Actions (gh run view --log-failed)”, „zapytanie do GitHub API z uwierzytelnieniem (gh api)”, „wydanie z plikami binarnymi (gh release create)”, „sklonuj prywatne repo”, „git push nie ma poświadczeń”, „ile zostało limitu API”."
license: GitHub CLI — MIT. Samo API GitHub podlega Warunkom Usługi GitHub (niezależnie od licencji narzędzia).
---

# gh 2.100.0 — GitHub z wiersza poleceń

`gh` to oficjalny klient GitHub: podpolecenia do repozytoriów, PR, issues, wydań i Actions oraz
`gh api` do całego REST i GraphQL API z automatycznym uwierzytelnieniem. Na serwerze Danaco konto
`admin` jest zalogowane na konto **DanacoGroup** (typ `User`, 6 repozytoriów, wszystkie prywatne) —
to są dane produkcyjne.

## 1. Do czego służy i kiedy go używać

- **Przegląd stanu repozytoriów bez przeglądarki**: listy PR, issues, przebiegów Actions, wydań; JSON
  z wybranymi polami (`--json … --jq …`).
- **Diagnoza CI**: `gh run list`, `gh run view ID --json jobs`, `gh run view ID --log-failed` —
  logi tylko nieudanych kroków.
- **Praca na kodzie**: klon prywatnego repozytorium (`gh repo clone`), poświadczenia dla `git`
  (`gh auth git-credential`), utworzenie PR z bieżącej gałęzi.
- **Dowolne dane z API**: `gh api ŚCIEŻKA` (REST), `gh api graphql` — z `--paginate`, `--jq`, `--cache`.
- **Wydania**: `gh release create TAG pliki… --notes …` (zapis — tylko na zlecenie).

### Zasada bezpieczeństwa

Wszystkie próby w tym skillu to wyłącznie odczyt (GET). `gh pr create/merge`, `gh issue create/close`,
`gh release create/delete`, `gh repo create/delete/edit`, `gh api -X POST/PATCH/DELETE` zmieniają
prawdziwe repozytoria — wykonuj je tylko wtedy, gdy zadanie jawnie tego wymaga, i najpierw sprawdź
zakres poleceniem odczytu (`list`, `view`). Nie wypisuj tokenu (`gh auth token`) i nie czytaj
`~/.config/gh/hosts.yml`.

### Kiedy NIE używać — alternatywy na tym serwerze

| Zadanie | Lepsze narzędzie |
|---|---|
| Operacje czysto lokalne na repozytorium (commit, gałęzie, historia) | `git` 2.53 |
| Sprawdzenie plików workflow przed wysłaniem | `actionlint` (składnia i semantyka Actions) |
| Hooki przed commitem | `lefthook` |
| Obróbka większego JSON z API | `jq` 1.8.1 (gdy `--jq` nie wystarcza) |
| GitLab, Bitbucket, własny serwer git | `git` (gh obsługuje tylko GitHub i GitHub Enterprise; `glab` nie ma na serwerze) |
| Testy i jakość kodu przed PR | `bramka` (sekcja 6) |

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `gh` → `/danaco-nexus/danaco-programs/bin/gh` (dowiązanie) → `/danaco-nexus/danaco-programs/kod/narzedzia/gh` |
| Wersja | `gh --version` → `gh version 2.100.0 (2026-09-03)` |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/kod.json`, wpis `gh` (dział `kod`); wywołanie: `gh pr create --title '…' --body '…' --base main` |
| Konto | `gh auth status` → `Logged in to github.com account DanacoGroup (/danaco-nexus/danaco-user/admin/.config/gh/hosts.yml)`, protokół git `https`, zakresy tokenu `gist`, `read:org`, `repo` |
| Konfiguracja | `~/.config/gh/config.yml` i `hosts.yml` (prawa 600; `hosts.yml` zawiera token — nie czytać); `GH_CONFIG_DIR` przenosi je gdzie indziej |
| Pamięć podręczna | `$XDG_CACHE_HOME/gh` = `/danaco-nexus/danaco-cache/konta/$USER/xdg/gh` (odpowiedzi `gh api --cache`) |
| Stan | `$XDG_STATE_HOME/gh` = `/danaco-nexus/danaco-cache/konta/$USER/local/state/gh` (np. `device-id`) |
| Aliasy i rozszerzenia | `gh alias list` → `co: pr checkout`; `gh extension list` — brak rozszerzeń |
| Git | brak pomocnika poświadczeń w `git config --global` — `git push/fetch` przez HTTPS do prywatnych repozytoriów wymaga `gh` jako pomocnika (przepis 9) |

## 3. Pliki tymczasowe i pamięć podręczna

- Klony próbne i pliki do wydań trzymaj w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`, czyszczony po
  2 dniach) albo w katalogu projektu — nigdy w `~`.
- `gh api --cache 1h …` zapisuje odpowiedzi w `/danaco-nexus/danaco-cache/konta/$USER/xdg/gh` (podkatalogi
  z nazwami skrótów, np. `6c`, `a4`, `d9`) — poza katalogiem domowym, zgodnie z zasadami serwera.
- gh raz na 24 godziny sprawdza nowe wersje (komunikat na stderr) i zbiera telemetrię
  (`GH_TELEMETRY`, identyfikator w `local/state/gh/device-id`). W skryptach: `GH_NO_UPDATE_NOTIFIER=1`,
  `GH_TELEMETRY=0` (albo `DO_NOT_TRACK=1`).
- Pliki logów z `gh run view --log` zapisuj do `$TMPDIR` przed analizą (433 linie w próbie przepisu 6).

## 4. Przegląd opcji i podkomend

| Grupa | Polecenia |
|---|---|
| Uwierzytelnienie | `gh auth status`, `gh auth login`, `gh auth setup-git`, `gh auth git-credential`, `gh auth token` (sekret!) |
| Repozytoria | `gh repo list [WŁAŚCICIEL]`, `view`, `clone REPO [KATALOG] -- [opcje git]`, `create`, `fork`, `edit`, `delete` |
| Pull requesty | `gh pr list/view/diff/checks/status`, `create`, `checkout` (alias `co`), `merge`, `review`, `comment`, `close` |
| Issues | `gh issue list/view/status`, `create`, `comment`, `close`, `edit` |
| Actions | `gh run list/view/watch/rerun/download`, `gh workflow list/view/run/enable/disable`, `gh cache list/delete` |
| Wydania | `gh release list/view/download`, `create`, `upload`, `delete` |
| API | `gh api ŚCIEŻKA [-X METODA] [-f k=v] [-F k=v] [--jq W] [--template T] [--paginate] [--slurp] [--cache CZAS]`, `gh api graphql -f query='…'` |
| Wyszukiwanie | `gh search repos/issues/prs/code/commits` |
| Inne | `gh browse [-n]` (adres), `gh gist`, `gh config list/get/set`, `gh alias`, `gh extension`, `gh help environment` |

Opcje wspólne: `-R, --repo WŁAŚCICIEL/NAZWA` (bez niego — repozytorium z `git remote` bieżącego
katalogu), `--json POLA` (bez listy pól wypisuje dostępne pola), `--jq WYRAŻENIE`, `-L/--limit N`.

Zmienne środowiska (`gh help environment`): `GH_TOKEN`, `GH_ENTERPRISE_TOKEN`, `GH_HOST`, `GH_REPO`,
`GH_CONFIG_DIR`, `GH_PAGER`, `GH_PROMPT_DISABLED`, `GH_FORCE_TTY`, `GH_NO_UPDATE_NOTIFIER`,
`GH_TELEMETRY`, `GH_DEBUG`, `NO_COLOR`, `GH_SPINNER_DISABLED` i inne.

Kody wyjścia: `0` — sukces; `1` — błąd (np. `gh: Not Found (HTTP 404)`); przy braku uwierzytelnienia
gh kończy się komunikatem o `gh auth login`.

## 5. Przepisy krok po kroku

Sprawdzone 29.09.2026 — wyłącznie odczyt, na repozytoriach konta DanacoGroup. Przepisy zapisujące
(13–14) opisano bez uruchamiania.

### Przepis 1. Na jakim koncie i z jakimi uprawnieniami

```bash
gh auth status
```

Wynik: `✓ Logged in to github.com account DanacoGroup (…/.config/gh/hosts.yml)`, `Active account: true`,
`Git operations protocol: https`, `Token: gho_****` (maskowany), `Token scopes: 'gist', 'read:org', 'repo'`.
Zakresy mówią, czego token nie może: brak `workflow` (zmiany plików `.github/workflows` przez push mogą
zostać odrzucone — niesprawdzone), brak `delete_repo`, brak `admin:org`.

### Przepis 2. Limit API przed pętlą zapytań

```bash
gh api rate_limit --jq '.rate | {limit, remaining, used}'
```

Wynik: `{"limit":5000,"remaining":4999,"used":1}`. Limit jest wspólny dla wszystkich sesji na tym koncie —
przy pętlach po wielu repozytoriach sprawdzaj `remaining` i używaj `--cache` (przepis 11).

### Przepis 3. Repozytoria z wybranymi polami

```bash
gh repo list DanacoGroup --limit 5 --json name,visibility,updatedAt,primaryLanguage \
  --jq '.[] | [.name, .visibility, .updatedAt[0:10], (.primaryLanguage.name // "-")] | @tsv'
```

Wynik: `danaco-nexus PRIVATE 2026-09-29 Python`, `danaco-plugin PRIVATE 2026-09-29 Python`,
`danaco-nexus-witryna PRIVATE 2026-09-28 -`, `danaco-lex-instytucje …`, `DanacoLex …`; 0,4 s. `--json` bez
listy pól wypisuje nazwy wszystkich dostępnych pól — tak sprawdzisz, co można pobrać.

### Przepis 4. Surowe REST i GraphQL

```bash
gh api user --jq '.login, .type'
gh api graphql -f query='query { viewer { login repositories(first: 3, orderBy:{field:UPDATED_AT, direction:DESC}) { totalCount nodes { name } } } }' \
  --jq '.data.viewer | .login, .repositories.totalCount, [.repositories.nodes[].name]'
```

Wynik: `DanacoGroup`, `User`; GraphQL: `DanacoGroup`, `6`, `["danaco-nexus","danaco-plugin","danaco-nexus-witryna"]`.
DanacoGroup jest kontem użytkownika, nie organizacją — ścieżki `orgs/DanacoGroup/…` nie mają tu zastosowania,
używaj `user/…` albo `users/DanacoGroup/…`.

### Przepis 5. Przebiegi GitHub Actions

```bash
gh workflow list -R DanacoGroup/danaco-nexus
gh run list -R DanacoGroup/danaco-nexus --limit 2 --json databaseId,workflowName,conclusion \
  --jq '.[] | [.databaseId, .workflowName, .conclusion] | @tsv'
gh run view 36563038741 -R DanacoGroup/danaco-nexus --json jobs --jq '.jobs[] | [.name, .conclusion] | @tsv'
```

Wynik: workflowy `CI` i `main tylko przez PR` (oba `active`); przebiegi `36563038758 main tylko przez PR success`
i `36563038741 CI failure`; zadania nieudanego przebiegu: `Backend — ruff i pytest (SQLite i PostgreSQL) failure`,
`Interfejs — tsc i vitest success`, `Sekrety, blokada Pythona, skrypty wydań failure`, `Pulpit i rozszerzenie success`.
W repozytorium bez przebiegów (`danaco-plugin`) lista jest pusta, kod 0.

### Przepis 6. Logi tylko nieudanych kroków

```bash
gh run view 36563038741 -R DanacoGroup/danaco-nexus --log-failed > "$TMPDIR/ci-log.txt"
wc -l "$TMPDIR/ci-log.txt"; cut -f1,2 "$TMPDIR/ci-log.txt" | sort | uniq -c
grep -nE 'FAILED|Error|error:' "$TMPDIR/ci-log.txt" | head -30
```

Wynik: 433 linie w 3,6 s; każda linia zaczyna się od `nazwa zadania<TAB>nazwa kroku<TAB>…`
(np. `Backend — ruff i pytest (SQLite i PostgreSQL)	pytest`), więc `cut -f1,2 | uniq -c` pokazuje, który
krok ile wypisał. Zapis do pliku zamiast czytania całego logu w terminalu oszczędza kontekst.

### Przepis 7. Pull request: stan, liczby, pliki

```bash
gh pr list -R DanacoGroup/danaco-nexus --state all --limit 2 --json number,state,title --jq '.[] | [.number,.state,.title[0:40]] | @tsv'
gh pr view 36 -R DanacoGroup/danaco-nexus --json number,state,mergedAt,additions,deletions,changedFiles \
  --jq '[.number,.state,.mergedAt[0:10],.additions,.deletions,.changedFiles] | @tsv'
gh pr diff 36 -R DanacoGroup/danaco-nexus --name-only
```

Wynik: `36 MERGED Strona: przycisk instalacji Pobieram`, `35 MERGED …`; `36 MERGED 2026-09-29 6 6 3`;
pliki `frontend/src/landing/InstallSection.tsx`, `PokazInstalacji.tsx`, `tresc.ts`. `gh pr checks NUMER`
pokazuje status CI otwartego PR (tu wszystkie PR były scalone).

### Przepis 8. Klon prywatnego repozytorium

```bash
cd "$TMPDIR" && gh repo clone DanacoGroup/danaco-plugin klon -- --depth 1 -q
cd klon && gh repo view --json nameWithOwner,defaultBranchRef --jq '.nameWithOwner, .defaultBranchRef.name'
```

Wynik: klon 5,9 MB w 1,7 s, `origin https://github.com/DanacoGroup/danaco-plugin.git`; w klonie
`gh repo view` bez `-R` rozpoznał `DanacoGroup/danaco-plugin` i gałąź `main`. Opcje po `--` trafiają
do `git clone` (tu płytki klon).

### Przepis 9. Poświadczenia dla zwykłego `git`

```bash
cd "$TMPDIR/klon"
GIT_TERMINAL_PROMPT=0 git ls-remote origin
# fatal: could not read Username for 'https://github.com': terminal prompts disabled
GIT_TERMINAL_PROMPT=0 git -c credential.helper= -c credential.helper='!gh auth git-credential' ls-remote origin
# 6f6ef3a7…  HEAD / refs/heads/main
```

`gh repo clone` pobrał repozytorium, ale sam klon nie ma pomocnika poświadczeń, a globalny `~/.gitconfig`
też go nie ma — `git fetch/push` do prywatnego repozytorium nie zadziała. Jednorazowo: `-c credential.helper=…`
jak wyżej (nie zmienia konfiguracji). Trwale: `gh auth setup-git` (dopisuje pomocnika do `~/.gitconfig` —
tylko na zlecenie właściciela konta).

### Przepis 10. Stronicowanie i błędy API

```bash
gh api 'user/repos?per_page=2' --jq '.[].name' | wc -l                # 2  (jedna strona)
gh api --paginate 'user/repos?per_page=2' --jq '.[].name' | wc -l     # 6  (wszystkie)
gh api repos/DanacoGroup/nie-ma-takiego; echo $?                      # gh: Not Found (HTTP 404), 1
```

Bez `--paginate` dostajesz tylko pierwszą stronę — przy liczeniu czegokolwiek zawsze stronicuj. Przy
błędzie gh wypisuje treść odpowiedzi (`{"message":"Not Found",…}`) i kończy się kodem 1 — w skryptach
sprawdzaj kod, nie tylko pusty wynik. `--slurp` łączy strony w jedną tablicę JSON.

### Przepis 11. Pamięć podręczna odpowiedzi i adresy

```bash
gh api --cache 1h repos/DanacoGroup/danaco-plugin --jq '.default_branch, .visibility'
ls /danaco-nexus/danaco-cache/konta/$USER/xdg/gh
gh browse -n -R DanacoGroup/danaco-plugin          # https://github.com/DanacoGroup/danaco-plugin
gh search repos --owner DanacoGroup --limit 3 --json name --jq '.[].name'
```

`--cache` zapisuje odpowiedź na wskazany czas (powtórne zapytania nie zużywają limitu). `gh browse -n` tylko
wypisuje adres — na serwerze bez przeglądarki to jedyny sensowny tryb. `gh search repos` zwrócił
`danaco-nexus`, `danaco-plugin`, `danaco-lex-instytucje`.

### Przepis 12. Filtry przebiegów i szablony wyjścia

```bash
gh run list -R DanacoGroup/danaco-nexus --status failure --branch main --limit 3 \
  --json databaseId,workflowName,createdAt,headSha \
  --jq '.[] | [.databaseId, .workflowName, .createdAt[0:16], .headSha[0:7]] | @tsv'
gh pr list -R DanacoGroup/danaco-nexus --state merged --limit 3 --json number,title,mergedAt \
  --template '{{range .}}{{.number}} {{timeago .mergedAt}} {{truncate 40 .title}}{{"\n"}}{{end}}'
gh cache list -R DanacoGroup/danaco-nexus --limit 3
```

Wynik: trzy nieudane przebiegi na `main` z krótkim SHA commita (`36563038741 CI 2026-09-29T11:38 9004a15`,
`36557075960 CI … c677924`, `36519318720 main tylko przez PR … 130ae25`) — SHA pozwala od razu zrobić
`git show 9004a15` w lokalnym klonie. Szablon Go z funkcjami `timeago` i `truncate` dał gotowe do wklejenia
linie (`36 12 minutes ago Strona: przycisk instalacji Pobieram`). `gh cache list` (pamięć podręczna
Actions) zwrócił pustą listę — repozytorium nie trzyma cache; `gh cache delete` to zapis, tylko na zlecenie.

### Przepis 13. Utworzenie pull requesta (zapis — tylko na zlecenie)

```bash
git switch -c poprawka-nip
# … zmiany, testy (bramka), commit …
git -c credential.helper='!gh auth git-credential' push -u origin poprawka-nip
gh pr create --title 'Poprawka walidacji NIP' --body 'Opis zmian' --base main
gh pr view --json url,mergeable,statusCheckRollup
```

Niesprawdzone na serwerze (zapis w prywatnym repozytorium produkcyjnym). Bez terminala gh nie zada pytań —
podawaj `--title` i `--body` (albo `--fill` z opisu commitów); `GH_PROMPT_DISABLED=1` wyłącza podpowiedzi
w skryptach. Push zmian w `.github/workflows` może wymagać zakresu `workflow`, którego token nie ma.

### Przepis 14. Wydanie z plikami (zapis — tylko na zlecenie)

```bash
gh release create v1.2.3 dist/app-linux.tar.gz dist/app.sha256 --title 'v1.2.3' --notes-file ZMIANY.md -R WŁAŚCICIEL/REPO
gh release view v1.2.3 -R WŁAŚCICIEL/REPO --json assets --jq '.assets[] | [.name, .size] | @tsv'
```

Niesprawdzone (zapis). Po utworzeniu porównaj listę `assets` z plikami, które miały zostać dołączone.
`gh release list -R DanacoGroup/danaco-nexus-witryna` (odczyt) zwrócił pustą listę — wydań na razie nie ma.

## 6. Integracja z innymi programami serwera

- **`git`**: kontekst repozytorium z `git remote` (przepis 8), poświadczenia przez `gh auth git-credential`
  (przepis 9), `gh pr checkout NUMER` pobiera gałąź PR do lokalnego repozytorium.
- **`bramka`**: nie uruchamia `gh` (brak odwołań w `/danaco-nexus/danaco-programs/kod/bramka/bramka/*.py`). Kolejność pracy:
  `bramka` (testy dotknięte zmianą) → `bramka --przed-scaleniem` (jakość względem gałęzi głównej) → commit
  → push → `gh pr create` → `gh pr checks`/`gh run view --log-failed`, gdy CI w GitHub Actions zgłosi błąd.
- **`actionlint`**: sprawdź pliki workflow lokalnie, zanim wyślesz je i zobaczysz błąd w `gh run view`.
- **`jq`**: złożona obróbka JSON z `gh api` (`gh api … | jq`), gdy `--jq` nie wystarcza.
- **`lefthook`**: hooki lokalne; gh działa po nich, przy publikacji.

## 7. Wydajność

| Pomiar (29.09.2026) | Czas |
|---|---|
| `gh auth status`, `gh api rate_limit`, `gh api user` | 0,29–0,31 s |
| `gh repo list --limit 5 --json …` | 0,41 s |
| `gh run view --json jobs` / `--log-failed` (433 linie) | 1,1 s / 3,6 s |
| `gh repo clone --depth 1` (5,9 MB) | 1,7 s |
| `gh api --paginate` (3 strony po 2) | 1,3 s |

- Każde polecenie to zapytanie HTTP (0,3–0,5 s) — w pętlach grupuj dane jednym zapytaniem GraphQL albo
  `--paginate` z większym `per_page` (do 100).
- Limit 5000 zapytań na godzinę jest wspólny dla konta; `--cache` przy powtarzalnych odczytach.
- Logi Actions potrafią mieć tysiące linii — zapisuj do pliku i filtruj.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `fatal: could not read Username for 'https://github.com'` przy `git fetch/push` | brak pomocnika poświadczeń w git | `git -c credential.helper='!gh auth git-credential' …` albo `gh auth setup-git` (przepis 9) |
| `gh: Not Found (HTTP 404)`, kod 1 | zła ścieżka, repozytorium prywatne innego konta, ścieżka `orgs/…` dla konta użytkownika | sprawdź nazwę (`gh repo list`), użyj `user/…` |
| Liczba wyników zbyt mała | brak `--paginate` / domyślny `--limit` 30 | `--paginate`, `--limit N` |
| Polecenie czeka na odpowiedź albo kończy się błędem o trybie nieinteraktywnym | brak `--title/--body`, pytania bez terminala | pełne flagi, `GH_PROMPT_DISABLED=1` |
| `no git remotes found` / pytanie o repozytorium | brak `-R` poza katalogiem repozytorium | `-R WŁAŚCICIEL/NAZWA` albo `GH_REPO` |
| Komunikat o nowej wersji na stderr psuje log | sprawdzanie aktualizacji co 24 h | `GH_NO_UPDATE_NOTIFIER=1` |
| Wyczerpany limit API (`remaining` bliskie 0) | pętle zapytań na wspólnym koncie | `--cache`, GraphQL zamiast wielu REST, odczekaj do `reset` |
| Odrzucony push zmian w `.github/workflows` (spodziewane) | token bez zakresu `workflow` | poproś właściciela o token z zakresem `workflow` |
| Pusty wynik `gh run list` | repozytorium bez przebiegów Actions | sprawdź `gh workflow list`; to nie błąd |

## 9. Checklista

- [ ] `gh auth status` — konto DanacoGroup, zakresy tokenu znane; token nigdzie nie wypisany.
- [ ] Operacja zapisująca jest jawnie zlecona; zakres sprawdzony wcześniej poleceniem odczytu.
- [ ] W skryptach `--json … --jq …`, `--paginate`, sprawdzanie kodu wyjścia.
- [ ] `-R WŁAŚCICIEL/NAZWA` albo praca w katalogu repozytorium.
- [ ] Przed PR: `bramka --przed-scaleniem`, `actionlint` dla zmienionych workflow.
- [ ] Push z poświadczeniem `gh auth git-credential` (bez zmiany globalnej konfiguracji, chyba że zlecono).
- [ ] Logi CI zapisane do `$TMPDIR` i filtrowane, nie czytane w całości.
- [ ] Limit API sprawdzony przed pętlą; `GH_NO_UPDATE_NOTIFIER=1` i `GH_TELEMETRY=0` w automatyzacji.

## 10. Ścieżka nauki

1. **Odczyt i konto.** Przepisy 1–3: status konta, limit API, lista repozytoriów w JSON; wypisz dostępne
   pola `gh repo list --json` i wybierz trzy przydatne.
2. **API.** Przepisy 4, 10 i 11: REST z `--jq`, GraphQL, stronicowanie, błędy, `--cache`; policz wszystkie
   PR scalone w ostatnim tygodniu w `danaco-nexus` jednym zapytaniem.
3. **CI.** Przepisy 5–6: workflowy, przebiegi, zadania, logi nieudanych kroków zapisane do pliku;
   znajdź w logu pierwszy błąd testu.
4. **Pull requesty.** Przepis 7: stan, rozmiar i pliki PR; `gh pr checks` dla otwartego PR.
5. **Praca na kodzie.** Przepisy 8–9: płytki klon do `$TMPDIR`, poświadczenia git przez gh; przećwicz
   `git fetch` z pomocnikiem na klonie próbnym.
6. **Zapis (na zlecenie).** Przepisy 13–14: pełny przepływ bramka → commit → push → `gh pr create` →
   `gh pr checks`, a przy wydaniu kontrola `assets` po `gh release create`.

## 11. Licencja

GitHub CLI — licencja MIT. Korzystanie z API GitHub podlega Warunkom Usługi GitHub i uprawnieniom tokenu
konta DanacoGroup.
