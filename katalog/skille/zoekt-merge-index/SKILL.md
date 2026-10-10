---
name: zoekt-merge-index
description: "Scala wiele małych shardów indeksu Zoekt (po jednym na repozytorium) w jeden shard złożony compound-…_v17 i rozbija go z powrotem na shardy pojedynczych repozytoriów (explode); lista shardów z argumentów albo ze standardowego wejścia. Używaj zawsze, gdy katalog indeksu Zoekt ma setki lub tysiące małych shardów, wyszukiwanie albo start zoekt-webserver zwalnia od liczby plików, gdy pada „połącz shardy”, „za dużo plików indeksu”, „rozbij shard złożony”, „usuń jedno repozytorium z indeksu złożonego”. Indeks budują zoekt-git-index, zoekt-index i zoekt-archive-index, wyszukuje zoekt."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/zoekt-merge-index, binarka z go install), offline; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0928
  program: zoekt-merge-index
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "commit z go install (bez numeru wydania)"
---

# zoekt-merge-index

Każde repozytorium indeksowane przez `zoekt-git-index` czy `zoekt-index` daje własny shard.
Przy tysiącach małych repozytoriów narzut na plik (otwarcie, mapowanie, metadane) przeważa nad
samym wyszukiwaniem — shard złożony trzyma wiele repozytoriów w jednym pliku formatu v17.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenia | `merge SHARD…`, `merge -` (lista ze stdin), `explode SHARD_ZŁOŻONY` |
| wynik `merge` | `compound-<skrót>_v17.00000.zoekt`; **pliki wejściowe są usuwane** |
| wynik `explode` | shardy `NAZWA_v16.00000.zoekt`; shard złożony jest usuwany |

Kiedy co innego: kilka czy kilkadziesiąt repozytoriów — osobne shardy w jednym `-index_dir`
wystarczą; budowa indeksu — `zoekt-git-index`, `zoekt-index`, `zoekt-archive-index`;
wyszukiwanie — `zoekt`, `zoekt-webserver`.

## Przepisy

Dwa repozytoria zindeksowane w osobnych shardach tworzy `scripts/shardy-probne.sh`.

### Scalenie i wyszukiwanie w shardzie złożonym

```bash przepis
bash "$SKILL_DIR/scripts/shardy-probne.sh" idx >/dev/null
zoekt-merge-index merge idx/*.zoekt >/dev/null 2>&1
ls idx | sed 's/compound-[0-9a-f]*_/compound-SKROT_/'
zoekt -index_dir idx -r 'alfa or beta'
# oczekiwane: compound-SKROT_v17.00000.zoekt
# oczekiwane: alfa/alfa.py:1:def alfa():
# oczekiwane: beta/beta.py:1:def beta():
```

Po scaleniu zostaje jeden plik — shardy `alfa_v16` i `beta_v16` zniknęły. Filtr `repo:` działa
w shardzie złożonym tak samo jak w osobnych.

### Rozbicie z powrotem

```bash przepis
bash "$SKILL_DIR/scripts/shardy-probne.sh" idx >/dev/null
zoekt-merge-index merge idx/*.zoekt >/dev/null 2>&1
zoekt-merge-index explode idx/compound-*.zoekt >/dev/null 2>&1
ls idx
# oczekiwane: alfa_v16.00000.zoekt
# oczekiwane: beta_v16.00000.zoekt
```

`explode` przydaje się, gdy jedno repozytorium trzeba usunąć z indeksu albo zastąpić: rozbij,
usuń jego shard, scal resztę ponownie.

### Lista ze standardowego wejścia i ponowne indeksowanie

```bash przepis
bash "$SKILL_DIR/scripts/shardy-probne.sh" idx >/dev/null
ls idx/*.zoekt | zoekt-merge-index merge - >/dev/null 2>&1
zoekt-git-index -index idx alfa 2>/dev/null
ls idx | wc -l
zoekt -index_dir idx alfa | wc -l
# oczekiwane: 1
```

`merge -` czyta ścieżki z wejścia — przy tysiącach shardów omija limit długości wiersza
poleceń. Ponowne uruchomienie `zoekt-git-index` dla repozytorium bez nowych commitów rozpoznaje je
w shardzie złożonym i nie tworzy duplikatu.

## Kiedy scalać

- Scalaj shardy małych, rzadko zmienianych repozytoriów; duże i często zmieniane trzymaj osobno,
  bo każda zmiana jednego repozytorium w shardzie złożonym wymaga rozbicia i ponownego scalenia.
- Scalaj kopię katalogu indeksu albo miej możliwość jego przebudowy — `merge` usuwa wejście.
- Shard złożony ma format v17: czytaj go tą samą wersją `zoekt` i `zoekt-webserver`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zniknęły shardy repozytoriów | `merge` usuwa pliki wejściowe | to zamierzone; kopia przed scaleniem |
| `argument list too long` | tysiące ścieżek w argumentach | `ls … \| zoekt-merge-index merge -` |
| stary kod repozytorium w wynikach po zmianie | repozytorium w shardzie złożonym | `explode`, przebudowa shardu repozytorium, ponowne `merge` |

## Pliki paczki

- `scripts/shardy-probne.sh` — uruchom, gdy potrzebujesz katalogu indeksu z dwoma osobnymi
  shardami (repozytoria `alfa` i `beta`) do prób scalania.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zoekt-merge-index` · danaco-id-0928 · plik `SKILL.md`
