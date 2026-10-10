---
name: md5sum
description: "Liczy i sprawdza sumy kontrolne MD5 (uutils coreutils 0.10): md5sum plik, -c lista sum, --quiet tylko niezgodne, --ignore-missing, --tag format BSD. Używaj, gdy dostawca podał sumę MD5 do sprawdzenia, trzeba porównać, czy dwie kopie pliku są identyczne, albo wykryć zmienione pliki według zapisanej listy sum. MD5 nie chroni przed celową podmianą: weryfikację pobrań i manifest dla klienta rób sha256sum, a bardzo duże zbiory szybciej liczy b3sum."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0303
  program: md5sum
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# md5sum

`md5sum` (uutils coreutils 0.10.0) wypisuje `SUMA  nazwa` (dwie spacje) i sprawdza listy w tym
formacie.

## Kiedy użyć, a kiedy innego programu

- Suma MD5 podana przez dostawcę, porównanie kopii, wykrywanie przypadkowych zmian: `md5sum`.
- Weryfikacja bezpieczeństwa pobrań, manifest przekazywany klientowi: `sha256sum` (MD5 ma znane
  kolizje — da się podrobić plik o tej samej sumie).
- Setki GB danych: `b3sum` (wielowątkowy BLAKE3).

## Opcje

| Opcja | Działanie |
|---|---|
| `-c LISTA` | sprawdza pliki z listy; wypisuje `nazwa: OK` / `nazwa: FAILED` |
| `--quiet` | z `-c` wypisuje tylko niezgodne |
| `--ignore-missing` | z `-c` pomija pliki, których brak |
| `--tag` | format BSD `MD5 (plik) = suma` |
| `-z` | wynik zakończony bajtem zerowym |

## Pułapki

- **Ścieżki w liście są względne do katalogu, w którym ją liczono** — sprawdzaj z tego samego katalogu.
- Przy niezgodności `-c` kończy się kodem 1 i ostrzeżeniem `WARNING: 1 computed checksum did NOT match`.
- Suma z `echo tekst | md5sum` obejmuje znak nowego wiersza — do napisów `printf` albo `echo -n`.
- Manifest wielu plików buduj przez `find -print0 | sort -z | xargs -0 md5sum --` (nazwy ze spacjami).

## Przepisy

### Wartość kontrolna

```bash przepis
printf abc | md5sum
# oczekiwane: 900150983cd24fb0d6963f7d28e17f72
```

### Lista sum i wykrycie zmiany

```bash przepis
mkdir dane && echo a > dane/1.txt && echo b > "dane/z spacją.txt"
find dane -type f -print0 | sort -z | xargs -0 md5sum -- > SUMY.md5
md5sum -c --quiet SUMY.md5 && echo wszystko-zgodne
echo zmiana >> dane/1.txt
md5sum -c --quiet SUMY.md5 2>&1 || echo "kod=$?"
# oczekiwane: wszystko-zgodne
# oczekiwane: dane/1.txt: FAILED
# oczekiwane: kod=1
```

### Czy dwie kopie są identyczne

```bash przepis
head -c 100000 /dev/urandom > a.bin && cp a.bin b.bin
md5sum a.bin b.bin | awk '{print $1}' | sort -u | wc -l
# oczekiwane: 1
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `md5sum` · danaco-id-0303 · plik `SKILL.md`
