---
name: mktemp
description: "Tworzy plik albo katalog (-d) tymczasowy o unikalnej nazwie i wypisuje jego ścieżkę; domyślnie w $TMPDIR konta (katalog tymczasowy konta w /danaco-nexus/danaco-cache), -p w wybranym katalogu, --suffix z rozszerzeniem (uutils coreutils 0.10). Używaj zawsze, gdy skrypt potrzebuje katalogu roboczego na pliki pośrednie, pliku tymczasowego bez kolizji nazw z innymi sesjami albo pliku do zapisu atomowego obok celu (mktemp w tym samym katalogu, potem mv). Trwałe wyniki zakładaj mkdir -p w katalogu projektu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0306
  program: mktemp
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# mktemp

`mktemp` (uutils coreutils 0.10.0) tworzy plik (prawa `600`) albo katalog (`700`) o losowej nazwie
i wypisuje ścieżkę. Na serwerze `$TMPDIR` = `/danaco-nexus/danaco-cache/konta/KONTO/tmp` (każde konto ma własny).

## Kiedy użyć, a kiedy innego programu

- Katalog roboczy skryptu: `d=$(mktemp -d)` i sprzątanie `trap 'rm -rf -- "$d"' EXIT`.
- Zapis atomowy pliku czytanego przez inny proces: `mktemp -p "$(dirname cel)"`, zapis, `mv -f`.
- Trwały katalog wyników: `mkdir -p` w katalogu projektu — `$TMPDIR` jest czyszczony.

## Opcje

Wzorzec nazwy kończy się ciągiem `X`, które `mktemp` zamienia na losowe znaki.

| Wywołanie | Wynik |
|---|---|
| `mktemp` / `mktemp -d` | `$TMPDIR/tmp.XXXXXXXXXX` (plik / katalog) |
| `mktemp -t konwersja.XXXXXX` | wzorzec nazwy w `$TMPDIR` |
| `mktemp -p KATALOG wzor.XXXX` | w podanym katalogu |
| `mktemp --suffix=.txt -p . a.XXXX` | `./a.estq.txt` |

## Pułapki

- **Bez `TMPDIR` w środowisku** (`env -i`, usługi systemd) `mktemp` tworzy w `/tmp` (tmpfs w pamięci,
  inny dysk). W skryptach podawaj `-p "$TMPDIR"` albo katalog projektu jawnie.
- **`$TMPDIR` jest czyszczony** z plików nieużywanych ponad 2 dni; `rm` kasuje tu od razu (bez kosza).
- **Plik tymczasowy ma prawa 600** — przed `mv` na miejsce pliku czytanego przez inne konto ustaw
  docelowe prawa (`chmod 644`).
- **Zapis atomowy wymaga tego samego systemu plików**: `mktemp` w `/tmp` + `mv` do projektu to kopia,
  nie `rename`. Twórz plik tymczasowy obok celu.
- Wzorzec musi mieć co najmniej trzy `X` (`too few X's in template`); `-u` tylko wypisuje nazwę
  bez tworzenia (wyścig) — nie używaj w skryptach.

## Przepisy

### Katalog roboczy ze sprzątaniem

```bash przepis
d=$(mktemp -d -p .)
trap 'rm -rf -- "$d"' EXIT
stat -c %a "$d"
# oczekiwane: 700
```

### Zapis atomowy obok celu

```bash przepis
echo stara > konfig.txt
tmp=$(mktemp -p . konfig.txt.XXXXXX)
echo nowa > "$tmp" && chmod 644 "$tmp" && mv -f "$tmp" konfig.txt
cat konfig.txt; stat -c %a konfig.txt; ls | wc -l
# oczekiwane: nowa
# oczekiwane: 644
```

### Rozszerzenie i domyślne miejsce

```bash przepis
f=$(mktemp -p . --suffix=.csv dane.XXXX)
echo "$f" | grep -Ec '^\./dane\.[A-Za-z0-9]{4}\.csv$'
env -u TMPDIR mktemp -u | grep -c '^/tmp/'
# oczekiwane: 1
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mktemp` · danaco-id-0306 · plik `SKILL.md`
