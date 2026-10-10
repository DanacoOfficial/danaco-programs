---
name: mount
description: "Wypisuje zamontowane systemy plików z urządzeniem, typem i opcjami, także filtrowane typem (-t ext4) (util-linux 2.41); montowanie i odmontowywanie wymaga roota i polecenia właściciela. Używaj, gdy trzeba sprawdzić, czy katalog leży na osobnym systemie plików, czy dysk jest zamontowany tylko do odczytu, jakie są opcje montowania albo dlaczego mv między katalogami kopiuje dane zamiast zmienić nazwę. Czytelniejsze drzewo i odpowiedź dla jednej ścieżki daje findmnt -T, zajętość df, dyski lsblk."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0307
  program: mount
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "util-linux 2.41.3"
---

# mount

`mount` (util-linux 2.41.3) bez argumentów wypisuje tablicę montowań. Na koncie służy do odczytu;
montowanie (`mount URZĄDZENIE KATALOG`, `--bind`) i `umount` wymagają `sudo` i polecenia właściciela.

## Kiedy użyć, a kiedy innego programu

- Lista montowań danego typu z opcjami: `mount -t ext4`.
- Na jakim systemie plików leży ścieżka: `findmnt -T ŚCIEŻKA -no SOURCE,FSTYPE,TARGET` (precyzyjniej
  niż szukanie w wyniku `mount`).
- Czy katalog jest punktem montowania: `mountpoint KATALOG`.
- Wolne miejsce: `df -h`; dyski i partycje: `lsblk`.

## Układ serwera (stan 10.10.2026)

| Punkt | Urządzenie i typ |
|---|---|
| `/` (30 GB, tylko system) | `/dev/md3` ext4 |
| `/boot` | `/dev/md2` ext4 |
| `/danaco`, `/danaco-nexus` (projekty, `$TMPDIR`, kosz) | `/dev/md5` ext4 |
| `/tmp` | tmpfs (pamięć) |

Katalogi podręczne roota (`/root/.cache`, `/root/.npm` …) są podpięciami z `/dev/md5`.

## Pułapki

- **Wynik ma około 90 wierszy** (cgroup, proc, overlay Dockera, podpięcia) — filtruj `-t ext4` albo
  używaj `findmnt -T`.
- **`/tmp` i `$TMPDIR` to różne systemy plików** — `mv` między nimi kopiuje dane, a twarde dowiązanie
  kończy się `Invalid cross-device link`.
- **Bez roota** montowanie kończy się błędem uprawnień; nie zakładaj montowań samodzielnie — maszyny
  i dyski obsługuje administrator (`danaco-srodowisko` dla maszyn wirtualnych).
- `rm` odmawia usunięcia punktu montowania (`to punkt montowania`).

## Przepisy

### Systemy plików ext4 serwera

```bash przepis
mount -t ext4 | awk '$3=="/"{print $1, $5}'
# oczekiwane: ext4
```

### Czy dwa katalogi leżą na tym samym systemie plików

```bash przepis
a=$(findmnt -T "$PWD" -no TARGET); b=$(findmnt -T /tmp -no TARGET)
[ "$a" = "$b" ] && echo ten-sam || echo "rozne: $a i $b"
# oczekiwane: rozne:
```

### Opcje montowania katalogu głównego

```bash przepis
findmnt -no OPTIONS / | tr ',' '\n' | head -1
mountpoint -q /danaco-nexus && echo punkt-montowania
# oczekiwane: rw
# oczekiwane: punkt-montowania
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mount` · danaco-id-0307 · plik `SKILL.md`
