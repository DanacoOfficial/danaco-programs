---
name: zoekt-git-index
description: "Buduje indeks wyszukiwarki kodu Zoekt z repozytorium git: wybrane gałęzie w jednym shardzie (-branches), tylko zatwierdzone pliki, odświeżanie przyrostowe (bez zmian w repozytorium nic nie robi), symbole przez ctags do zapytań sym:, pomijanie plików ponad 2 MB. Używaj zawsze, gdy repozytorium klienta albo kilka repozytoriów ma być przeszukiwanych wiele razy programem zoekt lub przez zoekt-webserver, gdy pada „przeszukaj gałęzie main i dev naraz”, „odśwież indeks kodu po nowych commitach”, „zbuduj wyszukiwarkę kodu dla zespołu”. Zwykły katalog indeksuje zoekt-index, archiwum tar zoekt-archive-index, jednorazowe szukanie rg."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/zoekt-git-index, binarka z go install), offline dla repozytoriów lokalnych; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0926
  program: zoekt-git-index
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "commit z go install (bez numeru wydania)"
---

# zoekt-git-index

Czyta drzewa wskazanych gałęzi bezpośrednio z obiektów gita (nie z katalogu roboczego) i zapisuje
shard `NAZWA_v16.00000.zoekt`, w którym każdy plik zna gałęzie, w jakich występuje. Plik
identyczny w kilku gałęziach jest indeksowany raz. Przy ponownym uruchomieniu porównuje commity
gałęzi z zapisanymi w shardzie i bez zmian nic nie przebudowuje.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| binarka | z `go install`, bez numeru wydania |
| ctags | `CTAGS_COMMAND=/usr/bin/ctags` (Universal Ctags) — bez tego indeks nie ma symboli |
| katalog indeksu | podawaj `-index KATALOG`; domyślny `~/.zoekt` jest zamknięty |
| czas | małe repozytorium poniżej 0,5 s |

Kiedy co innego: katalog bez gita — `zoekt-index`; archiwum tar lub wydanie z GitHuba —
`zoekt-archive-index`; wyszukiwanie po indeksie — `zoekt`, przez przeglądarkę lub API —
`zoekt-webserver`; scalanie wielu małych shardów — `zoekt-merge-index`; jednorazowe szukanie — `rg`.

## Przepisy

Repozytorium z gałęziami `main` i `dev` oraz niezatwierdzonym plikiem tworzy
`scripts/repo-dwie-galezie.sh`.

### Dwie gałęzie w jednym indeksie

```bash przepis
bash "$SKILL_DIR/scripts/repo-dwie-galezie.sh" repo >/dev/null
CTAGS_COMMAND=/usr/bin/ctags zoekt-git-index -index idx -branches main,dev repo 2>/dev/null
ls idx
zoekt -index_dir idx -r 'rabat'
zoekt -index_dir idx 'rabat branch:main' | wc -l
zoekt -index_dir idx -r 'sym:Kalkulator'
zoekt -index_dir idx -l roboczy | wc -l
# oczekiwane: repo_v16.00000.zoekt
# oczekiwane: repo/rabat.py:1:def rabat(k):
# oczekiwane: 0
# oczekiwane: repo/vat.py:5:class Kalkulator:
```

`rabat` istnieje tylko w `dev`, więc filtr `branch:main` go nie zwraca. `roboczy.py` nie jest
zatwierdzony i nie trafia do indeksu — indeks odzwierciedla historię, nie katalog roboczy.

### Odświeżanie przyrostowe

```bash przepis
bash "$SKILL_DIR/scripts/repo-dwie-galezie.sh" repo >/dev/null
zoekt-git-index -index idx -branches main,dev repo 2>&1 | grep -c 'finished shard'
zoekt-git-index -index idx -branches main,dev repo 2>&1 | grep -c 'finished shard' || true
git -C repo add roboczy.py && git -C repo -c user.name=Ala -c user.email=ala@example.com commit -qm roboczy
zoekt-git-index -index idx -branches main,dev repo 2>&1 | grep -c 'finished shard'
zoekt -index_dir idx -l roboczy
# oczekiwane: 1
# oczekiwane: 0
# oczekiwane: roboczy.py
```

Uruchamiaj indeks z harmonogramu po każdym `git fetch`; bez nowych commitów kosztuje tylko
porównanie odwołań.

### Domyślna gałąź i brakująca gałąź

```bash przepis
bash "$SKILL_DIR/scripts/repo-dwie-galezie.sh" repo >/dev/null
zoekt-git-index -index tylko-head repo 2>/dev/null
zoekt -index_dir tylko-head -l rabat | wc -l
zoekt-git-index -index idx -branches main,nieistnieje repo >/dev/null 2>&1 || echo "brak galezi kod=$?"
zoekt-git-index -index idx -allow_missing_branches -branches main,nieistnieje repo 2>/dev/null && ls idx
# oczekiwane: 0
# oczekiwane: brak galezi kod=1
# oczekiwane: repo_v16.00000.zoekt
```

Bez `-branches` indeksowany jest tylko `HEAD`. Nieistniejąca gałąź przerywa indeks kodem 1
(„reference not found”); `-allow_missing_branches` pomija ją, co przydaje się przy wspólnej
liście gałęzi dla wielu repozytoriów.

## Opcje

| Opcja | Działanie |
|---|---|
| `-index KATALOG` | katalog shardów — podawaj zawsze |
| `-branches a,b` | gałęzie do indeksu (domyślnie `HEAD`) |
| `-allow_missing_branches` | pomiń gałęzie, których nie ma |
| `-submodules` | indeksuj podmoduły |
| `-file_limit N`, `-large_file WZORZEC` | limit rozmiaru pliku (2 MiB) i wyjątki |
| `-require_ctags`, `-disable_ctags` | przerwij bez ctags / pomiń symbole |
| `-parallelism N` | liczba wątków — na serwerze najwyżej 4 |
| `-delta` | indeks przyrostowy na poziomie plików (eksperymentalny) |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zapis do `~/.zoekt` odrzucony | brak `-index` | `-index KATALOG` |
| `sym:` nic nie zwraca | indeks bez ctags | `CTAGS_COMMAND=/usr/bin/ctags` |
| nowego pliku nie ma w wynikach | plik niezatwierdzony albo indeks nieodświeżony | commit i ponowne uruchomienie |
| `reference not found`, kod 1 | gałąź z `-branches` nie istnieje | `-allow_missing_branches` |
| brak dużych plików w wynikach | limit 2 MiB | `-large_file 'dane/*.sql'` |

## Pliki paczki

- `scripts/repo-dwie-galezie.sh` — uruchom, gdy potrzebujesz repozytorium do prób z gałęziami
  `main` i `dev` oraz niezatwierdzonym plikiem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zoekt-git-index` · danaco-id-0926 · plik `SKILL.md`
