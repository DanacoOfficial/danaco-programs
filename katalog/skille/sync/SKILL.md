---
name: sync
description: "Wymusza zapis buforów z pamięci na dysk: dla wskazanych plików, dla ich systemu plików (-f) albo tylko danych bez metadanych (-d) (uutils coreutils 0.10). Używaj po zapisaniu ważnej kopii albo zrzutu przed restartem lub migawką, przed odłączeniem nośnika i gdy wynik ma przetrwać nagłe wyłączenie zasilania. Między procesami na tym samym serwerze nie jest potrzebny; poprawności kopii nie dowodzi — do tego sha256sum."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0344
  program: sync
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# sync

`sync` (uutils coreutils 0.10.0) zapisuje na dysk dane czekające w pamięci podręcznej jądra.

## Kiedy użyć, a kiedy innego programu

- Ważny plik ma być fizycznie na dysku (kopia przed restartem, migawka, odłączenie nośnika): `sync PLIK`.
- Inny proces na tym samym serwerze czyta plik zaraz po zapisie: `sync` zbędny — pamięć podręczna
  jest wspólna.
- Sprawdzenie, że kopia jest poprawna: `sha256sum -c`, nie `sync`.

## Opcje

| Wywołanie | Działanie |
|---|---|
| `sync PLIK…` | zapis danych i metadanych wskazanych plików |
| `sync -d PLIK…` | tylko dane (bez zbędnych metadanych) |
| `sync -f PLIK` | cały system plików, na którym leży plik |
| `sync` | wszystkie systemy plików serwera |

## Pułapki

- **`sync` bez argumentów** zapisuje bufory wszystkich dysków (na serwerze m.in. macierze `/dev/md*`)
  i przy dużym ruchu trwa długo — wskazuj pliki.
- Nieistniejący plik: `sync: error opening 'brak': No such file or directory`, kod 1.
- Zwykłe programy nie wymagają `sync` po każdym zapisie; nadużywany spowalnia pracę innych usług.

## Przepisy

### Utrwalenie zapisanego pliku

```bash przepis
head -c 1000000 /dev/urandom > kopia.bin
sync kopia.bin && echo utrwalony
# oczekiwane: utrwalony
```

### System plików pliku i same dane

```bash przepis
echo wynik > raport.txt
sync -f raport.txt && sync -d raport.txt && echo kod-0
# oczekiwane: kod-0
```

### Błąd dla brakującego pliku

```bash przepis
sync brak.txt 2>&1 || echo "kod=$?"
# oczekiwane: No such file or directory
# oczekiwane: kod=1
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sync` · danaco-id-0344 · plik `SKILL.md`
