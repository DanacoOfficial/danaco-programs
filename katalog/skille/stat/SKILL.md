---
name: stat
description: "Wypisuje metadane pliku: prawa, właściciela, rozmiar, typ, i-węzeł, liczbę dowiązań oraz czasy dostępu, modyfikacji, zmiany i utworzenia; -c albo --printf z formatem (%a %U:%G %s %Y) daje pojedyncze wartości do skryptu, -L metadane celu dowiązania, -f dane systemu plików (uutils coreutils 0.10). Używaj, gdy trzeba sprawdzić prawa i właściciela pliku, kiedy plik zmieniono, rozmiar w bajtach w skrypcie, który plik jest nowszy, czy to dowiązanie, albo zdiagnozować „Permission denied”. Rozmiar katalogów liczy du, listę plików pokazuje ls -l, ACL getfacl."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0342
  program: stat
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# stat

`stat` (uutils coreutils 0.10.0) bez opcji wypisuje pełny opis pliku; z formatem — wybrane pola.
Niczego nie zmienia.

## Kiedy użyć, a kiedy innego programu

- Pojedyncze wartości metadanych w skrypcie (rozmiar, prawa, czas): `stat -c`.
- Przegląd wielu plików dla człowieka: `ls -l`; zajętość katalogów: `du`.
- ACL: `getfacl -p`; prawa wszystkich katalogów na ścieżce: `namei -l`.
- Niezmienność treści: `sha256sum` — czasy można ustawić dowolnie (`touch -d`).

## Najczęstsze pola formatu

| Pole | Znaczenie |
|---|---|
| `%a`, `%A` | prawa ósemkowo (`640`), tekstowo (`-rw-r-----`) |
| `%U:%G` | właściciel i grupa |
| `%s` | rozmiar w bajtach (logiczny) |
| `%F` | typ: `regular file`, `directory`, `symbolic link` |
| `%h`, `%i` | liczba dowiązań twardych, numer i-węzła |
| `%y`, `%Y` | czas modyfikacji: czytelny z nanosekundami, sekundy od epoki |
| `%x`, `%z`, `%w` | czas dostępu, zmiany metadanych, utworzenia |
| `%n` | nazwa |

## Pułapki

- **`-c` nie interpretuje `\n`** (`stat -c '%s\n'` wypisze `3\n`) — formaty z sekwencjami przez
  `--printf`, który z kolei nie dodaje końca wiersza.
- **Dowiązanie pokazuje samo siebie** (rozmiar = długość ścieżki celu); metadane celu daje `-L`.
- **Porównuj czasy jako `%Y`** (liczby), nie tekst `%y`; strefa serwera to UTC.
- **`stat -f -c %T` dla ext4 wypisuje `ext2/ext3`** — typ systemu plików bierz z `findmnt -no FSTYPE -T`.
- Przy kilku plikach brak jednego daje kod 1, a pozostałe są wypisane — sprawdzaj kod wyjścia.

## Przepisy

### Prawa, właściciel i rozmiar w jednym wierszu

```bash przepis
printf abc > plik.txt && chmod 640 plik.txt
stat -c '%a %A %s %n' plik.txt
# oczekiwane: 640 -rw-r----- 3 plik.txt
```

### Dowiązanie i jego cel

```bash przepis
printf abc > plik.txt && ln -s plik.txt link
stat -c '%F %s' link
stat -L -c '%F %s' link
# oczekiwane: symbolic link 8
# oczekiwane: regular file 3
```

### Który plik nowszy

```bash przepis
touch -d '2026-01-01' a.txt; touch -d '2026-02-01' b.txt
[ "$(stat -c %Y b.txt)" -gt "$(stat -c %Y a.txt)" ] && echo "nowszy: b.txt"
# oczekiwane: nowszy: b.txt
```

### -c a --printf i brakujący plik

```bash przepis
printf abc > plik.txt
stat -c '%s\n' plik.txt
stat --printf '%s|\n' plik.txt
stat -c '%s %n' plik.txt brak.txt 2>/dev/null || echo "kod=$?"
# oczekiwane: 3\n
# oczekiwane: 3|
# oczekiwane: kod=1
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `stat` · danaco-id-0342 · plik `SKILL.md`
