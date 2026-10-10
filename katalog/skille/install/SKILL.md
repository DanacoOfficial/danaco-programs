---
name: install
description: "Kopiuje plik i od razu ustawia prawa (-m), zakłada brakujące katalogi docelowe (-D) albo tworzy same katalogi z prawami (-d) (uutils coreutils 0.10). Używaj przy wdrażaniu skryptu z prawem wykonywania do bin/, kopiowaniu pliku konfiguracyjnego albo z sekretami z prawami 600 lub 640 i zakładaniu katalogu z określonymi prawami jednym poleceniem. Zwykłą kopię z zachowaniem atrybutów robi cp -a, synchronizację drzew rsync, a samą zmianę praw chmod."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0286
  program: install
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# install

`install` (uutils coreutils 0.10.0) to kopia z ustawieniem praw w jednym kroku — bez okna, w którym
plik z sekretem leży chwilę z prawami z umask.

## Kiedy użyć, a kiedy innego programu

- Wdrożenie skryptu, konfiguracji, pliku z kluczem: `install -m … -D`.
- Kopia zachowująca czasy, dowiązania i prawa źródła: `cp -a`; drzewa: `rsync -a`.
- Zmiana praw istniejącego pliku: `chmod`.
- Na tym serwerze nie instaluj nic do `/usr`, `/opt` ani `/danaco-nexus/danaco-programs` bez polecenia
  właściciela — `install` służy tu do katalogów projektów i `$TMPDIR`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-m TRYB` | prawa pliku docelowego (domyślnie `755`) |
| `-D` | zakłada brakujące katalogi pośrednie celu (z prawami `755`) |
| `-d KATALOG…` | tylko tworzy katalogi, z `-m` prawami |
| `-o`, `-g` | właściciel i grupa — wymagają roota |
| `-v` | wypisuje każdą kopię |

## Pułapki

- **Domyślne prawa to 755**, także dla plików danych — konfigurację i sekrety kopiuj z `-m 640`/`-m 600`.
- **Bez `-D` brakujący katalog celu** kończy się `install: invalid target '…': No such file or directory`.
- Katalogi zakładane przez `-D` dostają `755` niezależnie od `-m` pliku.
- `install` nie zachowuje czasu modyfikacji źródła (plik dostaje czas kopiowania) — chyba że dodasz `-p`.
- `-C` pomija kopiowanie, gdy cel jest identyczny (czas celu się nie zmienia) — przydatne przy powtarzanych wdrożeniach.

## Przepisy

### Skrypt do bin/ z katalogami pośrednimi

```bash przepis
printf '#!/bin/sh\necho dziala\n' > kopia.sh
install -D -m 755 kopia.sh wdrozenie/bin/kopia
stat -c '%a %n' wdrozenie/bin/kopia wdrozenie/bin
wdrozenie/bin/kopia
# oczekiwane: 755 wdrozenie/bin/kopia
# oczekiwane: dziala
```

### Plik z sekretem od razu z prawami 600

```bash przepis
printf 'TOKEN=x\n' > zrodlo.env
install -m 600 zrodlo.env .env
stat -c %a .env
# oczekiwane: 600
```

### Katalog z prawami i brak -D

```bash przepis
touch zrodlo
install -d -m 750 dane
stat -c %a dane
install zrodlo nie/ma/celu 2>&1 || echo "kod=$?"
# oczekiwane: 750
# oczekiwane: kod=1
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `install` · danaco-id-0286 · plik `SKILL.md`
