---
name: zoekt-archive-index
description: "Buduje indeks wyszukiwarki kodu Zoekt z archiwum tar albo tar.gz — pliku lokalnego albo adresu URL wydania z GitHuba — bez klonowania repozytorium: nazwa repozytorium (-name), gałąź (-branch) i commit (-commit) opisujące wersję, obcięcie katalogu nadrzędnego (-strip_components), symbole przez ctags, limit pobierania. Używaj zawsze, gdy pada „przeszukaj kod tego wydania”, „zindeksuj paczkę źródeł tar.gz”, „indeks konkretnego commita z git archive”, „wyszukiwarka kodu bez klonowania historii”. Repozytorium git z gałęziami indeksuje zoekt-git-index, zwykły katalog zoekt-index, wyszukiwanie po indeksie zoekt."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/zoekt-archive-index, binarka z go install); archiwum z URL wymaga sieci; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0925
  program: zoekt-archive-index
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "commit z go install (bez numeru wydania)"
---

# zoekt-archive-index

Czyta archiwum strumieniowo (z dysku albo z sieci) i zapisuje jeden shard `NAZWA_v16.00000.zoekt`.
Archiwum nie ma historii ani gałęzi, więc wersję opisujesz sam: `-name` (nazwa repozytorium w
wynikach), `-branch` (wymagana) i opcjonalnie `-commit`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| binarka | z `go install`, bez numeru wydania |
| wymagane | archiwum, `-branch`, a `-name` albo `-url` |
| ctags | `CTAGS_COMMAND=/usr/bin/ctags` — bez tego indeks nie ma symboli |
| katalog indeksu | `-index KATALOG`; domyślny `~/.zoekt` jest zamknięty |

Kiedy co innego: repozytorium git z wieloma gałęziami i odświeżaniem — `zoekt-git-index`;
rozpakowany katalog — `zoekt-index`; wyszukiwanie — `zoekt` albo `zoekt-webserver`.

## Przepisy

Archiwum w układzie wydań GitHuba (ścieżki pod `sklep-1.0/`) tworzy `scripts/archiwum-wydania.sh`
i wypisuje skrót commita.

### Indeks wydania z obciętym katalogiem nadrzędnym

```bash przepis
C=$(bash "$SKILL_DIR/scripts/archiwum-wydania.sh" sklep-1.0.tar.gz)
CTAGS_COMMAND=/usr/bin/ctags zoekt-archive-index -index idx -name sklep -branch v1.0 -commit "$C" -strip_components 1 sklep-1.0.tar.gz 2>/dev/null
ls idx
zoekt -index_dir idx -r oblicz_vat
zoekt -index_dir idx -r 'sym:Kalkulator branch:v1.0'
# oczekiwane: sklep_v16.00000.zoekt
# oczekiwane: sklep/vat.py:1:def oblicz_vat(k):
# oczekiwane: sklep/vat.py:5:class Kalkulator:
```

`-branch` działa jak etykieta wersji: kilka wydań tego samego projektu w jednym katalogu indeksu
rozróżnisz filtrem `branch:`, jeśli każde ma inną nazwę (`-name sklep-1.0`, `-name sklep-1.1`).

### Bez obcięcia ścieżek

```bash przepis
bash "$SKILL_DIR/scripts/archiwum-wydania.sh" sklep-1.0.tar.gz >/dev/null
zoekt-archive-index -index idx -name sklep -branch main sklep-1.0.tar.gz 2>/dev/null
zoekt -index_dir idx -r -l oblicz_vat
# oczekiwane: sklep/sklep-1.0/vat.py
```

Archiwa z GitHuba i `git archive --prefix` mają katalog nadrzędny w każdej ścieżce —
`-strip_components 1` usuwa go, żeby ścieżki w wynikach zgadzały się z repozytorium.

### Brakujące parametry

```bash przepis
bash "$SKILL_DIR/scripts/archiwum-wydania.sh" a.tar.gz >/dev/null
zoekt-archive-index -index idx a.tar.gz 2>&1 | grep -o -- '-name or -url required' || true
zoekt-archive-index -index idx -name a a.tar.gz 2>&1 | grep -o -- '-branch required' || true
# oczekiwane: -name or -url required
# oczekiwane: -branch required
```

## Archiwum z sieci

```bash
CTAGS_COMMAND=/usr/bin/ctags zoekt-archive-index -index idx -name projekt -branch v2.3.0 \
  -strip_components 1 -download-limit-mbps 50 https://github.com/ORG/projekt/archive/refs/tags/v2.3.0.tar.gz
```

Z adresem URL `-name` można pominąć (zostanie wywiedziona z adresu), ale jawna nazwa daje
przewidywalne wyniki. `-download-limit-mbps` ogranicza pobieranie na współdzielonym łączu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `-name or -url required` | archiwum lokalne bez nazwy | `-name NAZWA` |
| `-branch required` | brak etykiety wersji | `-branch main` albo tag wydania |
| ścieżki z prefiksem `projekt-1.0/` | katalog nadrzędny archiwum | `-strip_components 1` |
| `sym:` nic nie zwraca | brak ctags | `CTAGS_COMMAND=/usr/bin/ctags` |
| `open …: no such file` przy archiwum z `git -C repo archive -o plik` | ścieżka `-o` liczona od katalogu repozytorium | podawaj ścieżkę bezwzględną |

## Pliki paczki

- `scripts/archiwum-wydania.sh` — uruchom, gdy potrzebujesz archiwum `tar.gz` w układzie wydań
  GitHuba do prób; na wyjściu podaje skrót commita do `-commit`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zoekt-archive-index` · danaco-id-0925 · plik `SKILL.md`
