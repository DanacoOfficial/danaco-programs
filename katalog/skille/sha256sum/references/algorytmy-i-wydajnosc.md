---
skill: sha256sum
danaco-id: danaco-id-0338
program: sha256sum
plik: references/algorytmy-i-wydajnosc.md
temat: "SHA-256, MD5 i BLAKE3: dobór algorytmu sumy kontrolnej, duże pliki, implementacja uutils i GNU, sumy w dostarczaniu wyników klientowi"
---

# Dobór algorytmu sumy i duże pliki

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy wybierasz algorytm sumy kontrolnej (SHA-256, MD5, BLAKE3), liczysz sumy dla
bardzo dużych zbiorów albo przekazujesz klientowi listę sum wyników.

## Spis treści

1. Który algorytm
2. SHA-256 jako domyślny
3. MD5
4. BLAKE3
5. Implementacje na serwerze
6. Duże zbiory
7. Lista sum dla klienta
8. Typowe błędy

## 1. Który algorytm

| Potrzeba | Algorytm | Polecenie |
|---|---|---|
| zgodność z sumą wydawcy | ten, który publikuje wydawca | `sha256sum`, `md5sum` |
| lista sum wyników przekazywana klientowi | SHA-256 | `sha256sum` |
| kontrola własnych dużych kopii, szybko | BLAKE3 | `b3sum` |
| wykrycie przypadkowego uszkodzenia, bez wymogu bezpieczeństwa | MD5 | `md5sum` |

## 2. SHA-256 jako domyślny

`sha256sum` jest domyślnym wyborem: powszechnie publikowany przez wydawców, wystarczająco mocny przeciw
celowej podmianie i obsługiwany wszędzie. Na serwerze: uutils coreutils 0.10, z opcjami `-c` (sprawdzanie),
`--ignore-missing`, `--quiet`.

## 3. MD5

`md5sum` wystarcza na przypadkowe uszkodzenia (przerwany transfer, błąd dysku), ale nie na celową
podmianę, bo da się konstruować kolizje. Nie używaj go do dowodu autentyczności. Do przekazania
klientowi użyj SHA-256.

## 4. BLAKE3

`b3sum` liczy BLAKE3, szybszy od SHA-256 dla bardzo dużych plików. Użyj go do szybkiej kontroli własnych
dużych kopii wewnątrz projektu. Wydawcy zwykle nie publikują sum BLAKE3, więc do weryfikacji pobranych
wydań nadal służy `sha256sum`.

## 5. Implementacje na serwerze

`sha256sum` na serwerze to uutils coreutils 0.10 (Rust). Obok są wersje GNU z przedrostkiem `gnu`
(jeśli występują dla tego polecenia; sprawdź w katalogu `/danaco-nexus/danaco-programs/bin`), przydatne, gdy zachowanie
uutils różni się od dokumentacji GNU albo skrypt musi działać jak na innych dystrybucjach. Podstawowe użycie (liczenie, `-c`, `--quiet`, `--ignore-missing`) daje ten sam
wynik w obu.

## 6. Duże zbiory

- Licz sumy równolegle tylko wtedy, gdy zasoby pozwalają: `xargs -0 -P N` z limitem N dostosowanym do
  przydziału procesora zadania; sumy z kilku procesów zapisuj do osobnych plików i scal.
- Dla bardzo dużych plików, które zmieniają się rzadko, trzymaj manifest i sprawdzaj tylko pliki zmienione
  (po czasie modyfikacji, `stat -c %Y`), a pełną weryfikację rób okresowo.
- Pełna weryfikacja czyta wszystkie pliki, więc obciąża dysk; na serwerze współdzielonym uruchamiaj ją
  z niskim priorytetem (`nice -n 19 ionice -c3`).
- Plik w trakcie zapisu da niestabilną sumę; liczenie sumy przed zakończeniem zapisu jest błędem.

## 7. Lista sum dla klienta

Gdy klient dostaje wyniki zadania, dołącz plik `SUMY.sha256` z sumami wszystkich plików:

1. Policz manifest skryptem `zrob-manifest.sh` z katalogu wyników.
2. Zapisz go obok katalogu wyników, a nie w środku.
3. Dołącz instrukcję weryfikacji: w katalogu z plikami `sha256sum -c SUMY.sha256`.
4. Zapisz w raporcie algorytm, liczbę plików i datę liczenia.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| suma niezgodna z podaną przez wydawcę | inny algorytm | użyj algorytmu wydawcy |
| różne sumy tego samego pliku między przebiegami | plik zmieniany w trakcie | policz po zakończeniu zapisu |
| weryfikacja trwa godzinami | duży zbiór, jeden wątek | równolegle z limitem, BLAKE3 dla własnych kopii |
| klient nie może zweryfikować | manifest z innymi ścieżkami | manifest względem korzenia katalogu wyników |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sha256sum` · danaco-id-0338 · plik `references/algorytmy-i-wydajnosc.md`
