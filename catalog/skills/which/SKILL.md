---
name: which
description: "Pokazuje, który plik zostanie uruchomiony dla polecenia z PATH; -a wypisuje wszystkie trafienia w kolejności PATH, -s tylko kod wyjścia (debianutils). Używaj, gdy trzeba ustalić, skąd pochodzi polecenie (nakładka /danaco-nexus/danaco-programs/bin czy /usr/bin), który z kilku python3 wygrywa, albo czy program jest zainstalowany. Nie widzi funkcji, aliasów ani poleceń wbudowanych powłoki (w sesji Claude find i grep są funkcjami) — do nich type -a albo command -v; cel nakładki rozwinie readlink -f."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0365
  program: which
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "debianutils (which.debianutils)"
---

# which

`which` (debianutils, `/usr/bin/which` → `which.debianutils`) przeszukuje katalogi z `PATH`. Na
serwerze `PATH` zaczyna się od `/danaco-nexus/danaco-programs/bin` (nakładki programów Danaco).

## Kiedy użyć, a kiedy innego programu

- Plik polecenia z PATH, wszystkie kopie: `which -a`.
- Sprawdzenie w skrypcie bash, czy polecenie istnieje (także wbudowane i funkcje): `command -v`.
- Czym naprawdę jest nazwa w bieżącej powłoce: `type -a` (funkcje, aliasy, wbudowane, pliki).
- Prawdziwy plik za nakładką lub dowiązaniem: `readlink -f "$(command -v NAZWA)"`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-a` | wszystkie trafienia w kolejności PATH |
| `-s` | bez wypisywania, tylko kod (0 znaleziono, 1 brak) |

## Pułapki

- **Funkcje powłoki są niewidoczne.** W sesji Danaco Code CLI `find` (bfs) i `grep` (ugrep) to funkcje:
  `which find` pokaże `/usr/bin/find` (GNU findutils), a uruchomi się funkcja. W skryptach i pomiarach
  pisz pełną ścieżkę albo sprawdź `type -a`.
- **Kolejność PATH.** `which -a python3` pokazuje kilka interpreterów (środowiska Danaco przed
  `/usr/bin`); wygrywa pierwszy.
- **Brak `--version`** — `which --version` kończy się `Illegal option`.
- Polecenie wbudowane (`cd`) nie ma pliku: `which cd` nic nie wypisuje, kod 1.

## Przepisy

### Nakładka Danaco przed /usr/bin

```bash przepis
which rm
which -a rm | tail -1
# oczekiwane: /danaco-nexus/danaco-programs/bin/rm
# oczekiwane: /bin/rm
```

### Brak programu i tryb cichy

```bash przepis
which -s nie-ma-takiego-polecenia || echo "kod=$?"
which -s ls && echo jest
# oczekiwane: kod=1
# oczekiwane: jest
```

### Wbudowane polecenie powłoki

```bash przepis
which cd || echo "which-kod=$?"
command -v cd
# oczekiwane: which-kod=1
# oczekiwane: cd
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `which` · danaco-id-0365 · plik `SKILL.md`
