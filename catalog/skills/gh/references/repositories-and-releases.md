---
skill: gh
danaco-id: danaco-id-0711
program: gh
plik: references/repositories-and-releases.md
temat: "Klon prywatnego repozytorium, poświadczenia dla gita, pull requesty, wydania z plikami i typowe błędy gh"
---

# gh — repozytoria, poświadczenia, wydania

Kiedy czytać ten plik: gdy trzeba sklonować prywatne repozytorium, wykonać `git fetch` albo `push`
przez HTTPS bez zapisanego hasła, przygotować PR albo wydanie z plikami binarnymi, oraz gdy gh kończy
się błędem i trzeba szybko ustalić przyczynę.

## Klon prywatnego repozytorium

```bash
# opcja-spoza-pomocy: --depth — opcja git clone przekazana po --
# opcja-spoza-pomocy: --json — gh repo view --help
# opcja-spoza-pomocy: --jq — gh repo view --help
cd "$TMPDIR" && gh repo clone WLASCICIEL/REPO klon -- --depth 1 -q
cd klon && gh repo view --json nameWithOwner,defaultBranchRef --jq '.nameWithOwner, .defaultBranchRef.name'
```

Opcje po `--` trafiają do `git clone` (tu płytki klon). W katalogu klonu `gh` bez `-R` rozpoznaje
repozytorium z `git remote`. Klony robocze trzymaj w `$TMPDIR` albo w katalogu projektu, nigdy w `~`.

## Poświadczenia dla zwykłego gita

`gh repo clone` pobiera repozytorium, ale klon nie dostaje pomocnika poświadczeń, a globalnego
`~/.gitconfig` na tym serwerze nie ma — `git fetch` do prywatnego repozytorium kończy się
„could not read Username for 'https://github.com': terminal prompts disabled”. Jednorazowo, bez
zmiany konfiguracji:

```bash
GIT_TERMINAL_PROMPT=0 git -c credential.helper= -c credential.helper='!gh auth git-credential' ls-remote origin
```

Pierwsze `-c credential.helper=` czyści listę pomocników, drugie dodaje gh. Trwałe ustawienie
(`gh auth setup-git`) dopisuje pomocnika do `~/.gitconfig`, czego na tym serwerze nie da się zapisać —
zostań przy `-c` albo wpisz pomocnika do `.git/config` konkretnego repozytorium.

## Pull request (zapis — tylko na zlecenie)

```bash
# opcja-spoza-pomocy: --title — gh pr create --help
# opcja-spoza-pomocy: --body — gh pr create --help
# opcja-spoza-pomocy: --base — gh pr create --help
# opcja-spoza-pomocy: --json — gh pr view --help
# opcja-spoza-pomocy: --jq — gh pr view --help
git switch -c poprawka-nip
git -c credential.helper='!gh auth git-credential' push -u origin poprawka-nip
gh pr create --title 'Poprawka walidacji NIP' --body 'Opis zmian' --base main
gh pr checks
gh pr view --json number,state,mergeable --jq '[.number, .state, .mergeable] | @tsv'
```

Odczyt istniejących PR: `gh pr list --state all --limit 5 --json number,state,title`,
`gh pr diff NUMER --name-only`, `gh pr view NUMER --json additions,deletions,changedFiles`.

## Wydanie z plikami (zapis — tylko na zlecenie)

```bash
# opcja-spoza-pomocy: --title — pomoc podpolecenia tworzenia wydania gh
# opcja-spoza-pomocy: --notes-file — pomoc podpolecenia tworzenia wydania gh
gh release create v1.2.3 dist/app-linux.tar.gz dist/app.sha256 --title 'v1.2.3' --notes-file ZMIANY.md -R WLASCICIEL/REPO
gh release view v1.2.3 -R WLASCICIEL/REPO --json assets --jq '.assets[] | [.name, .size] | @tsv'
```

Po utworzeniu porównaj listę `assets` z plikami, które miały zostać dołączone. Treść `ZMIANY.md`
przygotuje `git-cliff --unreleased`; wydania budowane z kodu Go obsługuje `goreleaser`.

## Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `You are not logged into any GitHub hosts`, kod 1 / 4 | konto bez logowania | `GH_TOKEN` od właściciela albo praca z konta `danaco-official` |
| `could not read Username for 'https://github.com'` | git bez pomocnika poświadczeń | `-c credential.helper='!gh auth git-credential'` |
| `HTTP 404: Not Found`, kod 1 | zła ścieżka, cudze prywatne repozytorium, `orgs/…` dla konta użytkownika | `gh repo list`, `users/…` zamiast `orgs/…` |
| za mało wyników | brak `--paginate`, domyślny `--limit` 30 | `--paginate`, `--limit N` |
| błąd trybu nieinteraktywnego | brak `--title`/`--body`, pytania bez terminala | pełne flagi, `GH_PROMPT_DISABLED=1` |
| `no git remotes found` | wywołanie poza repozytorium | `-R WŁAŚCICIEL/NAZWA` albo `GH_REPO` |
| komunikat o nowej wersji psuje log | sprawdzanie aktualizacji co 24 h | `GH_NO_UPDATE_NOTIFIER=1` |
| `remaining` bliskie 0 | wspólny limit konta | `--cache`, GraphQL, odczekaj do `reset` |
| pusty `gh run list` | repozytorium bez przebiegów Actions | `gh workflow list`; to nie błąd |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gh` · danaco-id-0711 · plik `references/repositories-and-releases.md`
