---
name: dirname
description: "Zwraca katalog ze ścieżki pliku, czyli wszystko przed ostatnim ukośnikiem (uutils coreutils 0.10), dla kilku ścieżek w kilku wierszach. Używaj w skryptach, gdy trzeba założyć katalog nadrzędny pliku wynikowego (mkdir -p „dirname”), ustalić katalog, w którym leży skrypt albo plik wejściowy, lub rozdzielić ścieżkę na katalog i nazwę. Samą nazwę pliku daje basename, ścieżkę bezwzględną bez dowiązań realpath."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0266
  program: dirname
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# dirname

`dirname` (uutils coreutils 0.10.0) obcina ostatni element ścieżki. Działa na tekście: nie sprawdza
istnienia plików i nie rozwija dowiązań.

## Kiedy użyć, a kiedy innego programu

- Katalog nadrzędny pliku wynikowego: `mkdir -p "$(dirname "$wyjscie")"`.
- Katalog skryptu niezależnie od miejsca wywołania: `dirname "$(realpath "$0")"`.
- Sama nazwa pliku: `basename`; ścieżka bezwzględna: `realpath`; w pętlach bash: `${f%/*}`.

## Zachowanie

| Wywołanie | Wynik |
|---|---|
| `dirname /a/b/c.txt` | `/a/b` |
| `dirname plik` | `.` |
| `dirname a/b/` | `a` (końcowy ukośnik pomijany) |
| `dirname /a/b /c/d` | `/a` i `/c` w osobnych wierszach |

## Pułapki

- **`dirname "$0"` bywa `.`** (skrypt uruchomiony jako `bash skrypt.sh`) i nie rozwija dowiązań —
  katalog skryptu pewnie da `dirname "$(realpath "$0")"`.
- **`${f%/*}` dla ścieżki bez ukośnika zwraca samą nazwę**, a `dirname` zwraca `.` — w skryptach
  na dowolnych danych bezpieczniejszy jest `dirname`.
- Zawsze cudzysłów: `dirname -- "$sciezka"` (spacje, nazwy od `-`).

## Przepisy

### Katalog pliku i przypadki brzegowe

```bash przepis
dirname /srv/wyniki/raport.pdf
dirname plik.txt
dirname a/b/
# oczekiwane: /srv/wyniki
# oczekiwane: .
```

### Katalog nadrzędny przed zapisem pliku

```bash przepis
wyjscie="wyniki/2026/09/raport.txt"
mkdir -p "$(dirname -- "$wyjscie")" && echo tresc > "$wyjscie"
ls wyniki/2026/09
# oczekiwane: raport.txt
```

### Katalog skryptu wywołanego ścieżką względną

```bash przepis
mkdir -p narzedzia && printf '#!/bin/bash\ndirname "$(realpath "$0")"\n' > narzedzia/s.sh
bash narzedzia/s.sh | grep -c '/narzedzia$'
# oczekiwane: 1
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dirname` · danaco-id-0266 · plik `SKILL.md`
