---
name: realpath
description: "Zamienia ścieżkę na bezwzględną bez dowiązań i „..”, liczy ścieżkę względną między katalogami (--relative-to, --relative-base), -m działa dla nieistniejących ścieżek, -s nie rozwija dowiązań (uutils coreutils 0.10). Używaj, gdy w raporcie albo konfiguracji potrzebna jest pełna ścieżka pliku, gdy trzeba zapisać ścieżkę względną do katalogu projektu, ujednolicić ścieżki przed porównaniem albo ustalić katalog skryptu. Cel pojedynczego dowiązania pokazuje readlink, metadane pliku stat."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0335
  program: realpath
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# realpath

`realpath` (uutils coreutils 0.10.0) kanonizuje ścieżki: bezwzględne, bez `.`, `..` i (domyślnie)
bez dowiązań.

## Kiedy użyć, a kiedy innego programu

- Pełna ścieżka do raportu lub konfiguracji, katalog skryptu (`dirname "$(realpath "$0")"`): `realpath`.
- Ścieżka względna między katalogami: `realpath -m --relative-to=KATALOG ŚCIEŻKA`.
- Dosłowny cel jednego dowiązania: `readlink`.

## Opcje

| Opcja | Działanie |
|---|---|
| (brak) | cała ścieżka musi istnieć, inaczej błąd i kod 1 |
| `-m` | dowolna ścieżka, także nieistniejąca |
| `-e` | każdy element musi istnieć |
| `-s` | bez rozwijania dowiązań (tylko normalizacja `.` i `..`) |
| `--relative-to=KAT` | wynik względny do katalogu |
| `--relative-base=KAT` | względny tylko dla ścieżek wewnątrz KAT, inne bezwzględne |
| `-z` | wynik zakończony bajtem zerowym |

## Pułapki

- **Bez `-m` nieistniejąca ścieżka to błąd** (`realpath: brak/x: No such file or directory`, kod 1),
  także przy `--relative-to` — do ścieżek wyników, które dopiero powstaną, dodawaj `-m`.
- **Dowiązania są rozwijane.** Ścieżka nakładki z `/danaco-nexus/danaco-programs/bin` albo dowiązania
  „aktualne” zamieni się w ścieżkę celu — gdy liczy się nazwa dowiązania, użyj `-s`.
- Różnica z `readlink -f`: ten wymaga istnienia tylko katalogów nadrzędnych.

## Przepisy

### Ścieżka względna do nieistniejącego jeszcze pliku

```bash przepis
realpath -m --relative-to=/danaco-nexus/danaco-projects/klient /danaco-nexus/danaco-projects/klient/wyniki/raport.pdf
# oczekiwane: wyniki/raport.pdf
```

### Dowiązanie rozwinięte i zachowane

```bash przepis
mkdir w2 && ln -s w2 aktualne
basename "$(realpath aktualne)"
basename "$(realpath -s aktualne)"
# oczekiwane: w2
# oczekiwane: aktualne
```

### Błąd bez -m i ścieżki tylko wewnątrz bazy

```bash przepis
realpath brak/x 2>&1 || echo "kod=$?"
mkdir -p proj/a && touch proj/a/f
realpath --relative-base="$PWD/proj" proj/a/f /etc/hostname
# oczekiwane: kod=1
# oczekiwane: a/f
# oczekiwane: /etc/hostname
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `realpath` · danaco-id-0335 · plik `SKILL.md`
