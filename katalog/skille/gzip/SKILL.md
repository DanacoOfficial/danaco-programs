---
name: gzip
description: "Kompresuje pojedyncze pliki i strumienie do formatu .gz (gzip 1.14): -1 szybko do -9 najmocniej, -k zostawia oryginał, -c na standardowe wyjście, -t test integralności, -l stopień kompresji, -n bez nazwy i czasu (archiwa odtwarzalne), -d rozpakowanie. Używaj przy kompresji zrzutu bazy albo dużego dziennika, kompresji w potoku (pg_dump | gzip), pliku .gz wymaganego przez inny program i sprawdzeniu, czy pobrany .gz jest cały. Katalog do jednego pliku pakuje tar -czf, mocniej i szybciej kompresuje zstd, wielowątkowo pigz."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0276
  program: gzip
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "1.14"
---

# gzip

`gzip` 1.14 kompresuje każdy plik osobno (`plik` → `plik.gz`). Rozpakowanie: `gzip -d` albo `gunzip`,
podgląd: `zcat`.

## Kiedy użyć, a kiedy innego programu

- Jeden plik lub strumień do `.gz` (zrzuty, dzienniki, potoki): `gzip`; wielowątkowo ten sam format: `pigz`.
- Katalog do jednego archiwum: `tar -czf` (albo `tar --zstd`).
- Lepszy stosunek rozmiaru do czasu: `zstd` (`-3` szybko, `-19` mocno); najmniejszy plik: `xz`.
- Archiwum dla klienta na Windows: `zip` albo `7z a -tzip`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-k` | zostawia plik źródłowy |
| `-c` | wynik na standardowe wyjście (`gzip -c plik > plik.gz`) |
| `-1` … `-9` | poziom (domyślnie 6; 9 daje zwykle niecały 1% mniej) |
| `-t` | test integralności (kod 1 przy uszkodzeniu) |
| `-l` | rozmiar przed i po, stopień kompresji |
| `-n` | bez nazwy i czasu w nagłówku — ten sam wynik przy każdym przebiegu |
| `-r` | rekursywnie każdy plik osobno (nie jedno archiwum) |

## Pułapki

- **Bez `-k` gzip usuwa plik źródłowy sam**, z pominięciem kosza `rm` — przy ważnych danych `-k` albo `-c`.
- **`-r` nie tworzy archiwum** — każdy plik dostaje własne `.gz`; katalog pakuj `tar -czf`.
- **`-l` dla plików powyżej 4 GiB** pokazuje błędny rozmiar (pole 32-bitowe) — licz `zcat plik.gz | wc -c`.
- **Już skompresowane dane** (JPEG, MP4, PDF, ZIP) prawie się nie zmniejszą.
- `-t` wykrywa uszkodzenie (CRC, obcięcie), nie podmianę — do tego suma od dostawcy (`sha256sum`).

## Przepisy

### Kompresja z zachowaniem oryginału i test

```bash przepis
seq 1 5000 > dziennik.log
gzip -k -9 dziennik.log
ls dziennik.log*
gzip -t dziennik.log.gz && echo calosc-ok
# oczekiwane: dziennik.log.gz
# oczekiwane: calosc-ok
```

### Obcięty plik wykryty przez -t

```bash przepis
seq 1 5000 | gzip -c > pelny.gz
head -c 100 pelny.gz > obciety.gz
gzip -t obciety.gz 2>&1 || echo "kod=$?"
# oczekiwane: unexpected end of file
# oczekiwane: kod=1
```

### Kompresja w potoku i wynik odtwarzalny

```bash przepis
seq 1 1000 | gzip -n -c > a.gz
sleep 1
seq 1 1000 | gzip -n -c > b.gz
cmp a.gz b.gz && echo identyczne
zcat a.gz | wc -l
# oczekiwane: identyczne
# oczekiwane: 1000
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gzip` · danaco-id-0276 · plik `SKILL.md`
