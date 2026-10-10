---
name: tar
description: "Pakuje katalogi do archiwów .tar, .tar.gz (-z), .tar.zst (--zstd), .tar.xz (-J), -a według rozszerzenia, -I z dowolnym kompresorem, i je listuje (-t) oraz rozpakowuje (-x) (GNU tar 1.35); -C katalog roboczy, --exclude pomija pliki, --strip-components ścina poziomy ścieżki, -k nie nadpisuje, flagi odtwarzalności dają identyczne archiwum. Używaj przy pakowaniu katalogu projektu lub wyników do jednego pliku, kopii projektu bez node_modules, rozpakowaniu archiwum wydania lub od klienta, obejrzeniu zawartości bez rozpakowania i przesłaniu drzewa przez ssh potokiem. ZIP i 7z obsługuje 7z albo unzip, rzadkie formaty unar, pojedynczy plik gzip lub zstd."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0349
  program: tar
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "1.35"
---

# tar

GNU tar 1.35 łączy drzewo plików w jeden strumień z prawami, właścicielem, dowiązaniami i czasami.
Kompresory w systemie: `gzip`, `pigz`, `zstd`, `xz`, `bzip2`.

## Kiedy użyć, a kiedy innego programu

- Katalog do jednego pliku z pełnymi metadanymi Uniksa, archiwum wydania, kopia przez potok: `tar`.
- ZIP dla Windows, szyfrowanie AES, 7z: `7z`; rozpakowanie ZIP: `unzip`; RAR, LZH, ARJ: `unar`.
- Jeden plik bez struktury: `gzip`/`zstd`; synchronizacja drzew: `rsync`.

## Składnia

Jeden tryb (`-c` twórz, `-x` rozpakuj, `-t` listuj) + `-f PLIK` (tuż przed nazwą) + kompresor:

| Zapis | Działanie |
|---|---|
| `tar -C proj -czf p.tar.gz .` | pakuj zawartość `proj` (ścieżki `./…`), gzip |
| `tar --zstd -cf p.tar.zst -C proj .` | zstd: szybki i mocny (domyślny wybór) |
| `tar -caf p.tar.xz -C proj .` | kompresor z rozszerzenia (`-a`) |
| `tar -I 'zstd -19 -T0' -cf p.tar.zst -C proj .` | kompresor z opcjami |
| `--exclude=node_modules --exclude=.git` | pominięcie (przed listą plików) |
| `tar -tvf p.tar.gz` | lista z prawami i rozmiarami |
| `tar -xf p.tar.gz -C cel --strip-components=1 -k` | rozpakuj do `cel`, bez pierwszego poziomu, nie nadpisuj |
| `tar -cf - -C proj . \| ssh host 'tar -xf - -C /cel'` | kopia drzewa bez pliku pośredniego |

## Pułapki

- **Bez `-C`** archiwum zapamiętuje ścieżki tak, jak je podano (`proj/src/…`); ścieżki bezwzględne tar
  skraca („Usunięcie początkowego „/” z nazw plików”), ale ujawniają strukturę serwera — pakuj z `-C`.
- **`-cfz plik`** bierze `z` jako nazwę pliku — `-f` zawsze ostatnie przed nazwą.
- **Obce archiwum:** najpierw `-t`, potem `-x -C` do pustego katalogu z `-k`; GNU tar odrzuca składniki
  `..`, ale nie chroni przed nadpisaniem plików w katalogu docelowym.
- **Odtwarzalność** wymaga `--sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner` i kompresora bez
  znacznika czasu (`-I 'gzip -n'`, zstd).
- **`-r`/`-u` (dopisywanie)** działa tylko na nieskompresowanym `.tar`.
- Archiwa i rozpakowane dane trzymaj w projekcie albo `$TMPDIR`, nie w `~` (zamknięty do zapisu).

## Przepisy

### Projekt bez node_modules, zawartość bez rozpakowania

```bash przepis
mkdir -p proj/src proj/node_modules && echo x > proj/src/a.ts && echo y > proj/node_modules/m.js
tar -C proj --exclude=node_modules -czf p.tar.gz .
tar -tzf p.tar.gz | grep -c node_modules || true
tar -tzf p.tar.gz | grep a.ts
# oczekiwane: 0
# oczekiwane: ./src/a.ts
```

### zstd i rozpakowanie bez katalogu opakowującego

```bash przepis
mkdir -p wydanie-1.0/bin && echo run > wydanie-1.0/bin/start.sh
tar --zstd -cf w.tar.zst wydanie-1.0
mkdir cel && tar -xf w.tar.zst -C cel --strip-components=1
ls cel/bin
# oczekiwane: start.sh
```

### Archiwum odtwarzalne bit w bit

```bash przepis
mkdir -p d && echo a > d/a && echo b > d/b
tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner -I 'gzip -n' -cf 1.tgz -C d .
touch d/a && sleep 1
tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner -I 'gzip -n' -cf 2.tgz -C d .
cmp 1.tgz 2.tgz && echo identyczne
# oczekiwane: identyczne
```

### Bez nadpisywania przy rozpakowaniu

```bash przepis
mkdir -p src && echo nowe > src/plik.txt && tar -czf a.tgz -C src .
mkdir cel && echo moje > cel/plik.txt
tar -xzf a.tgz -C cel -k 2>/dev/null || true
cat cel/plik.txt
# oczekiwane: moje
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tar` · danaco-id-0349 · plik `SKILL.md`
