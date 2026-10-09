---
name: git-lfs
description: "Git LFS 3.8.0 (git 2.53.0) — duże pliki binarne (PSD, wideo, modele 3D, próbki audio, zbiory danych) poza historią gita: w repozytorium zostaje wskaźnik (oid sha256 + rozmiar), treść leży w magazynie LFS (GitHub, GitLab, lokalne repozytorium file://). Na tym serwerze `~` jest zamknięty, więc `git lfs install` globalnie NIE działa — zawsze `git lfs install --local` w każdym repozytorium i klonie. Użyj, gdy pada „repozytorium puchnie od dużych plików”, „śledź *.psd/*.mp4 przez LFS”, „po klonie zamiast plików są trzy linijki tekstu”, „przenieś zacommitowane duże pliki do LFS” (migrate import), „wycofaj LFS” (migrate export), „pobierz tylko część plików LFS”, „wspólny magazyn LFS dla wielu klonów” (lfs.storage). Pliki tekstowe i kod → zwykły git; pliki bez wersjonowania → katalog zasobów poza repozytorium."
license: Git LFS — MIT. Format wskaźnika i protokół — otwarta specyfikacja, bez opłat licencyjnych.
---

# git-lfs — duże pliki w gicie bez rozdęcia historii

## 1. Do czego służy, kiedy sięgać, a kiedy nie

Git przechowuje w `.git` każdą wersję każdego pliku. Dla tekstu kompresja delta jest tania, ale każda
nowa wersja dużego pliku binarnego to w praktyce pełna kopia, która zostaje w historii na zawsze i trafia
do każdego klonu. Git LFS podpina się pod git filtrami `clean`/`smudge` (a właściwie
`filter-process`) i hakami (`pre-push`, `post-checkout`, `post-commit`, `post-merge`): przy `git add`
zamienia plik na wskaźnik tekstowy (3 linie, ok. 130 B), treść odkłada do `.git/lfs/objects`, przy
`push` wysyła ją do magazynu LFS, a przy `checkout` pobiera tylko potrzebne wersje.

Kiedy sięgać:
- repozytorium projektu z materiałami źródłowymi: `*.psd`, `*.kra`, `*.blend`, `*.mp4`, `*.mov`,
  `*.wav`, `*.fbx`, `*.glb`, modele ML, archiwa danych — zmieniane wielokrotnie;
- klon ma „dziwne” pliki po 131 B z tekstem `version https://git-lfs.github.com/spec/v1`;
- trzeba przepisać historię, by wynieść z niej zacommitowane duże pliki (`migrate import`);
- zespół pracuje na wspólnym serwerze z blokadami plików, których nie da się scalić (`lock`).

Kiedy NIE — i czym to zrobić:

| Sytuacja | Zamiast LFS | Dlaczego |
|---|---|---|
| kod, pliki tekstowe, JSON/CSV (nawet duże) | zwykły git | delta i kompresja działają, LFS dodaje tylko narzut |
| duży plik, który nigdy nie będzie miał kolejnej wersji w repo | plik poza repozytorium (np. `/danaco-nexus/danaco-programs/zasoby/…`) i ścieżka/URL w kodzie | LFS ma sens przy powtarzanych zmianach |
| zdalny serwer bez obsługi LFS | sprawdź `git lfs env` → `Endpoint=` i dostawcę; albo lokalny magazyn `file://` (przepis 4) | `push` treści się nie uda |
| cotygodniowe kopie całych katalogów danych | `restic`/`borg`/`rsync` | LFS to wersjonowanie w gicie, nie kopia zapasowa |
| wymiana dużych plików między maszynami bez gita | `syncthing` (skill `syncthing`), `rsync` | prostsze |

## 2. Ścieżki na serwerze

| Element | Wartość (sprawdzone 29.09.2026) |
|---|---|
| Polecenie | `git lfs …` lub `git-lfs` → `/danaco-nexus/danaco-programs/bin/git-lfs` (dowiązanie) → `/danaco-nexus/danaco-programs/kod/narzedzia/git-lfs` (statyczny plik Go, 13,9 MB) |
| Wersja | `git lfs version` → `git-lfs/3.8.0 (GitHub; linux amd64; go 1.27.0; git aece9221)`; `git --version` → 2.53.0 |
| Konfiguracja globalna | **brak** `~/.gitconfig`, a `~` jest zamknięty dla nowych plików — `git lfs install` bez `--local` nie zapisze filtrów (rozdz. 8) |
| Konfiguracja systemowa | `/etc/gitconfig` ma tylko `safe.directory` — bez filtrów LFS |
| Wpis w rejestrze | `/danaco-nexus/danaco-programs/katalog/rejestr/kod.json`, `"polecenie": "git-lfs"`, dział `kod` |
| Wywołanie z rejestru | `git lfs install --local && git lfs track '*.psd' '*.mp4' && git add .gitattributes` |
| Dane w repozytorium | `.git/lfs/objects/<2 znaki>/<2 znaki>/<oid>` (treść), `.git/lfs/tmp` (pliki tymczasowe), `.git/lfs/logs` |
| System plików `/danaco` | ext4 (`/dev/md5`) — bez reflinków, więc `git lfs dedup` jest niedostępne |

## 3. Pliki tymczasowe i cache

- Treść LFS i pliki tymczasowe transferu leżą w repozytorium: `LocalMediaDir=…/.git/lfs/objects`,
  `TempDir=…/.git/lfs/tmp` (`git lfs env`). To część repozytorium, nie „śmieci” — nie kasuj ręcznie.
- Wiele klonów tego samego projektu może dzielić jeden magazyn: `git config lfs.storage
  /danaco-nexus/danaco-cache/konta/$USER/git-lfs/<projekt>` (sprawdzone: `LocalMediaDir` i `TempDir` przeniosły się
  do wskazanego katalogu, `.git` klonu miał 208 KB zamiast pełnych danych). Wspólny magazyn trzymaj
  w `/danaco-nexus/danaco-cache/konta/$USER`, nie w `$TMPDIR` (ten jest czyszczony po 2 dniach) i nie w `~`.
- Próby, klony testowe i repozytoria „na chwilę” — w `$TMPDIR` = `/danaco-nexus/danaco-cache/konta/$USER/tmp`.
- Stare wersje lokalnie czyści `git lfs prune` (przepis 11); po `migrate import` miejsce odzyskuje
  dopiero `git gc` (przepis 8).

## 4. Przegląd poleceń i opcji

Polecenia wysokiego poziomu (z `git lfs`):

| Polecenie | Do czego |
|---|---|
| `install --local` / `uninstall --local` | filtry i haki LFS w bieżącym repozytorium (`--force` nadpisuje istniejące haki) |
| `track "WZÓR"…` / `untrack` / `track` bez argumentów | dopisz/usuń wzorzec w `.gitattributes`; lista wzorców |
| `ls-files [-l] [-s] [--all]` | pliki LFS: `*` treść jest lokalnie, `-` tylko wskaźnik; `-l` pełny oid, `-s` rozmiar |
| `status` | co pójdzie do LFS, a co do gita przy commicie |
| `fetch [--all] [--include/--exclude]`, `pull [--include/--exclude]`, `checkout` | pobranie treści; `pull` = `fetch` + `checkout` |
| `push [--all] REMOTE [REF]` | wysłanie treści (zwykle robi to hak `pre-push`) |
| `migrate info\|import\|export` | analiza historii, przeniesienie do LFS, wycofanie z LFS (`--everything`, `--include`, `--exclude`, `--no-rewrite`, `--yes`) |
| `prune [--dry-run] [--verbose]` | usunięcie lokalnych, niepotrzebnych wersji |
| `fsck [--pointers] [--objects]` | spójność wskaźników i obiektów |
| `lock` / `unlock` / `locks` | blokady plików (wymaga serwera LFS z API blokad) |
| `env`, `logs last`, `version` | diagnostyka |
| `pointer --file=PLIK` | pokaż wskaźnik, jaki powstałby dla pliku |
| `dedup` | kopie przez reflink — na ext4 niedostępne |

Zmienne: `GIT_LFS_SKIP_SMUDGE=1` (checkout bez pobierania treści — zostają wskaźniki),
`GIT_TRACE=1` (śledzenie gita i LFS). Konfiguracja (`git config`): `lfs.storage`, `lfs.url`,
`lfs.concurrenttransfers` (domyślnie 8), `lfs.fetchinclude`/`lfs.fetchexclude` (stałe filtry pobierania),
`lfs.fetchrecentrefsdays`, `lfs.pruneoffsetdays` (domyślnie 3).

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

Katalog prób: `P="$TMPDIR/git-lfs-proba"; mkdir -p "$P"; cd "$P"`. Zdalny magazyn to lokalne repozytorium
„gołe” przez `file://` — LFS obsługuje je adapterem `lfs-standalone-file` bez serwera.

### Przepis 1. Nowe repozytorium z LFS

```bash
git init -q --bare zdalne.git
git clone -q "file://$P/zdalne.git" praca && cd praca
git lfs install --local            # Updated Git hooks. / Git LFS initialized.
git config --local --list | grep filter.lfs
# filter.lfs.process=git-lfs filter-process  filter.lfs.required=true  filter.lfs.clean=…  filter.lfs.smudge=…
ls .git/hooks | grep -v sample     # post-checkout post-commit post-merge pre-push
git lfs track "*.psd" "*.mp4"      # Tracking "*.psd" / Tracking "*.mp4"
cat .gitattributes                 # *.psd filter=lfs diff=lfs merge=lfs -text  (i *.mp4)
git add .gitattributes && git commit -m "LFS: *.psd, *.mp4"
```

`.gitattributes` commituj **przed** pierwszym plikiem danego typu (przepis 7 pokazuje skutek odwrotnej
kolejności).

### Przepis 2. Dodanie plików i sprawdzenie, co trafiło do LFS

```bash
head -c 300000 /dev/urandom > okladka.psd; head -c 500000 /dev/urandom > film.mp4; echo tekst > opis.txt
git add okladka.psd film.mp4 opis.txt
git lfs status
# Objects to be committed:
#   film.mp4 (LFS: 0603313)   okladka.psd (LFS: 2c70079)   opis.txt (Git: 83b007d)
git commit -qm zasoby
git lfs ls-files -s          # 06033135e7 * film.mp4 (500 KB) / 2c70079cfe * okladka.psd (300 KB)
git show HEAD:okladka.psd    # version https://git-lfs.github.com/spec/v1 / oid sha256:2c70…61 / size 300000
```

W historii gita jest tylko wskaźnik — to najpewniejszy test, że plik nie ominął LFS.

### Przepis 3. Wysłanie do zdalnego repozytorium

```bash
git push origin HEAD         # Uploading LFS objects: 100% (2/2), … done.
find "$P/zdalne.git/lfs/objects" -type f | wc -l    # 2
```

Hak `pre-push` wysyła treść przed wysłaniem commitów. Przy GitHub/GitLab endpoint LFS wynika z adresu
repozytorium (`git lfs env | grep Endpoint`); na serwerze ruch sieciowy przechodzi przez pośrednika —
sprawdź go przed wysyłką dużych partii.

### Przepis 4. Klon repozytorium z LFS na tym serwerze

```bash
git clone -q "file://$P/zdalne.git" klon && cd klon
ls -l okladka.psd film.mp4          # 131 B — to wskaźniki (brak globalnych filtrów LFS)
git lfs ls-files                    # 06033135e7 - film.mp4   ← "-" = tylko wskaźnik
git lfs install --local && git lfs pull
ls -l okladka.psd film.mp4          # 300000 i 500000 B
git lfs ls-files                    # "*" — treść jest lokalnie
```

Ponieważ `git lfs install` globalnie nie działa (rozdz. 8), **każdy** klon wymaga `install --local`
i `pull`. Skrypty klonujące pisz od razu w tej postaci.

### Przepis 5. Tylko wybrane pliki (duże repozytoria mediów)

```bash
git clone -q "file://$P/zdalne.git" klon2 && cd klon2 && git lfs install --local
git lfs pull --include="*.psd"      # okładka pobrana, film zostaje wskaźnikiem
git lfs ls-files                    # 06033135e7 - film.mp4 / 2c70079cfe * okladka.psd
git config lfs.fetchexclude "*.mp4" # na stałe: nie pobieraj filmów przy kolejnych pull
GIT_LFS_SKIP_SMUDGE=1 git checkout inna-galaz   # zmiana gałęzi bez pobierania treści
```

### Przepis 6. Wspólny magazyn LFS dla wielu klonów

```bash
git clone -q "file://$P/zdalne.git" klon3 && cd klon3 && git lfs install --local
git config lfs.storage "/danaco-nexus/danaco-cache/konta/$USER/git-lfs/sklep"
git lfs pull
git lfs env | grep -E 'LocalMediaDir|TempDir'
# LocalMediaDir=/danaco-nexus/danaco-cache/konta/…/git-lfs/sklep/objects   TempDir=…/git-lfs/sklep/tmp
du -sh .git                         # 208K — treść jest w magazynie wspólnym
```

Kolejny klon z tym samym `lfs.storage` nie pobiera już plików, które są w magazynie.

### Przepis 7. Pułapka: plik dodany przed `track` — i naprawa

```bash
git init -q pulapka && cd pulapka && git lfs install --local
head -c 300000 /dev/urandom > logo.psd; git add logo.psd; git commit -qm "psd bez lfs"
git lfs track "*.psd"; git add .gitattributes; git commit -qm track
git lfs ls-files                    # (pusto) — logo.psd jest zwykłym blobem
git status --short                  #  M logo.psd   ← filtr LFS „widzi” niezgodność
git add --renormalize . && git commit -qm "logo.psd do LFS"
git lfs ls-files                    # 0096308efe * logo.psd
```

`--renormalize` tworzy nowy commit ze wskaźnikiem, ale stara wersja zostaje w historii — do jej
usunięcia potrzebny jest `migrate import` (przepis 8). `git lfs migrate import --no-rewrite …` wymaga
czystego katalogu roboczego (inaczej: `working copy must not be dirty`).

### Przepis 8. Przeniesienie całej historii do LFS i odzyskanie miejsca

```bash
git lfs migrate info --everything
# *.dat 1.2 MB 3/3 files 100% / *.jpg 600 KB 3/3 files 100% / *.md 27 B
du -sh .git                                                          # 2,0M
git lfs migrate import --everything --include="*.dat,*.jpg"          # Rewriting commits: 100% (3/3)
du -sh .git                                                          # 3,9M  ← WIĘCEJ niż przed migracją
git show HEAD~2:dane.dat | head -1                                   # version https://git-lfs… (także w starych commitach)
git reflog expire --expire=now --all && git gc --prune=now
du -sh .git .git/lfs/objects                                         # 2,0M (w tym 1,8M treści LFS)
```

Migracja przepisuje wszystkie commity (nowe hashe) — przed nią uzgodnij to z zespołem, po niej każdy
musi sklonować repozytorium od nowa, a zdalne gałęzie wymagają `git push --force` (np.
`git push --force --all && git push --force --tags`). Miejsce zwalnia dopiero `gc`; lokalnie treść LFS
nadal zajmuje miejsce w `.git/lfs/objects`, zysk jest w historii gita i w klonach.

### Przepis 9. Wycofanie LFS dla wzorca (`migrate export`)

```bash
git lfs migrate export --include="*.psd" --everything --yes
# … (300 KB), done. / Deleting objects: 100% (1/1), done.
cat .gitattributes      # *.psd filter=lfs … oraz dopisane: *.psd !text !filter !merge !diff
git lfs ls-files        # (pusto) — pliki znów są zwykłymi blobami
```

Przydatne przy przenosinach na serwer bez LFS; historia zostaje przepisana jak w przepisie 8.

### Przepis 10. Diagnostyka środowiska i wskaźników

```bash
git lfs env | grep -E 'Endpoint|LocalMediaDir|TempDir|ConcurrentTransfers|PruneOffsetDays|Transfers'
# Endpoint=file:///…/zdalne.git (auth=none)  ConcurrentTransfers=8  PruneOffsetDays=3
# DownloadTransfers=basic,lfs-standalone-file,ssh  UploadTransfers=basic,lfs-standalone-file,ssh
git lfs pointer --file=okladka.psd   # wskaźnik, który powstałby dla pliku (oid, size)
git lfs fsck                          # Git LFS fsck OK
git lfs logs last                     # ostatni błąd LFS z pełnym śladem
```

### Przepis 11. Czyszczenie lokalnych wersji

```bash
git lfs prune --dry-run --verbose    # 6 local objects, 6 retained, done.
git lfs prune                        # usuwa tylko to, co jest już na serwerze i nie jest „świeże”
```

`prune` zatrzymuje obiekty z bieżącego checkoutu, z ostatnich gałęzi i commitów (okno ustawiają
`lfs.fetchrecentrefsdays`, `lfs.pruneoffsetdays`) oraz niewysłane na zdalny serwer. Zawsze najpierw
`--dry-run`.

### Przepis 12. LFS i hak `lefthook` (standard haków na serwerze)

```bash
printf 'pre-commit:\n  jobs:\n    - name: echo\n      run: echo ok\npre-push:\n  jobs:\n    - name: sprawdz\n      run: echo pre-push-lefthook\n' > lefthook.yml
lefthook install                     # sync hooks: ✔️(pre-push, pre-commit)
ls .git/hooks | grep pre-push        # pre-push (lefthook), pre-push.old (dawny hak LFS)
git add nowy.psd lefthook.yml && git commit -qm x && git push origin HEAD
find "$P/zdalne.git/lfs/objects" -type f | wc -l    # 3 — treść LFS nadal wysłana
```

`lefthook` 2.1.14 zastępuje hak `pre-push`, ale sam wywołuje obsługę LFS — wysyłka treści działa
(sprawdzone licznikiem obiektów w zdalnym magazynie). Jeśli `lefthook.yml` nie ma sekcji `pre-push`,
hak LFS zostaje nietknięty.

### Przepis 13. Blokady plików — tylko z serwerem LFS

```bash
git lfs lock okladka.psd
# Locking okladka.psd failed: missing protocol: "file:///…/zdalne.git"
```

Przy `file://` i serwerach bez API blokad polecenia `lock`/`locks`/`unlock` nie działają. Na GitHub/
GitLab: `git lfs lock plik.psd`, `git lfs locks`, `git lfs unlock plik.psd`; wzorce „do blokowania”
oznacz w `.gitattributes` atrybutem `lockable` (`git lfs track --lockable "*.psd"`), wtedy pliki są
tylko do odczytu, dopóki ich nie zablokujesz.

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `lefthook`, `pre-commit` | haki repozytorium współistnieją z hakami LFS (przepis 12) |
| `bramka` | działa na diffie gita dla Pythona/JS/Go/Rusta; pliki LFS (binaria) nie są przez nią testowane, a wskaźniki to zwykły tekst — bramka ich nie dotyka |
| `gitleaks` | skanuje historię gita; treść LFS jest poza historią, więc sekrety w dużych plikach binarnych trzeba sprawdzać osobno |
| `krita`, `blender`, `darktable`, `ffmpeg` | typowe źródła plików do LFS: `*.kra`, `*.blend`, `*.xmp`+RAW, `*.mp4`/`*.mov` — ustaw `track` dla całego zestawu na starcie projektu |
| `syncthing`, `rsync` | wymiana dużych plików poza gitem, gdy wersjonowanie nie jest potrzebne |
| `git gc`, `git reflog` | odzyskanie miejsca po migracji (przepis 8) |

## 7. Wydajność

Pomiar (plik losowy 200 MB, nieściśliwy):

| Operacja | Czas | Pamięć |
|---|---|---|
| `git add` przez LFS | 0,34 s | 22 MB |
| `git add` zwykły (kompresja zlib) | 4,62 s | 201 MB |
| `git status` po zmianie pliku LFS | < 0,01 s | — |
| `git add` drugiej wersji przez LFS | 0,73 s | — |

- Każda wersja pliku LFS to pełna kopia w magazynie (po dwóch wersjach: 382 MB w `.git/lfs/objects`) —
  LFS nie robi delt. Zysk polega na tym, że historia gita i klony nie niosą wszystkich wersji.
- Transfer: 8 równoległych przesyłów (`lfs.concurrenttransfers`); przy wolnym łączu zmniejsz, przy
  wielu małych plikach zwiększ.
- Częściowe pobieranie (`--include`, `lfs.fetchexclude`, `GIT_LFS_SKIP_SMUDGE=1`) to główna dźwignia
  przy repozytoriach mediów liczonych w dziesiątkach GB.
- Wspólny `lfs.storage` eliminuje wielokrotne pobieranie tych samych plików przez kolejne klony.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `git lfs install` wypisuje `warning: error running … 'config' '--global' … nie można zablokować pliku konfiguracyjnego /danaco-nexus/danaco-user/admin/.gitconfig: Brak dostępu`, ale kończy się kodem 0 | `~` zamknięty, brak `~/.gitconfig` | `git lfs install --local` w każdym repozytorium |
| pliki po klonie mają 131 B i zaczynają się od `version https://git-lfs…` | brak filtrów LFS w klonie | `git lfs install --local && git lfs pull` (przepis 4) |
| `git lfs ls-files` pokazuje `-` przy pliku | treść nie jest pobrana | `git lfs pull --include="ścieżka"` |
| plik binarny w historii mimo `track` | `add` przed `track` | `git add --renormalize .` + commit; historia: `migrate import` (przepisy 7–8) |
| `.git` urósł po `migrate import` | stare bloby nadal w repozytorium | `git reflog expire --expire=now --all && git gc --prune=now` |
| `working copy must not be dirty` przy `migrate` | zmiany w katalogu roboczym | commit/stash, potem migracja |
| `Locking … failed: missing protocol: "file://…"` | brak serwera z API blokad | blokady tylko na GitHub/GitLab |
| `This system does not support de-duplication.` | ext4 bez reflinków | pomiń `dedup`; oszczędność daje `lfs.storage` |
| `This repository is configured for Git LFS but 'git-lfs' was not found on your path` przy push | hak LFS, a w PATH brak `git-lfs` (np. uboga sesja crona) | `. /danaco-nexus/danaco-programs/katalog/sciezki.sh` przed gitem |
| push treści LFS odrzucony przez serwer zdalny | ograniczenia dostawcy (rozmiar pliku, kwota konta) albo brak LFS na serwerze | `git lfs logs last` pokaże odpowiedź serwera; sprawdź limity konta u dostawcy |
| po `migrate` inni mają rozjechaną historię | przepisane hashe | wszyscy klonują od nowa; zdalnie `push --force` uzgodniony z zespołem |

## 9. Checklista

- [ ] `git lfs install --local` w repozytorium i w każdym klonie (globalnie nie działa).
- [ ] `track` i commit `.gitattributes` przed pierwszym dużym plikiem.
- [ ] `git lfs status` przed commitem, `git show HEAD:plik | head -1` po commicie.
- [ ] Endpoint LFS i limity dostawcy sprawdzone przed dużą wysyłką.
- [ ] Klony: `git lfs pull` (lub `--include`), stałe filtry `lfs.fetchinclude/exclude` dla repozytoriów mediów.
- [ ] Wspólny magazyn `lfs.storage` w `/danaco-nexus/danaco-cache/konta/$USER/git-lfs/<projekt>` przy wielu klonach.
- [ ] Migracje historii tylko po uzgodnieniu; potem `reflog expire` + `gc`; zespół klonuje od nowa.
- [ ] `git lfs prune --dry-run` przed czyszczeniem; `git lfs fsck` po operacjach na historii.
- [ ] Próby w `$TMPDIR`, nie w repozytorium projektu.

## 10. Ścieżka nauki

1. **Mechanizm (15 min).** Przepisy 1–2: filtry, haki, `.gitattributes`, wskaźnik w historii
   (`git show HEAD:plik`), znaczniki `*`/`-` w `ls-files`.
2. **Praca z serwerem.** Przepisy 3–4: push, klon z `install --local`, `pull`; `git lfs env`.
3. **Duże repozytoria.** Przepisy 5–6, 11: częściowe pobieranie, wspólny magazyn, `prune`.
4. **Naprawy.** Przepis 7: kolejność `track`/`add`, `--renormalize`.
5. **Historia.** Przepisy 8–9: `migrate info/import/export`, `gc`, konsekwencje przepisania historii.
6. **Zespół.** Przepisy 12–13: haki `lefthook`, blokady i `lockable` na serwerze z LFS; polityka
   wzorców `track` w szablonie projektu i dokumentacji repozytorium.

## 11. Licencja

Git LFS — MIT. Format wskaźnika i protokół — otwarta specyfikacja. Dostawca magazynu (GitHub, GitLab,
własny serwer) ma własne limity i zasady niezależne od licencji klienta.
