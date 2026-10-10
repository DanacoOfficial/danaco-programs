---
name: basename
description: "Wycina ze ścieżki samą nazwę pliku i opcjonalnie rozszerzenie (uutils coreutils 0.10): basename raport.pdf .pdf, -a dla wielu ścieżek, -s rozszerzenie dla wszystkich. Używaj w skryptach i pętlach, gdy trzeba zbudować nazwę pliku wynikowego z nazwy wejściowej (skan.jpg na skan.pdf), wypisać nazwy plików bez katalogów albo usunąć rozszerzenie. Katalog ze ścieżki zwraca dirname, ścieżkę bezwzględną realpath; w gorących pętlach szybsze są rozwinięcia bash."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0250
  program: basename
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# basename

`basename` (uutils coreutils 0.10.0) zwraca ostatni element ścieżki, opcjonalnie bez przyrostka.
Działa na tekście — nie sprawdza, czy plik istnieje.

## Kiedy użyć, a kiedy innego programu

- Nazwa pliku wynikowego z nazwy wejściowej: `"$(basename "$f" .jpg).pdf"`.
- Katalog ze ścieżki: `dirname`; ścieżka bezwzględna bez dowiązań: `realpath`.
- Tysiące plików w pętli: rozwinięcia bash `${f##*/}` (nazwa) i `${f%.jpg}` (bez rozszerzenia) —
  bez uruchamiania procesu na każdy plik.

## Opcje i zachowanie

| Wywołanie | Wynik |
|---|---|
| `basename /a/b/raport.pdf .pdf` | `raport` |
| `basename -a /x/a.txt /y/b.txt` | `a.txt` i `b.txt` w osobnych wierszach |
| `basename -s .txt /x/a.txt /y/b.txt` | `a` i `b` (`-s` włącza też `-a`) |
| `basename a/b/` | `b` (końcowy ukośnik pomijany) |
| `basename -z …` | wynik zakończony bajtem zerowym (do `xargs -0`) |

## Pułapki

- **Drugi argument to przyrostek**, nie druga ścieżka: `basename a.txt b.txt` szuka przyrostka `b.txt`.
  Dla wielu ścieżek `-a` albo `-s`.
- **Cudzysłów i `--`.** Nazwy ze spacjami i zaczynające się od `-`: `basename -- "$f"`.
- Przyrostek jest usuwany tylko, gdy nie stanowi całej nazwy: `basename .pdf .pdf` daje `.pdf`.

## Przepisy

### Nazwa bez rozszerzenia

```bash przepis
basename /srv/wyniki/raport.pdf .pdf
# oczekiwane: raport
```

### Wiele ścieżek z jednym przyrostkiem

```bash przepis
basename -s .jpg skany/a.jpg skany/b.jpg | paste -sd,
# oczekiwane: a,b
```

### Pętla: nazwy plików wynikowych

```bash przepis
mkdir skany && touch "skany/strona 1.jpg" skany/strona-2.jpg
for f in skany/*.jpg; do echo "$(basename -- "$f" .jpg).pdf"; done
# oczekiwane: strona 1.pdf
# oczekiwane: strona-2.pdf
```

### Rozwinięcie bash zamiast procesu

```bash przepis
f=/dane/klient/faktura.xml
echo "${f##*/}" "$(basename "$f")"
# oczekiwane: faktura.xml faktura.xml
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `basename` · danaco-id-0250 · plik `SKILL.md`
