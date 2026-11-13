---
skill: git-lfs
danaco-id: danaco-id-0715
program: git-lfs
plik: references/storage-and-diagnostics.md
temat: "Wspólny magazyn lfs.storage, migrate export, prune, diagnostyka env i fsck, haki lefthook, typowe błędy"
---

# git-lfs — magazyn, utrzymanie, diagnostyka

Kiedy czytać ten plik: gdy kilka klonów tego samego projektu ma dzielić jeden magazyn treści, gdy
trzeba wycofać LFS dla wzorca, posprzątać lokalne wersje, sprawdzić spójność wskaźników, ustalić
endpoint przed wysyłką albo zrozumieć błąd LFS.

## Polecenia i ustawienia

| Polecenie | Do czego |
|---|---|
| `install --local` / `uninstall --local` | filtry i haki w bieżącym repozytorium (`--force` nadpisuje cudze haki) |
| `track "WZÓR"` / `untrack` / `track` | dopisanie, usunięcie, lista wzorców w `.gitattributes`; `--lockable` dla plików blokowanych |
| `ls-files [-l] [-s] [--all]` | pliki w LFS: `*` treść lokalnie, `-` tylko wskaźnik; `-s` rozmiar |
| `status` | co pójdzie do LFS, a co do gita |
| `fetch`, `pull`, `checkout` | pobranie treści; `pull` = `fetch` + `checkout`; `--include`, `--exclude` |
| `push REMOTE [REF]` | wysłanie treści (zwykle robi to hak `pre-push`) |
| `migrate info / import / export` | analiza historii, przeniesienie do LFS, wycofanie (`--everything`, `--include`, `--no-rewrite`, `--yes`) |
| `prune [--dry-run] [--verbose]` | usunięcie lokalnych wersji już wysłanych i nieświeżych |
| `fsck [--pointers] [--objects]` | spójność wskaźników i obiektów |
| `env`, `logs last`, `version` | diagnostyka |
| `pointer --file=PLIK` | wskaźnik, który powstałby dla pliku |

Ustawienia (`git config`, zawsze lokalnie): `lfs.storage`, `lfs.url`, `lfs.concurrenttransfers`
(domyślnie 8), `lfs.fetchinclude`, `lfs.fetchexclude`, `lfs.fetchrecentrefsdays`,
`lfs.pruneoffsetdays` (domyślnie 3). Zmienne: `GIT_LFS_SKIP_SMUDGE=1`, `GIT_TRACE=1`.

## Wspólny magazyn wielu klonów

```bash
git clone -q URL klon && cd klon && git lfs install --local
git config lfs.storage "/danaco-nexus/danaco-cache/accounts/$USER/git-lfs/projekt"
git lfs pull
git lfs env | grep -E 'LocalMediaDir|TempDir'
# LocalMediaDir=/danaco-nexus/danaco-cache/accounts/…/git-lfs/projekt/objects
```

Sprawdzone: po ustawieniu `lfs.storage` treść i pliki tymczasowe trafiają do wskazanego katalogu
(`objects/`, `tmp/`); kolejny klon z tym samym ustawieniem nie pobiera już plików, które tam są.

## Wycofanie LFS dla wzorca

```bash
git lfs migrate export --everything --include='*.dat' --yes
cat .gitattributes      # dopisane: *.dat !text !filter !merge !diff
git lfs ls-files        # pusto — pliki znów są zwykłymi blobami
```

Przydatne przy przenosinach na serwer bez LFS; historia jest przepisana jak przy `migrate import`.

## Czyszczenie i spójność

```bash
git lfs prune --dry-run --verbose     # „2 local objects, 2 retained, done.”
git lfs prune
git lfs fsck                          # „Git LFS fsck OK”
```

`prune` zatrzymuje obiekty bieżącego checkoutu, ostatnich gałęzi i commitów oraz niewysłane — zawsze
najpierw `--dry-run`. Po `migrate import` miejsce w historii gita odzyskasz przez
`git reflog expire --expire=now --all && git gc --prune=now` (tylko we własnym klonie).

## Endpoint przed wysyłką

`git lfs env | grep Endpoint` — dla GitHub i GitLab endpoint wynika z adresu repozytorium, dla
lokalnego repozytorium to `file:///…` (adapter `lfs-standalone-file`, bez serwera). Limity rozmiaru
i kwoty konta ustala dostawca; odrzuconą wysyłkę wyjaśnia `git lfs logs last`.

## Haki lefthook i pre-commit

Sprawdzone: `lefthook install` w repozytorium z LFS zastępuje hak `pre-push` (dawny hak LFS zostaje
jako `pre-push.old`), ale sam wywołuje obsługę LFS — po wypchnięciu treść obu plików była w zdalnym
`lfs/objects`. Jeśli `lefthook.yml` nie ma sekcji `pre-push`, hak LFS zostaje nietknięty.
`pre-commit install` nadpisuje tylko `.git/hooks/pre-commit`, którego LFS nie używa.

## Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `git lfs install`: „nie można zablokować pliku konfiguracyjnego …/.gitconfig”, kod 2 | `~` zamknięty | `git lfs install --local` |
| pliki po klonie mają 131 B i zaczynają się od `version https://git-lfs…` | klon bez filtrów LFS | `git lfs install --local && git lfs pull` |
| `-` przy pliku w `ls-files` | treść niepobrana | `git lfs pull --include="ścieżka"` |
| plik binarny w historii mimo `track` | `add` przed `track` | `git add --renormalize .`; historia: `migrate import` |
| po `migrate import` pliki są wskaźnikami | checkout bez treści | `git lfs checkout` |
| `.git` urósł po `migrate import` | stare bloby nadal w repozytorium | `reflog expire` + `gc --prune=now` |
| `working copy must not be dirty` | zmiany w katalogu roboczym | commit albo `stash`, potem migracja |
| `Locking … failed: missing protocol` | brak serwera z API blokad | blokady tylko na GitHub/GitLab |
| `This system does not support de-duplication.` | ext4 bez reflinków | pomiń `dedup`; oszczędność daje `lfs.storage` |
| `'git-lfs' was not found on your path` przy wysyłce | uboga sesja (cron) | `. /danaco-nexus/danaco-programs/catalog/paths.sh` |
| po migracji inni mają rozjechaną historię | przepisane hashe | wszyscy klonują od nowa |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `git-lfs` · danaco-id-0715 · plik `references/storage-and-diagnostics.md`
