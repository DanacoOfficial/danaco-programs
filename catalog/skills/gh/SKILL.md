---
name: gh
description: "GitHub CLI 2.100.0: pull requesty, issues, wydania, przebiegi GitHub Actions (gh run view --log-failed), klony prywatnych repozytoriów, poświadczenia dla gita i dowolne zapytania REST i GraphQL (gh api z --jq, --paginate, --cache). Używaj zawsze, gdy zadanie dotyczy GitHuba: „utwórz albo przejrzyj PR”, „dlaczego CI na GitHubie pada”, „pobierz logi nieudanego joba”, „zapytaj GitHub API”, „wydanie z plikami”, „git push nie ma poświadczeń”, „ile zostało limitu API”. Konto `danaco-official` jest zalogowane na prawdziwe, prywatne repozytoria, więc polecenia zapisujące wykonuj tylko na wyraźne zlecenie."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/gh), bez okna; wymaga sieci i logowania (konto `danaco-official` zalogowane); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0711
  program: gh
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.100.0"
---

# gh — GitHub z wiersza poleceń

Oficjalny klient GitHub (`gh version 2.100.0 (2026-09-03)`, statyczne binarium
`/danaco-nexus/danaco-programs/code/narzedzia/gh`). Podpolecenia do repozytoriów, PR, issues, wydań
i Actions oraz `gh api` do całego REST i GraphQL API z automatycznym uwierzytelnieniem.

## Kiedy sięgać, a kiedy po inny program

- Stan PR, issues, przebiegów Actions, wydań — bez przeglądarki, w JSON (`--json pola --jq …`).
- Diagnoza CI na GitHubie: `gh run list`, `gh run view ID --log-failed`.
- Klon prywatnego repozytorium i poświadczenia HTTPS dla zwykłego `git`.
- Dowolne dane z API: `gh api ŚCIEŻKA`, `gh api graphql`.
- Lokalna historia, gałęzie, commity — `git`. Kontrola plików workflow przed wysłaniem — `actionlint`
  i `zizmor`. Złożona obróbka JSON — `jq`. Wydanie z budową binariów Go — `goreleaser`.
  GitLab i Bitbucket — tylko `git` (gh obsługuje GitHub i GitHub Enterprise).

## Konto, konfiguracja i bezpieczeństwo

- Konto `danaco-official` jest zalogowane (`gh auth status` → „Logged in to github.com account DanacoGroup”,
  protokół git `https`). Konto bez logowania i bez `GH_TOKEN` dostaje „You are not logged into any GitHub hosts”.
- Konfiguracja: `~/.config/gh/config.yml` i `hosts.yml` (prawa 0600, `hosts.yml` zawiera token —
  nie czytaj go i nie uruchamiaj `gh auth token`). `GH_CONFIG_DIR` przenosi konfigurację gdzie indziej.
- Pamięć podręczna `gh api --cache` trafia do `$XDG_CACHE_HOME/gh`
  (`/danaco-nexus/danaco-cache/accounts/<konto>/xdg/gh`), nie do `~`.
- Polecenia zapisujące (`pr create/merge`, `issue create/close`, `release create/delete`,
  `repo create/delete/edit`, `api -X POST/PATCH/DELETE`) zmieniają prawdziwe repozytoria — tylko na
  wyraźne zlecenie, po sprawdzeniu zakresu poleceniem odczytu (`list`, `view`).
- W automatyzacji: `GH_NO_UPDATE_NOTIFIER=1` (bez komunikatu o nowej wersji na stderr),
  `GH_TELEMETRY=0`, `GH_PROMPT_DISABLED=1` (bez pytań).

Kody wyjścia: 0 — sukces, 1 — błąd (np. `HTTP 404`), 4 — brak uwierzytelnienia. Skrypt sprawdza kod,
nie pusty wynik.

## Sposób użycia bez sieci i bez konta

Brak logowania rozpoznasz po kodzie 4, zanim skrypt zacznie pętlę zapytań. Pusta konfiguracja
w `GH_CONFIG_DIR` daje powtarzalny stan „niezalogowany” niezależnie od konta:

```bash przepis
unset GH_TOKEN GITHUB_TOKEN
export GH_CONFIG_DIR="$PWD/konfig" GH_NO_UPDATE_NOTIFIER=1
gh auth status >/dev/null 2>&1 || echo "auth status kod=$?"
gh issue list -R cli/cli >/dev/null 2>&1 || echo "issue list kod=$?"
gh --version | head -1
# oczekiwane: auth status kod=1
# oczekiwane: issue list kod=4
# oczekiwane: gh version 2.100.0
```

Aliasy skracają długie wywołania; zapisują się w `config.yml` katalogu konfiguracji, więc próbuj je
w osobnym `GH_CONFIG_DIR`, a nie w konfiguracji konta:

```bash przepis
export GH_CONFIG_DIR="$PWD/konfig" GH_NO_UPDATE_NOTIFIER=1
gh alias set nieudane 'run list --status failure --limit 5'
gh alias list
grep -A2 '^aliases' konfig/config.yml
# oczekiwane: nieudane: run list --status failure --limit 5
# oczekiwane: co: pr checkout
```

Format wyjścia w skryptach: `--json pola` z `--jq` (składnia jq, wbudowana — nie wymaga programu
`jq`) albo `--template` (szablon Go z funkcjami `tablerow`, `timeago`, `truncate`). `--json` bez listy
pól wypisuje nazwy dostępnych pól. Format tekstowy zmienia się między wersjami — nie parsuj go.

```bash przepis
gh help formatting | grep -E 'timeago|truncate|tablerow' | head -3
gh help exit-codes | grep 'exit code will be 4'
# oczekiwane: tablerow <fields>
# oczekiwane: timeago <time>
# oczekiwane: requires authentication
```

## Typowe zadania (sieć i konto)

```bash przepis-bez-uruchomienia
# powód: wymaga sieci i zalogowanego konta GitHub (odczyt prawdziwych repozytoriów)
# opcja-spoza-pomocy: --log-failed — gh run view --help
gh api rate_limit --jq '.rate | {limit, remaining}'
gh repo list WLASCICIEL --limit 5 --json name,visibility,updatedAt --jq '.[] | [.name, .visibility, .updatedAt[0:10]] | @tsv'
gh run list -R WLASCICIEL/REPO --status failure --limit 3 --json databaseId,workflowName,headSha --jq '.[] | [.databaseId, .workflowName, .headSha[0:7]] | @tsv'
gh run view 123456 -R WLASCICIEL/REPO --log-failed > "$TMPDIR/ci-log.txt"
```

Logi Actions mają tysiące wierszy — zapisuj je do `$TMPDIR` i filtruj (`cut -f1,2 | sort | uniq -c`
pokazuje, który krok ile wypisał; każdy wiersz zaczyna się od nazwy joba i kroku).

```bash przepis-bez-uruchomienia
# powód: wymaga sieci i konta; --paginate pobiera wszystkie strony, bez niego tylko pierwszą
gh api 'user/repos?per_page=100' --paginate --jq '.[].name' | wc -l
gh api --cache 1h repos/WLASCICIEL/REPO --jq '.default_branch, .visibility'
gh api graphql -f query='query { viewer { login repositories(first: 3) { totalCount } } }' --jq '.data.viewer'
```

```bash przepis-bez-uruchomienia
# powód: zapis w prawdziwym repozytorium — wyłącznie na wyraźne zlecenie właściciela
# opcja-spoza-pomocy: --title — gh pr create --help
# opcja-spoza-pomocy: --body — gh pr create --help
# opcja-spoza-pomocy: --base — gh pr create --help
# opcja-spoza-pomocy: --json — gh pr view --help
gh pr create --title 'Poprawka walidacji NIP' --body 'Opis zmian' --base main
gh pr view --json url,mergeable,statusCheckRollup
```

Bez terminala gh nie zada pytań — `pr create` wymaga `--title` i `--body` (albo `--fill` z opisu
commitów). Klon prywatnego repozytorium, poświadczenia dla zwykłego `git push` i wydania z plikami:
`references/repositories-and-releases.md`.

## Pułapki

- `gh pr create` bez `--title`/`--body` w sesji bez terminala kończy się błędem trybu nieinteraktywnego.
- Bez `--paginate` dostajesz tylko pierwszą stronę (domyślnie 30 elementów) — liczby będą zaniżone.
- Poza katalogiem repozytorium podawaj `-R WŁAŚCICIEL/NAZWA` (albo `GH_REPO`), inaczej „no git remotes found”.
- Limit 5000 zapytań na godzinę jest wspólny dla wszystkich sesji konta — sprawdzaj `rate_limit`
  przed pętlą, używaj `--cache` i GraphQL zamiast wielu zapytań REST.
- `gh browse` na serwerze bez przeglądarki: tylko `-n` (wypisuje adres).
- DanacoGroup jest kontem użytkownika, nie organizacją — ścieżki `orgs/…` zwracają 404, używaj `users/…`.

## Pliki paczki

- `references/repositories-and-releases.md` — czytaj, gdy klonujesz prywatne repozytorium, potrzebujesz
  poświadczeń dla `git fetch`/`push` przez HTTPS, tworzysz wydanie z plikami albo diagnozujesz błąd gh
  według tabeli objaw → przyczyna → naprawa.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gh` · danaco-id-0711 · plik `SKILL.md`
