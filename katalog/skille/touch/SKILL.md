---
name: touch
description: "Tworzy pusty plik albo ustawia czas modyfikacji i dostępu istniejącego pliku (uutils coreutils 0.10): -d i -t na wybraną datę, -r jak w innym pliku, -c bez tworzenia, -m tylko modyfikacja. Używaj przy zleceniach: utwórz plik znacznika (.gotowe), ustaw datę pliku, skopiuj czas z innego pliku, wymuś przebudowę w make, znajdź pliki nowsze od znacznika, a także gdy godzina ustawiona przez touch wychodzi przesunięta. Katalogi zakłada mkdir -p, rozmiar pliku zmienia truncate."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0353
  program: touch
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# touch

`touch` (uutils coreutils 0.10.0) tworzy pusty plik albo zmienia jego czasy. Zegar serwera działa w UTC.

## Kiedy użyć, a kiedy innego programu

- Pusty plik znacznika, odświeżenie czasu, ustawienie daty: `touch`.
- Katalog: `mkdir -p` (touch nie tworzy katalogów pośrednich — `touch a/b` bez `a` kończy się błędem).
- Plik o zadanym rozmiarze: `truncate -s`; plik z treścią: `printf … > plik`.
- Odczyt czasów: `stat -c '%y %n'`; kopia z zachowaniem czasów: `cp -a`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-c` | nie tworzy brakujących plików (tylko zmiana czasu) |
| `-d DATA` | data opisowa: `'2026-09-01 12:00'`, `'2026-09-01T12:00:00+02:00'`, `@1788264000`, `yesterday` |
| `-t RRRRMMDDggmm` | data cyfrowa, np. `202609011200` |
| `-r WZORZEC` | czasy jak w pliku wzorcowym |
| `-m` / `-a` | zmienia tylko czas modyfikacji / tylko dostępu |

## Pułapki

- **Literówka tworzy nowy plik.** Do samej zmiany czasu zawsze `-c`.
- **Strefa.** Bez strefy data jest w UTC. Przesunięcie po spacji (`'2026-09-01 12:00 +0200'`) uutils
  po cichu pomija — wynik 12:00 UTC. Działają: `TZ=Europe/Warsaw touch -d '2026-09-01 12:00'`
  i zapis ISO `'2026-09-01T12:00:00+02:00'` (oba dają 10:00 UTC).
- **Tylko angielskie słowa** w `-d`: `yesterday` działa, `wczoraj` → `Unable to parse date`.
- **Domyślnie zmieniają się oba czasy** (dostęp i modyfikacja); `ctime` zawsze ustawia jądro.
- Czas modyfikacji ustawiony ręcznie nie dowodzi daty powstania pliku — opisz to w raporcie.

## Przepisy

### Plik pusty i -c bez tworzenia

```bash przepis
touch nowy.txt
touch -c brak.txt
[ -e nowy.txt ] && [ ! -s nowy.txt ] && [ ! -e brak.txt ] && echo pusty-utworzony-brak-nie
# oczekiwane: pusty-utworzony-brak-nie
```

### Data w czasie polskim zapisana jako UTC

```bash przepis
touch -d '2026-09-01T12:00:00+02:00' a.txt
TZ=Europe/Warsaw touch -d '2026-09-01 12:00' b.txt
stat -c '%y' a.txt b.txt | sort -u
# oczekiwane: 2026-09-01 10:00:00.000000000 +0000
```

### Kopiowanie czasu i tylko modyfikacja

```bash przepis
touch -t 202001011000 wzorzec.txt
touch -r wzorzec.txt kopia.txt
touch -m -d '2026-02-02 00:00' kopia.txt
stat -c '%x | %y' kopia.txt
# oczekiwane: 2020-01-01 10:00:00.000000000 +0000 | 2026-02-02 00:00:00.000000000 +0000
```

### Pliki zmienione po znaczniku

```bash przepis
touch -d '2020-01-01' znacznik
touch -d '2019-01-01' stary.txt
touch nowy.txt
find . -newer znacznik -type f
# oczekiwane: ./nowy.txt
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `touch` · danaco-id-0353 · plik `SKILL.md`
