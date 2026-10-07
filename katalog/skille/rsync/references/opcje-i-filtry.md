---
skill: rsync
danaco-id: danaco-id-0337
program: rsync
plik: references/opcje-i-filtry.md
temat: "Opcje rsync: archiwum -a, ukośnik na źródle, próba na sucho, filtry i wykluczenia, porównanie sumą, kody zmian -i"
---

# Opcje rsync, ukośnik i filtry

## Kiedy czytać ten plik

Czytaj go, gdy układasz wywołanie `rsync`, nie wiesz, czy źródło ma mieć ukośnik na końcu, chcesz wykluczyć pliki,
porównać kopie sumą kontrolną albo odczytać listę zmian z opcji `-i`. Bezpieczeństwo opcji `--delete`, migawki i
wdrożenie opisuje `references/lustro-migawki-wdrozenie.md`, a transfer zdalny i wydajność
`references/zdalne-i-wydajnosc.md`.

## Opcje podstawowe

| Opcja | Znaczenie |
|---|---|
| `-a` | tryb archiwum, odpowiednik `-rlptgoD`: rekurencja, dowiązania, uprawnienia, czasy, grupa, właściciel, pliki specjalne |
| `-v`, `-vv` | wypisywanie nazw plików |
| `-n`, `--dry-run` | próba na sucho: pokazuje, co zrobiłaby operacja, i niczego nie zmienia |
| `-i` | lista zmian w postaci kodów (`>f+++++++++`, `.f..t......`) |
| `--stats` | podsumowanie: liczba plików, bajty, przyspieszenie |
| `-P` | `--partial` i `--progress`: zachowanie częściowych plików i pasek postępu |
| `-h` | rozmiary czytelne dla człowieka |
| `--delete` | usuwa w celu to, czego nie ma w źródle |
| `--delete-excluded` | usuwa w celu także pliki wykluczone |
| `--exclude=WZORZEC` | pomija pliki pasujące do wzorca |
| `--exclude-from=PLIK` | wzorce z pliku, jak w `.gitignore` |
| `--include` | włącza pliki mimo wykluczenia |
| `--files-from=PLIK` | synchronizuje dokładnie wymienione pliki |
| `-z` | kompresja transferu (sens przy sieci) |
| `--bwlimit=N` | limit pasma, np. `10m` to 10 MB/s |
| `-c` | porównanie sumą kontrolną zamiast czasu i rozmiaru |
| `--link-dest=KATALOG` | twarde dowiązania do niezmienionych plików z innej kopii |
| `-b`, `--backup-dir=KAT`, `--suffix` | kopie nadpisywanych i usuwanych plików |
| `-e ssh` | transport przez SSH |

Opcji spoza tej tabeli nie dopisuj z pamięci; sprawdź je w pomocy (`rsync --help`).

## Ukośnik na końcu źródła

Najczęstsza pomyłka. Ukośnik na końcu ścieżki źródłowej zmienia znaczenie polecenia:

| Wywołanie | Wynik |
|---|---|
| `rsync -a src/ dst/` | kopiuje zawartość `src` do `dst` (powstaje `dst/a.txt`, `dst/sub/...`) |
| `rsync -a src dst/` | kopiuje sam katalog `src` do `dst` (powstaje `dst/src/a.txt`) |

Ukośnik na celu nie ma znaczenia. Reguła: ukośnik na źródle oznacza "zawartość źródła", jakbyś wszedł do środka. Ta różnica
decyduje, czy zsynchronizujesz `dist/` do `www/` (chcesz zawartości, więc `dist/`), czy zagnieździsz `www/dist/`. Zawsze
świadomie: potrzebujesz zawartości, to ukośnik; potrzebujesz katalogu, to bez.

## Próba na sucho

`--dry-run` z `-v` albo `-i` pokazuje listę plików do przesłania lub usunięcia bez wykonania operacji. To najtańsze
zabezpieczenie przed przypadkowym nadpisaniem lub skasowaniem. Uruchom ją zawsze przed `--delete` i na nieznanym celu.

## Filtry i wykluczenia

```bash
rsync -a --delete --exclude=node_modules --exclude='*.log' src/ dst/
```

Wykluczenie pomija `node_modules` i pliki `*.log`. Uwagi:

1. Wzorce w apostrofach, żeby powłoka nie rozwinęła ich przed `rsync`.
2. `--exclude-from=PLIK` czyta wzorce z pliku; wygodne dla wdrożeń (pomijanie `.git`, `node_modules`, `target`, logów).
3. Wykluczone pliki istniejące w celu zostają, chyba że dodasz `--delete-excluded`. Używaj go ostrożnie.
4. `--files-from=PLIK` synchronizuje dokładnie wskazane pliki; listę zwykle przygotowuje `find`.

## Porównanie sumą kontrolną

Domyślnie `rsync` uznaje plik za niezmieniony, gdy zgadzają się czas modyfikacji i rozmiar. To szybkie, ale zawodne, gdy
treść zmieniła się przy zachowanym czasie i rozmiarze. Opcja `-c` liczy sumę kontrolną każdego pliku: pewniejsza, ale
wolniejsza, bo czyta całość. Używaj jej, gdy czasy modyfikacji są niewiarygodne albo po podejrzeniu uszkodzenia.

## Kody zmian z opcji -i

Opcja `-i` wypisuje przy każdym pliku jedenaście znaków. Najczęściej spotykane przypadki:

| Kod | Znaczenie |
|---|---|
| `>f+++++++++` | nowy plik zostanie przesłany |
| `.f..t......` | zmieniony tylko czas; treść zgodna (brak litery `c`) |
| `>fc.t......` | zmieniona treść (litera `c` oznacza różną sumę kontrolną) |
| `*deleting` | plik w celu zostanie usunięty (`--delete`) |
| `cd+++++++++` | zostanie utworzony katalog |

Weryfikację po transferze bez ponownego kopiowania daje `rsync -aic --dry-run src/ cel/`: pusta lista oznacza zgodną kopię.

## Idempotencja

Powtórne uruchomienie na niezmienionych danych niczego nie przesyła (pomiar: 0 plików przesłanych na drugim
przebiegu). Dzięki temu `rsync` nadaje się do cyklicznego uruchamiania w skryptach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rsync` · danaco-id-0337 · plik `references/opcje-i-filtry.md`
