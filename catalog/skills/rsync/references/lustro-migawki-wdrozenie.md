---
skill: rsync
danaco-id: danaco-id-0337
program: rsync
plik: references/lustro-migawki-wdrozenie.md
temat: "Opcja --delete i jej bezpieczeństwo, migawki --link-dest, kopie nadpisywanych plików, wdrożenie i dzienna kopia"
---

# Lustro, migawki i wdrożenie

## Kiedy czytać ten plik

Czytaj go, gdy cel ma być lustrem źródła (`--delete`), gdy budujesz historię wersji katalogu (`--link-dest`), gdy
wdrażasz zbudowaną stronę do katalogu serwowanego albo gdy chcesz mieć możliwość cofnięcia zmian. Opcje i ukośnik opisuje
`references/opcje-i-filtry.md`, a transfer zdalny `references/zdalne-i-wydajnosc.md`.

## Opcja --delete

`--delete` czyni cel lustrem źródła: usuwa w celu to, czego nie ma w źródle. Jest nieodwracalna (usuwa z pominięciem kosza).
Jeśli źródło jest przypadkiem puste, niekompletne albo wskazane ze złym ukośnikiem, cel zostanie wyczyszczony z tego, czego
w źródle nie ma. Pusty `src/` oraz `--delete` daje pusty `dst/`. Trzy nawyki chronią przed skutkami pomyłki:

1. Zawsze `--dry-run` przed `--delete` na nowym lub ważnym celu i przeczytanie listy usuwanych plików.
2. Świadomy ukośnik na źródle (patrz `references/opcje-i-filtry.md`).
3. Kopia usuwanych i nadpisywanych plików: `-b --backup-dir=KATALOG`.

## Kopia nadpisywanych plików

```bash
rsync -a -b --backup-dir="$TMPDIR/kopie-$(date +%F)" src/ dst/
```

Opcja `-b` zachowuje poprzednie wersje nadpisywanych i usuwanych plików, a `--backup-dir` zbiera je w osobnym katalogu
zamiast sufiksu `~` obok pliku. Cel się aktualizuje, a poprzednie wersje trafiają do kopii, więc zmianę da się cofnąć.

## Migawki przyrostowe

```bash
rsync -a src/ migawki/2026-09-29/
rsync -a --link-dest="$PWD/migawki/2026-09-29" src/ migawki/2026-09-30/
```

Niezmienione pliki w drugiej migawce są twardymi dowiązaniami do pierwszej (ten sam inode, pomiar potwierdził), więc nie
zajmują miejsca dwa razy. Każda migawka wygląda jak pełna kopia, ale współdzieli niezmienione pliki. Ograniczenia:

- migawki muszą leżeć na jednym systemie plików (twarde dowiązania nie przekraczają granicy systemu plików),
- ścieżka w `--link-dest` powinna być bezwzględna,
- usunięcie starej migawki zwalnia tylko miejsce zajęte przez pliki unikalne dla niej,
- brak deduplikacji na poziomie bloków między różnymi plikami i brak szyfrowania; gdy potrzebne są retencja,
  deduplikacja i szyfrowanie, użyj `restic` albo `borg`.

Skrypt `scripts/migawka-dzienna.sh ZRODLO KATALOG_MIGAWEK [DATA]` tworzy migawkę w podkatalogu o nazwie daty i sam wybiera
najnowszą wcześniejszą migawkę jako punkt odniesienia dla `--link-dest`. Cykliczne uruchamianie wymaga zatwierdzonej
automatyzacji; skrypt sam niczego nie planuje.

## Bezpieczne wdrożenie katalogu

Wdrożenie zbudowanej strony do katalogu serwowanego to klasyczne lustro, robione ostrożnie:

1. Zbuduj wynik do `dist/` poza `rsync` i sprawdź, że `dist/` nie jest puste.
2. Wykonaj podgląd: `rsync -a --delete --exclude='.well-known' --dry-run -v dist/ CEL/`. Sprawdź, co zniknie.
3. Wdróż z kopią nadpisanych plików: `rsync -a --delete --exclude='.well-known' -b --backup-dir=KOPIA dist/ CEL/`.
4. Zweryfikuj: `rsync -aic --delete --dry-run dist/ CEL/` ma dać pustą listę (z uwzględnieniem wykluczeń).

Krok 1 chroni przed najgorszym błędem: puste źródło oraz `--delete` wyczyszczą serwer. Krok 2 pokazuje listę usuwanych plików;
jeśli widzisz tam coś nieoczekiwanego (cały serwis przez pomyłkę w ukośniku), zatrzymaj się. Wykluczenie `.well-known` chroni pliki,
które muszą zostać na serwerze mimo braku w buildzie (weryfikacja domeny, certyfikaty). Krok 3 daje siatkę bezpieczeństwa.

Skrypt `scripts/wdrozenie-lokalne.sh ZRODLO CEL [WZORZEC...]` wykonuje te kroki lokalnie: sprawdza, że źródło nie jest
puste, zapisuje plan próby na sucho, wdraża z kopią do `$TMPDIR` i wypisuje `wdrozenie-ok` albo `roznice-po-wdrozeniu`.

## Wdrożenie zdalne

Transfer przez SSH działa z sesji konta (alias z `~/.ssh/config`), ale w piaskownicy `run_program` port 22 jest zablokowany.
Planując wdrożenie, ustal najpierw, skąd zostanie uruchomione. Szczegóły: `references/zdalne-i-wydajnosc.md`.

## Kiedy nie lustro

Jeśli cel może mieć nadmiarowe pliki i liczy się czas, pomiń `--delete`. Dla bardzo dużych drzew `--delete` wydłuża przebieg,
bo `rsync` musi sprawdzić, czego brakuje.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rsync` · danaco-id-0337 · plik `references/lustro-migawki-wdrozenie.md`
