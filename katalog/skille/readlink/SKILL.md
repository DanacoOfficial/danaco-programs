---
name: readlink
description: "Pokazuje cel dowiązania symbolicznego, a z -f, -e albo -m pełną ścieżkę z rozwiniętymi wszystkimi dowiązaniami (uutils coreutils 0.10). Używaj, gdy trzeba sprawdzić, dokąd prowadzi symlink, jaki plik naprawdę uruchamia polecenie z PATH (nakładka w /danaco-nexus/danaco-programs/bin, binarka uutils, gnucp), ustalić ścieżkę bez dowiązań w skrypcie albo wykryć martwe dowiązanie. Ścieżkę względną między katalogami liczy realpath --relative-to, położenie polecenia w PATH which -a."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0333
  program: readlink
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# readlink

`readlink` (uutils coreutils 0.10.0) bez opcji wypisuje zapisany cel jednego dowiązania; z opcjami
kanonizuje całą ścieżkę.

## Kiedy użyć, a kiedy innego programu

- Cel dowiązania, prawdziwy plik programu: `readlink`, `readlink -f "$(command -v PROGRAM)"`.
- Ścieżka względna między katalogami, ścieżka bez rozwijania dowiązań: `realpath --relative-to`, `realpath -s`.
- Martwe dowiązania w drzewie: `find DRZEWO -xtype l`.

## Opcje

| Opcja | Zachowanie | Gdy czegoś brakuje |
|---|---|---|
| (brak) | cel jednego dowiązania, dosłownie | zwykły plik: pusto, kod 1 |
| `-f` | pełna ścieżka, wszystkie dowiązania rozwinięte | brak katalogu nadrzędnego: pusto, kod 1 |
| `-e` | jak `-f`, ale każdy element musi istnieć | martwe dowiązanie: kod 1 |
| `-m` | jak `-f` dla dowolnej ścieżki, także nieistniejącej | zawsze wynik |
| `-n`, `-z` | bez nowego wiersza / z bajtem zerowym | |

## Co uruchamia polecenie na tym serwerze (stan 10.10.2026)

| Polecenie | `readlink -f "$(command -v …)"` |
|---|---|
| `ls`, `stat`, `date`, `mkdir` … | `/usr/lib/cargo/bin/coreutils/…` (uutils) |
| `cp`, `mv` | `/usr/bin/gnucp`, `/usr/bin/gnumv` (GNU) |
| `rm` | `/danaco-nexus/danaco-programs/bin/rm` (nakładka kosza) |

## Pułapki

- **Bez opcji zwykły plik daje pusty wynik i kod 1** — w skryptach `-f` albo `-m`.
- **`-f` milczy (kod 1), gdy nie istnieje katalog nadrzędny** — dla ścieżek docelowych używaj `-m`.
- Wynik bez opcji jest dosłowny (często względny) — liczy się od katalogu dowiązania.

## Przepisy

### Cel dowiązania i pełna ścieżka

```bash przepis
mkdir -p wydania/w2 && ln -s wydania/w2 aktualne
readlink aktualne
readlink -f aktualne | grep -c '/wydania/w2$'
# oczekiwane: wydania/w2
# oczekiwane: 1
```

### Zwykły plik i martwe dowiązanie

```bash przepis
touch zwykly && ln -s nie-ma martwy
readlink zwykly || echo "zwykly-kod=$?"
readlink -e martwy || echo "martwy-kod=$?"
# oczekiwane: zwykly-kod=1
# oczekiwane: martwy-kod=1
```

### Ścieżka nieistniejąca z -m

```bash przepis
readlink -m /a/b/../c
# oczekiwane: /a/c
```

### Prawdziwy plik polecenia z PATH

```bash przepis
readlink -f "$(command -v ls)"
# oczekiwane: /usr/lib/cargo/bin/coreutils/ls
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `readlink` · danaco-id-0333 · plik `SKILL.md`
