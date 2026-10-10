---
name: gunzip
description: "Rozpakowuje pliki .gz (gzip 1.14; to samo co gzip -d): -k zostawia plik .gz, -c wypisuje treść na standardowe wyjście bez zapisu, -t sprawdza integralność, -f nadpisuje istniejący wynik. Używaj przy rozpakowaniu zrzutu bazy albo dziennika .gz, podglądzie skompresowanego logu bez rozpakowania i sprawdzeniu, czy pobrany plik .gz nie jest uszkodzony. Archiwum .tar.gz rozpakowuje od razu tar -xzf, ZIP unzip, 7z i RAR 7z albo unar."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0275
  program: gunzip
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "gzip 1.14"
---

# gunzip

`gunzip` (z pakietu gzip 1.14) zamienia `plik.gz` na `plik`. Do samego czytania wygodniejsze są
`zcat plik.gz`, `zgrep`, `zless`.

## Kiedy użyć, a kiedy innego programu

- Plik `.gz` (zrzut, dziennik, dane): `gunzip -k` albo `gunzip -c > plik`.
- `.tar.gz`/`.tgz`: od razu `tar -xzf` (gunzip dałby tylko `.tar`).
- ZIP: `unzip`; 7z: `7z`; RAR i stare formaty: `unar`; `.zst`: `zstd -d`; `.xz`: `xz -d`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-k` | zostawia plik `.gz` |
| `-c` | treść na standardowe wyjście, nic nie zapisuje |
| `-t` | test integralności |
| `-f` | nadpisuje istniejący plik wynikowy |
| `-l` | rozmiary i stopień kompresji |

## Pułapki

- **Bez `-k` plik `.gz` znika** (usuwa go sam gunzip, z pominięciem kosza).
- **Istniejący plik wynikowy** — `gunzip: … already exists; not overwritten`, kod 2; świadomie `-f`.
- **Bomba kompresyjna:** 1 GiB zer kompresuje się do 4,5 MB. Plik z nieznanego źródła najpierw
  `gzip -l`, a czytaj fragment: `zcat plik.gz | head -c 100M`.
- Rozpakowanie dużego pliku wymaga miejsca na dysku wyniku — sprawdź `df -h`.

## Przepisy

### Rozpakowanie z zachowaniem .gz

```bash przepis
seq 1 2000 | gzip -c > zrzut.sql.gz
gunzip -k zrzut.sql.gz
ls zrzut.sql*
wc -l < zrzut.sql
# oczekiwane: zrzut.sql.gz
# oczekiwane: 2000
```

### Podgląd bez zapisu i odmowa nadpisania

```bash przepis
seq 1 10 | gzip -c > log.gz
gunzip -c log.gz | head -3 | paste -sd,
gunzip -k log.gz && gunzip log.gz 2>&1 || echo "kod=$?"
# oczekiwane: 1,2,3
# oczekiwane: already exists
# oczekiwane: kod=2
```

### Test integralności i rozmiar po rozpakowaniu

```bash przepis
head -c 1000000 /dev/zero | gzip -c > zera.gz
gunzip -t zera.gz && echo calosc-ok
gunzip -l zera.gz | awk 'NR==2{print $2}'
# oczekiwane: calosc-ok
# oczekiwane: 1000000
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gunzip` · danaco-id-0275 · plik `SKILL.md`
