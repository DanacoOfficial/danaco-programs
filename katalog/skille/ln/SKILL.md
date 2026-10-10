---
name: ln
description: "Tworzy dowiązania symboliczne (-s) i twarde, podmienia dowiązanie do katalogu (-sfn, przełączenie wydania „aktualne”) i zapisuje cel względnie (-r) (uutils coreutils 0.10). Używaj, gdy trzeba zrobić symlink do pliku albo katalogu, przełączyć dowiązanie na nowe wydanie bez przerwy w działaniu, oszczędzić miejsce twardym dowiązaniem na tym samym dysku albo naprawić martwe lub zagnieżdżone dowiązanie po kopiowaniu. Niezależną kopię robi cp, odczyt celu dowiązania readlink."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0295
  program: ln
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# ln

`ln` (uutils coreutils 0.10.0) tworzy dowiązania: symboliczne (`-s`, ścieżka do celu) i twarde
(druga nazwa tego samego i-węzła, tylko w obrębie jednego systemu plików).

## Kiedy użyć, a kiedy innego programu

- Wskazanie na plik lub katalog bez kopiowania, przełączanie wydań: `ln -sfn`.
- Niezależna kopia, którą można zmieniać osobno: `cp`.
- Cel istniejącego dowiązania: `readlink`; pełna rozwinięta ścieżka: `readlink -f`/`realpath`.
- Martwe dowiązania w drzewie: `find DRZEWO -xtype l`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-s` | dowiązanie symboliczne |
| `-f` | usuwa istniejący cel przed utworzeniem |
| `-n` | nie wchodzi do katalogu, na który wskazuje istniejące dowiązanie |
| `-r` | zapisuje cel względnie do położenia dowiązania |
| `-T` | nazwa dowiązania zawsze jako plik, nigdy katalog docelowy |
| `-v` | wypisuje `'nazwa' -> 'cel'` |

## Pułapki

- **Podmiana dowiązania do katalogu zawsze `-sfn`.** `ln -sf w2 aktualne`, gdy `aktualne -> w1`,
  tworzy dowiązanie `w1/w2` wewnątrz starego wydania, a `aktualne` dalej wskazuje `w1`.
- **Cel względny liczy się od katalogu dowiązania**, nie od bieżącego katalogu: `ln -s dane/x lk/l`
  zapisze `dane/x` i wskaże `lk/dane/x`. Użyj `-r` albo ścieżki bezwzględnej.
- **Bezwzględne dowiązanie w kopiowanym drzewie** wskazuje nadal oryginał; względne wychodzące poza
  drzewo (`node_modules -> ../srodowisko/…`) po kopii wskazuje w próżnię. Sprawdź `find -type l`.
- **Twarde dowiązanie między dyskami** — `Invalid cross-device link` (np. `$TMPDIR` na `/danaco-nexus`
  a `/tmp` w tmpfs). Edycja jednej nazwy zmienia wszystkie.
- `ln -s` nie sprawdza istnienia celu — martwe dowiązanie powstaje bez ostrzeżenia.

## Przepisy

### Przełączenie wydania

```bash przepis
mkdir wydanie-1 wydanie-2
ln -sfn wydanie-1 aktualne
ln -sfn wydanie-2 aktualne
readlink aktualne
ls wydanie-1 | wc -l
# oczekiwane: wydanie-2
# oczekiwane: 0
```

### Błąd bez -n: dowiązanie wewnątrz starego katalogu

```bash przepis
mkdir w1 w2
ln -s w1 akt
ln -sf w2 akt
readlink akt
ls w1
# oczekiwane: w1
# oczekiwane: w2
```

### Cel względny z -r

```bash przepis
mkdir -p dane linki && touch dane/plik.txt
ln -sr dane/plik.txt linki/plik
readlink linki/plik
cat linki/plik && echo czytelne
# oczekiwane: ../dane/plik.txt
# oczekiwane: czytelne
```

### Martwe dowiązanie i licznik twardych dowiązań

```bash przepis
ln -s nie-ma-takiego martwy
echo tresc > a && ln a b
find . -xtype l
stat -c %h a
# oczekiwane: ./martwy
# oczekiwane: 2
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ln` · danaco-id-0295 · plik `SKILL.md`
