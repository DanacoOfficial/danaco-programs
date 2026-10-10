---
name: zoekt-index
description: "Buduje indeks wyszukiwarki kodu Zoekt ze zwykłego katalogu plików, bez repozytorium git (zoekt-index): jeden shard *.zoekt na podany katalog, pomijanie katalogów -ignore_dirs, limit rozmiaru pliku -file_limit z wyjątkami -large_file, symbole przez ctags (CTAGS_COMMAND=/usr/bin/ctags). Używaj zawsze, gdy rozpakowane źródła, dokumentacja, kopia projektu bez .git albo katalog z wieloma projektami mają być przeszukiwane wielokrotnie programem zoekt lub przez zoekt-webserver, także gdy pada tylko „zaindeksuj ten katalog”. Repozytorium git indeksuje zoekt-git-index, archiwum tar zoekt-archive-index."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/zoekt-index), offline, bez okna; symbole wymagają /usr/bin/ctags (Universal Ctags 6.2.1); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0927
  program: zoekt-index
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "commit z go install, bez numeru wydania"
---

# zoekt-index — indeks Zoekt z katalogu plików

`zoekt-index -index KATALOG_INDEKSU ŚCIEŻKA…` przechodzi każdy podany katalog i zapisuje dla niego
shard `NAZWA_v16.00000.zoekt`. Nazwa ostatniego członu ścieżki staje się nazwą repozytorium
w wynikach (`zoekt -r`, filtr `repo:`). Indeks przeszukuje `zoekt -index_dir KATALOG_INDEKSU`.

## Kiedy sięgać, a kiedy po inny program

- Katalog bez `.git`: rozpakowane źródła, dokumentacja, kopia projektu, katalog danych tekstowych —
  `zoekt-index`.
- Repozytorium git (gałęzie, tylko zatwierdzone pliki, przebudowa przyrostowa) — `zoekt-git-index`.
- Archiwum `.tar`/`.tar.gz` (wydanie, `git archive`) bez rozpakowania — `zoekt-archive-index`.
- Jednorazowe szukanie bez indeksu — `rg`; indeks opłaca się dopiero przy wielu zapytaniach po
  dużym zbiorze.

## Sposób użycia

```bash przepis
mkdir -p zrodla/src zrodla/node_modules/x
printf 'def oblicz_vat(k):\n    return k\n\n\nclass Kalkulator:\n    pass\n' > zrodla/src/vat.py
printf 'oblicz_vat = 1\n' > zrodla/node_modules/x/i.js
CTAGS_COMMAND=/usr/bin/ctags zoekt-index -index idx -ignore_dirs .git,node_modules zrodla 2>&1 | tail -1
ls idx
zoekt -index_dir idx -r oblicz_vat
zoekt -index_dir idx 'sym:Kalkulator'
# oczekiwane: 1 files processed
# oczekiwane: zrodla_v16.00000.zoekt
# oczekiwane: zrodla/src/vat.py:1:def oblicz_vat(k):
# oczekiwane: src/vat.py:5:class Kalkulator:
```

`-ignore_dirs` **zastępuje** domyślną listę `.git,.hg,.svn` — dopisuj te katalogi samodzielnie.
Bez `CTAGS_COMMAND=/usr/bin/ctags` indeks powstaje, ale bez symboli (`sym:` nic nie zwróci).
`-require_ctags` przerywa indeksowanie, gdy ctags zawiedzie, zamiast po cichu pominąć symbole.

### Kilka projektów w jednym katalogu indeksu

```bash przepis
mkdir -p klient-a klient-b
printf 'ALFA_X = 1\n' > klient-a/a.py; printf 'BETA_X = 2\n' > klient-b/b.py
zoekt-index -index idx klient-a klient-b 2>/dev/null
ls idx | wc -l
zoekt -index_dir idx -r '_X' | sort
zoekt -index_dir idx -r '_X repo:klient-b'
# oczekiwane: 2
# oczekiwane: klient-a/a.py:1:ALFA_X = 1
# oczekiwane: klient-b/b.py:1:BETA_X = 2
```

Każda ścieżka daje osobny shard; ponowne indeksowanie tej samej ścieżki nadpisuje jej shard.
Przy setkach małych projektów scal shardy (`zoekt-merge-index`) albo dodaj `-shard_merging`.

### Duże pliki

```bash przepis
mkdir -p zrodla/dane
python3 -c "
with open('zrodla/dane/duzy.txt', 'w') as f:
    for i in range(160000): f.write('wiersz numer %d\n' % (i % 50))
    f.write('szukany_znacznik\n')"
zoekt-index -index idx zrodla 2>/dev/null
zoekt -index_dir idx -l szukany_znacznik | wc -l
zoekt-index -index idx2 -large_file 'dane/*.txt' zrodla 2>/dev/null
zoekt -index_dir idx2 -l szukany_znacznik
# oczekiwane: 0
# oczekiwane: dane/duzy.txt
```

Plik ponad `-file_limit` (domyślnie 2 MiB; tu 2,5 MB) jest pomijany bez ostrzeżenia. `-large_file`
przyjmuje glob względem indeksowanego katalogu (`dane/*.txt`; samo `*.txt` nie obejmie
podkatalogów), można go powtarzać. Alternatywa: wyższy `-file_limit` w bajtach.

## Opcje

| Opcja | Działanie |
|---|---|
| `-index KATALOG` | gdzie zapisać shardy — podawaj zawsze |
| `-ignore_dirs LISTA` | pomijane katalogi (zastępuje domyślne `.git,.hg,.svn`) |
| `-file_limit BAJTY`, `-large_file GLOB` | limit rozmiaru pliku i wyjątki |
| `-max_trigram_count N` | pliki z większą liczbą trygramów (zminifikowane JS) są pomijane; domyślnie 20000 |
| `-parallelism N` | równoległość (domyślnie 4) |
| `-disable_ctags`, `-require_ctags` | bez symboli / błąd, gdy ctags zawiedzie |
| `-shard_limit`, `-shard_merging`, `-shard_prefix_override` | podział na shardy, łączenie małych, własny prefiks nazwy |
| `-meta PLIK.json` | metadane repozytorium dołączone do shardu |

## Pułapki

- Bez `-index` shard trafia do **bieżącego katalogu** (sprawdzone: `zrodla_v16.00000.zoekt` obok
  źródeł), nie do `~/.zoekt`. Podawaj `-index` jawnie, najlepiej w `$TMPDIR` albo w katalogu danych
  projektu.
- Dwa katalogi o tej samej nazwie końcowej (`a/src`, `b/src`): w jednym wywołaniu program odmawia
  (`both use shard prefix "src"`, kod 1), a w dwóch osobnych drugi po cichu nadpisuje shard pierwszego.
  Rozróżnij je `-shard_prefix_override` albo indeksuj katalogi nadrzędne.
- Indeks nie śledzi zmian — po zmianach w plikach zbuduj go ponownie.
- Indeks zajmuje mniej więcej tyle co źródła; `rm` przenosi stare indeksy do kosza na dobę, więc przy
  dużych indeksach sprzątaj z rozwagą.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zoekt-index` · danaco-id-0927 · plik `SKILL.md`
