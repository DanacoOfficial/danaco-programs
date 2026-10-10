---
name: mv
description: "Przenosi pliki i katalogi oraz zmienia nazwy (GNU coreutils 9.7 — na serwerze mv jest z GNU, nie z uutils): -n albo --update=none bez nadpisywania, --update=none-fail z błędem przy kolizji, -b z kopią zastępowanego pliku, -t katalog docelowy. Używaj przy zmianie nazwy, przenoszeniu wyników do katalogu docelowego, zapisie atomowym (plik tymczasowy obok celu i mv) oraz przywracaniu pliku z kosza /danaco-nexus/danaco-trash. Kopię z zachowaniem oryginału robi cp, przeniesienie dużych danych między dyskami lub hostami rsync."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0310
  program: mv
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "GNU coreutils 9.7"
---

# mv

`mv` (GNU coreutils 9.7, `/usr/bin/mv` → `/usr/bin/gnumv`) w obrębie jednego systemu plików tylko
zmienia nazwę (natychmiast, atomowo); między systemami plików kopiuje i usuwa źródło.

## Kiedy użyć, a kiedy innego programu

- Zmiana nazwy, przeniesienie w obrębie dysku, zapis atomowy: `mv`.
- Oryginał ma zostać: `cp -a`.
- Duże drzewa między dyskami albo hostami, z możliwością wznowienia: `rsync -a --remove-source-files`.
- Usuwanie: `rm` (nakładka przenosząca do kosza).

## Opcje

| Opcja | Działanie |
|---|---|
| `-n`, `--update=none` | nie nadpisuje istniejącego celu (po cichu, kod 0) |
| `--update=none-fail` | nie nadpisuje i kończy się błędem `nie zastępuje …`, kod 1 |
| `-b` | zastępowany plik zostaje jako `cel~` |
| `-t KATALOG` | katalog docelowy na początku |
| `-v` | wypisuje każdą zmianę |

## Pułapki

- **Domyślnie nadpisuje bez pytania.** W skryptach `--update=none-fail` (widać kolizję) albo `-b`.
- **`-n` przy kolizji milczy i zwraca 0** — źródło zostaje na miejscu; sprawdź po fakcie.
- **Przeniesienie między dyskami** (`$TMPDIR` i projekty na `/danaco-nexus`, `/tmp` w pamięci) to kopia:
  przerwanie zostawia niepełny cel i całe źródło. Zapis atomowy wymaga pliku tymczasowego na tym
  samym dysku co cel. Sprawdzenie: `findmnt -T ŚCIEŻKA -no TARGET` dla obu stron.
- **Grupa i ACL po przeniesieniu** pozostają takie jak w miejscu źródłowym (ten sam i-węzeł) — po `mv`
  do katalogu współdzielonego sprawdź `ls -l` i `getfacl`.
- **Przywracanie z kosza:** wpis ma nazwę `RRRR-MM-DDTGG-MM-SS-PID-LOSOWA_nazwa` w odtworzonej ścieżce;
  przywracaj `mv -n` (żeby nie nadpisać nowszej wersji). Kosz trzyma wpisy około doby.

## Przepisy

### Kolizja: cicho, z błędem i z kopią

```bash przepis
echo 1 > a; echo 2 > b
mv -n a b; cat b
mv --update=none-fail a b 2>&1 || echo "kod=$?"
mv -b a b; cat b b~
# oczekiwane: 2
# oczekiwane: kod=1
# oczekiwane: 1
```

### Wiele plików do katalogu

```bash przepis
mkdir wyniki && touch r1.pdf r2.pdf
mv -t wyniki r1.pdf r2.pdf
ls wyniki | paste -sd' '
# oczekiwane: r1.pdf r2.pdf
```

### Zapis atomowy na tym samym dysku

```bash przepis
echo stara > konfig.txt
tmp=$(mktemp -p . konfig.XXXXXX) && echo nowa > "$tmp" && mv -f "$tmp" konfig.txt
cat konfig.txt
# oczekiwane: nowa
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mv` · danaco-id-0310 · plik `SKILL.md`
