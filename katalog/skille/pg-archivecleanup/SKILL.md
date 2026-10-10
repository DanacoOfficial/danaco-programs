---
name: pg-archivecleanup
description: "Usuwa z archiwum WAL PostgreSQL 18.6 segmenty starsze niż wskazany plik WAL albo plik historii kopii .backup (granica z ostatniej potrzebnej kopii bazowej); -n tylko wypisuje pliki do usunięcia, -x obsługuje archiwa skompresowane (.gz, .zst), -b usuwa też pliki historii kopii; działa ręcznie albo jako archive_cleanup_command repliki. Używaj zawsze, gdy zlecenie brzmi: archiwum WAL zajmuje za dużo miejsca, usuń WAL starsze niż ostatnia kopia bazowa, ustaw sprzątanie archiwum na replice, albo gdy pg_archivecleanup nie usuwa żadnego pliku lub zgłasza invalid file name argument. Archiwum zapisuje pg_receivewal, kopie bazowe pg_basebackup, treść segmentu pokazuje pg_waldump."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0163
  program: pg_archivecleanup
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# pg_archivecleanup

`pg_archivecleanup` (PostgreSQL 18.6) porównuje nazwy plików w katalogu archiwum WAL z podaną granicą i usuwa
wszystkie segmenty, które są od niej starsze (ta sama oś czasu, mniejszy numer). Nie łączy się z serwerem —
działa wyłącznie na nazwach plików, więc jest szybki, ale bezlitosny: pliki znikają od razu, bez kosza.

## Kiedy pg_archivecleanup, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| sprzątanie archiwum WAL do granicy ostatniej potrzebnej kopii | `pg_archivecleanup` |
| sprzątanie archiwum na replice po każdym punkcie restartu | `archive_cleanup_command = 'pg_archivecleanup KATALOG %r'` |
| zapis archiwum WAL | `pg_receivewal` albo `archive_command` |
| nowa kopia bazowa (przesuwa granicę) | `pg_basebackup` |
| co zawiera segment przed usunięciem | `pg_waldump` |

## Składnia

```bash
pg_archivecleanup -n KATALOG_ARCHIWUM PLIK_GRANICZNY      # tylko lista do usunięcia
pg_archivecleanup -d KATALOG_ARCHIWUM PLIK_GRANICZNY      # usuwa, wypisując każdy plik
```

| Opcja | Znaczenie |
|---|---|
| `-n` | na sucho: wypisz ścieżki, nic nie usuwaj |
| `-d` | komunikaty o każdym usuwanym i zachowanym pliku |
| `-x .gz` | zdejmij to rozszerzenie przed porównaniem nazw (archiwa skompresowane) |
| `-b` | usuwaj także pliki historii kopii `*.backup` starsze od granicy |

Plik graniczny to nazwa segmentu (`000000010000000000000010`) albo pliku historii kopii
(`000000010000000000000010.00000028.backup`, powstaje w archiwum przy `pg_basebackup`); sam plik graniczny
i nowsze zostają.

## Zasady i pułapki

- Pliki są usuwane natychmiast, z pominięciem kosza serwera. Zawsze najpierw `-n`, sprawdź listę, potem
  właściwe wywołanie. Usunięty WAL uniemożliwia odtwarzanie na punkt w czasie sprzed granicy.
- Granicę bierz z **najstarszej** kopii bazowej, którą chcesz zachować (jej plik `.backup` albo
  `START WAL LOCATION` z `backup_label`), nie z najnowszej.
- Podaj samą nazwę pliku, nie ścieżkę: pełna ścieżka kończy się `invalid file name argument`.
- Archiwum skompresowane bez `-x` nie pasuje do wzorca i program po cichu nic nie usuwa (kod 0).
- Bez `-b` pliki `.backup` zostają w archiwum; to drobne pliki, ale przy długiej historii warto je sprzątać.
- Nie używaj go do katalogu `pg_wal` działającego klastra — tym zarządza serwer (`max_wal_size`, sloty).

## Przepisy

Przepisy pracują na archiwum z pustymi plikami o nazwach segmentów, bez serwera.

Granica z pliku historii kopii: podgląd na sucho, potem usunięcie z komunikatami:

```bash przepis
mkdir arch
for i in 1 2 3 4 5; do : > "arch/00000001000000000000000$i"; done
: > arch/000000010000000000000004.00000028.backup
pg_archivecleanup -n arch 000000010000000000000004.00000028.backup | sort
pg_archivecleanup -d arch 000000010000000000000004.00000028.backup 2>&1 | grep -c 'removing file'
echo "zostalo: $(ls arch | tr '\n' ' ')"
# oczekiwane: arch/000000010000000000000001
# oczekiwane: arch/000000010000000000000003
# oczekiwane: 3
# oczekiwane: zostalo: 000000010000000000000004 000000010000000000000004.00000028.backup 000000010000000000000005
```

Archiwum skompresowane wymaga `-x`, a pełna ścieżka granicy jest odrzucana:

```bash przepis
mkdir gz
for i in 1 2 3; do : > "gz/00000001000000000000000$i.gz"; done
echo "bez -x: $(pg_archivecleanup -n gz 000000010000000000000003 | wc -l)"
pg_archivecleanup -n -x .gz gz 000000010000000000000003.gz | sort
{ pg_archivecleanup -n gz "$PWD/gz/000000010000000000000003.gz" 2>&1 || true; } | grep -o 'invalid file name argument'
# oczekiwane: bez -x: 0
# oczekiwane: gz/000000010000000000000002.gz
# oczekiwane: invalid file name argument
```

Pliki historii kopii (`.backup`) usuwane tylko z `-b`:

```bash przepis
mkdir arch
for i in 2 3 4; do : > "arch/00000001000000000000000$i"; done
: > arch/000000010000000000000003.00000060.backup
echo "bez -b: $(pg_archivecleanup -n arch 000000010000000000000004 | grep -c '\.backup')"
echo "z -b: $(pg_archivecleanup -n -b arch 000000010000000000000004 | grep -c '\.backup')"
# oczekiwane: bez -b: 0
# oczekiwane: z -b: 1
```

Sprzątanie archiwum projektu po nowej kopii bazowej (ilustracja, wartości ze zlecenia):

```bash
A=/danaco-nexus/danaco-projects/sklep/archiwum-wal
pg_archivecleanup -n "$A" 000000010000000000000010.00000028.backup
pg_archivecleanup -d "$A" 000000010000000000000010.00000028.backup
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-archivecleanup` · danaco-id-0163 · plik `SKILL.md`
