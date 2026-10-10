---
name: pg-config
description: "Wypisuje ścieżki i parametry kompilacji przenośnej instalacji PostgreSQL 18.6 na serwerze: katalog programów (--bindir), plików rozszerzeń (--sharedir), modułów ładowanych (--pkglibdir), bibliotek (--libdir), makefile PGXS (--pgxs), opcje configure i flagi kompilatora. Używaj zawsze, gdy zlecenie brzmi: gdzie są pliki rozszerzeń i biblioteki PostgreSQL, jaką wersję i z jakimi opcjami (ICU, LZ4, ZSTD, LLVM) zbudowano serwer, jaką ścieżkę podać do pg_upgrade -B, czy da się skompilować rozszerzenie C albo psycopg2 ze źródeł. Wersję działającego klastra podaje psql SELECT version(), stan klastra pg_controldata."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0167
  program: pg_config
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# pg_config

`pg_config` (PostgreSQL 18.6) opisuje instalację, z której pochodzi: tę w
`/danaco-nexus/danaco-programs/serwery/postgresql` (pakiety Ubuntu rozpakowane bez apt, wywoływane przez
nakładki w `/danaco-nexus/danaco-programs/bin`). Nie łączy się z żadnym serwerem.

## Kiedy pg_config, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| ścieżki instalacji, opcje budowy, flagi kompilatora | `pg_config` |
| wersja działającego klastra | `psql -c 'SELECT version()'` |
| parametry katalogu danych (sumy kontrolne, segment WAL) | `pg_controldata` |
| katalog binariów nowej wersji dla aktualizacji | `pg_config --bindir` jako `pg_upgrade -B` |

## Składnia

```bash
pg_config [--bindir] [--sharedir] [--pkglibdir] [--libdir] [--pgxs] [--configure] [--version]
```

Bez opcji wypisuje wszystko w postaci `NAZWA = wartość`; z opcjami — same wartości, po jednej w wierszu,
w kolejności opcji.

| Opcja | Wartość na tym serwerze |
|---|---|
| `--bindir` | `/danaco-nexus/danaco-programs/serwery/postgresql/usr/lib/postgresql/18/bin` (prawdziwe binaria, bez nakładek) |
| `--sharedir` | `…/usr/share/postgresql/18` (pliki `extension/*.control` i `*.sql`) |
| `--pkglibdir` | `…/usr/lib/postgresql/18/lib` (moduły `.so`, np. `amcheck.so`) |
| `--libdir` | `…/usr/lib/x86_64-linux-gnu` (`libpq`, ICU) |
| `--includedir`, `--includedir-server` | ścieżki wypisane, ale katalogów nie ma |

## Zasady i pułapki

- Nagłówków nie ma (`--includedir`, `--includedir-server` wskazują nieistniejące katalogi), więc kompilacja
  rozszerzeń C przez PGXS i pakietów Pythona ze źródeł (`psycopg2`) się nie uda. Używaj kół binarnych
  (`psycopg[binary]`) albo gotowych rozszerzeń.
- Binaria z `--bindir` wymagają `LD_LIBRARY_PATH` z `--libdir` — nakładki w `bin/` ustawiają ją same; przy
  wywołaniu ścieżką bezwzględną ustaw ją ręcznie albo uruchamiaj przez `pg_upgrade`, który dziedziczy środowisko.
- Rozszerzenia spoza `--sharedir` (pgvector, PostGIS) wymagają `extension_control_path` w klastrze — skill `postgres`.
- `pg_config` opisuje tylko tę kopię; usługi serwera mają własny PostgreSQL i do nich te ścieżki nie pasują.

## Przepisy

Wersja, ścieżki i wywołanie binarium z `--bindir` z biblioteką z `--libdir`:

```bash przepis
pg_config --version
pg_config --bindir --sharedir --pkglibdir
pg_config --bindir --libdir > sciezki.txt
LD_LIBRARY_PATH="$(sed -n 2p sciezki.txt)" "$(sed -n 1p sciezki.txt)/postgres" --version
# oczekiwane: PostgreSQL 18.6
# oczekiwane: /danaco-nexus/danaco-programs/serwery/postgresql/usr/lib/postgresql/18/bin
# oczekiwane: postgres (PostgreSQL) 18.6
```

Opcje budowy i dostępne pliki rozszerzeń oraz modułów:

```bash przepis
pg_config --configure | tr ' ' '\n' | grep -E "^'--with-(icu|lz4|zstd|llvm)'$"
ls "$(pg_config --sharedir)/extension" | grep -x 'pg_stat_statements.control'
ls "$(pg_config --pkglibdir)" | grep -x 'amcheck.so'
# oczekiwane: '--with-icu'
# oczekiwane: '--with-zstd'
# oczekiwane: pg_stat_statements.control
# oczekiwane: amcheck.so
```

Brak nagłówków — kompilacja rozszerzeń C nie jest możliwa:

```bash przepis
pg_config --includedir --includedir-server > naglowki.txt
while read -r k; do
  [ -d "$k" ] && echo "jest: $k" || echo "brak katalogu: $k"
done < naglowki.txt
test -f "$(pg_config --pgxs)" && echo "pgxs.mk jest"
# oczekiwane: brak katalogu: /danaco-nexus/danaco-programs/serwery/postgresql/usr/include/postgresql
# oczekiwane: brak katalogu: /danaco-nexus/danaco-programs/serwery/postgresql/usr/include/postgresql/18/server
# oczekiwane: pgxs.mk jest
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-config` · danaco-id-0167 · plik `SKILL.md`
