---
name: git-lfs
description: "Git LFS 3.8.0: duże pliki binarne (PSD, wideo, modele 3D, próbki audio, zbiory danych) poza historią gita — w repozytorium zostaje trzywierszowy wskaźnik (oid sha256 i rozmiar), treść leży w magazynie LFS (GitHub, GitLab albo repozytorium file://). Używaj zawsze, gdy pada „repozytorium puchnie od dużych plików”, „śledź *.psd i *.mp4 przez LFS”, „po klonie zamiast plików są małe pliki tekstowe”, „przenieś zacommitowane duże pliki do LFS” (migrate import), „wycofaj LFS” (migrate export), „pobierz tylko część plików LFS”. Na tym serwerze git lfs install zawsze z --local — wariant globalny zapisuje filtry dla wszystkich repozytoriów konta."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (git lfs albo /danaco-nexus/danaco-programs/bin/git-lfs, statyczne binarium Go), bez okna; wysyłka do GitHub i GitLab wymaga sieci; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0715
  program: git-lfs
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "3.8.0"
---

# git-lfs — duże pliki w gicie bez rozdęcia historii

`git-lfs/3.8.0 (GitHub; linux amd64; go 1.27.0)`, statyczne binarium
`/danaco-nexus/danaco-programs/kod/narzedzia/git-lfs`, wywoływane jako `git lfs …`. Podpina się pod git
filtrem `filter-process` i hakami (`pre-push`, `post-checkout`, `post-commit`, `post-merge`): przy
`git add` zamienia plik na wskaźnik (ok. 130 B), treść odkłada do `.git/lfs/objects`, przy wysyłce
przenosi ją do magazynu LFS, przy checkout pobiera tylko potrzebne wersje.

## Kiedy sięgać, a kiedy po inny program

- Materiały źródłowe zmieniane wielokrotnie: `*.psd`, `*.kra`, `*.blend`, `*.mp4`, `*.wav`, `*.glb`,
  modele, archiwa danych — każda wersja zwykłego bloba zostaje w historii na zawsze.
- Kod, JSON, CSV (nawet duże) — zwykły git: kompresja delt działa, LFS dodaje tylko narzut.
- Jednorazowe usunięcie dużych plików z historii bez magazynu LFS — `git-filter-repo`.
- Ocena, czy repozytorium jest rozdęte i przez co — `git-sizer`.
- Duży plik, który nigdy nie dostanie nowej wersji, albo kopie zapasowe katalogów — poza
  repozytorium (`rsync`, `restic`), nie LFS.

## Warunki na danaco-nexus

- `git lfs install` bez `--local` zapisuje filtry do globalnej konfiguracji konta
  (`~/.config/git/config`) i od tej chwili działają one w **każdym** repozytorium konta, także
  bez LFS (`required = true`). Używaj **zawsze** `git lfs install --local` — w każdym repozytorium
  i w każdym klonie; przypadkowy wpis globalny usuwa `git config --global --remove-section filter.lfs`.
- Klon bez filtrów LFS ma w miejscu plików wskaźniki po 131 B; dopiero `install --local` i
  `git lfs pull` dają treść.
- `/danaco-nexus` to ext4 bez reflinków — `git lfs dedup` jest niedostępne.
- Wspólny magazyn wielu klonów (`lfs.storage`) trzymaj w `/danaco-nexus/danaco-cache/konta/<konto>`,
  nie w `$TMPDIR` (czyszczony po 2 dniach) i nie w `~`.

Repozytorium próbne z dwoma plikami w LFS tworzy `scripts/repo-lfs.sh <katalog>`.

## Sposób użycia

Nowe repozytorium: filtry lokalnie, wzorce w `.gitattributes`, commit `.gitattributes` **przed**
pierwszym dużym plikiem. `git lfs status` przed commitem pokazuje, co pójdzie do LFS, a co do gita;
`git show HEAD:plik` po commicie to najpewniejszy test, że w historii jest tylko wskaźnik.

```bash przepis
export GIT_AUTHOR_NAME=Ala GIT_AUTHOR_EMAIL=ala@example.com GIT_COMMITTER_NAME=Ala GIT_COMMITTER_EMAIL=ala@example.com
git init -q -b main . && git lfs install --local && git lfs track '*.psd'
cat .gitattributes
head -c 300000 /dev/urandom > okladka.psd && echo tekst > opis.txt && git add -A
git lfs status | grep -E 'okladka|opis'
git commit -qm zasoby && git show HEAD:okladka.psd | head -1
# oczekiwane: Git LFS initialized.
# oczekiwane: *.psd filter=lfs diff=lfs merge=lfs -text
# oczekiwane: okladka.psd (LFS:
# oczekiwane: opis.txt (Git:
# oczekiwane: version https://git-lfs.github.com/spec/v1
```

Klon repozytorium z LFS na tym serwerze: wskaźniki zamiast plików, `-` w `git lfs ls-files` (treści
brak lokalnie), po `install --local` i `pull` — pełne pliki i `*`. Skrypty klonujące pisz od razu
w tej postaci.

```bash przepis
bash "$SKILL_DIR/scripts/repo-lfs.sh" zrodlo >/dev/null
git clone -q "file://$PWD/zrodlo" klon && cd klon
echo "przed: $(stat -c %s okladka.psd) B"
git lfs ls-files | grep okladka
git lfs install --local >/dev/null && git lfs pull
echo "po: $(stat -c %s okladka.psd) B"
# oczekiwane: przed: 131 B
# oczekiwane: - okladka.psd
# oczekiwane: po: 300000 B
```

Repozytoria mediów: pobieraj tylko potrzebne pliki. `--include`/`--exclude` działa jednorazowo,
`lfs.fetchinclude`/`lfs.fetchexclude` na stałe, `GIT_LFS_SKIP_SMUDGE=1` zostawia wskaźniki przy
checkout (zmiana gałęzi bez pobierania).

```bash przepis
bash "$SKILL_DIR/scripts/repo-lfs.sh" zrodlo >/dev/null
git clone -q "file://$PWD/zrodlo" klon && cd klon && git lfs install --local >/dev/null
git lfs pull --include='*.psd'
git lfs ls-files
# oczekiwane: - film.mp4
# oczekiwane: * okladka.psd
```

Pułapka kolejności: plik dodany przed `track` jest zwykłym blobem. `git add --renormalize .` robi
nowy commit ze wskaźnikiem, ale stara wersja zostaje w historii — usuwa ją dopiero `migrate import`.

```bash przepis
export GIT_AUTHOR_NAME=Ala GIT_AUTHOR_EMAIL=ala@example.com GIT_COMMITTER_NAME=Ala GIT_COMMITTER_EMAIL=ala@example.com
git init -q -b main . && git lfs install --local >/dev/null
head -c 300000 /dev/urandom > logo.psd && git add logo.psd && git commit -qm "psd bez lfs"
git lfs track '*.psd' >/dev/null && git add .gitattributes && git commit -qm track
echo "w LFS przed: $(git lfs ls-files | wc -l)"
git add --renormalize . && git commit -qm "logo.psd do LFS"
git lfs ls-files
# oczekiwane: w LFS przed: 0
# oczekiwane: * logo.psd
```

Przeniesienie całej historii do LFS przepisuje wszystkie commity (nowe hashe — uzgodnij z zespołem,
po wysyłce wszyscy klonują od nowa). Po migracji pliki w katalogu roboczym bywają wskaźnikami —
`git lfs checkout` je odtwarza; miejsce w `.git` zwalnia dopiero `reflog expire` i `gc`.

```bash przepis
export GIT_AUTHOR_NAME=Ala GIT_AUTHOR_EMAIL=ala@example.com GIT_COMMITTER_NAME=Ala GIT_COMMITTER_EMAIL=ala@example.com
git init -q -b main . && git lfs install --local >/dev/null && echo opis > r.md
head -c 300000 /dev/urandom > dane.dat && git add -A && git commit -qm v1
head -c 300000 /dev/urandom > dane.dat && git commit -qam v2
git lfs migrate info --everything 2>/dev/null | grep dat
git lfs migrate import --everything --include='*.dat' >/dev/null 2>&1
git show HEAD~1:dane.dat | head -1
git lfs checkout >/dev/null 2>&1 && echo "plik: $(stat -c %s dane.dat) B"
# oczekiwane: 2/2 files
# oczekiwane: version https://git-lfs.github.com/spec/v1
# oczekiwane: plik: 300000 B
```

Instalacja lokalna a globalna — przepis podmienia globalną konfigurację na plik w katalogu próby
(`GIT_CONFIG_GLOBAL`), żeby nie zmienić prawdziwej konfiguracji konta:

```bash przepis
export GIT_CONFIG_GLOBAL="$PWD/globalna.gitconfig"
git init -q .
git lfs install --local >/dev/null && git config --local filter.lfs.process
git config --global filter.lfs.process || echo "globalnie: brak filtra"
git lfs install >/dev/null && grep -c 'filter "lfs"' "$GIT_CONFIG_GLOBAL"
# oczekiwane: git-lfs filter-process
# oczekiwane: globalnie: brak filtra
# oczekiwane: 1
```

Ostatni wiersz pokazuje skutek instalacji bez `--local`: filtr trafia do konfiguracji globalnej.

## Pułapki

- `migrate import` i `migrate export` przepisują historię — tylko na kopii i za zgodą właściciela
  repozytorium; wymagają czystego katalogu roboczego („working copy must not be dirty”).
- Każda wersja pliku LFS to pełna kopia w magazynie (LFS nie robi delt); zysk jest w historii gita
  i w klonach, nie w lokalnym `.git/lfs/objects`.
- Blokady (`lock`, `locks`, `unlock`) działają tylko z serwerem z API blokad (GitHub, GitLab); przy
  `file://` kończą się „missing protocol”.
- Sesja bez `/danaco-nexus/danaco-programs/bin` w `PATH` (cron) — hak `pre-push` zgłasza „'git-lfs'
  was not found on your path”; załaduj `/danaco-nexus/danaco-programs/katalog/sciezki.sh`.
- `gitleaks` skanuje historię gita, nie treść LFS — sekrety w dużych plikach sprawdzaj osobno.

## Pliki paczki

- `scripts/repo-lfs.sh` — uruchom, gdy potrzebujesz repozytorium źródłowego z plikami w LFS do prób
  klonu, częściowego pobierania i magazynu wspólnego.
- `references/magazyn-i-diagnostyka.md` — czytaj przy wspólnym magazynie wielu klonów
  (`lfs.storage`), wycofaniu LFS (`migrate export`), czyszczeniu (`prune`), diagnostyce (`env`,
  `fsck`, `logs last`), współpracy z hakami `lefthook` i przy tabeli typowych błędów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `git-lfs` · danaco-id-0715 · plik `SKILL.md`
