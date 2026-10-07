---
skill: b3sum
danaco-id: danaco-id-0249
program: b3sum
plik: references/tryby-blake3.md
temat: "Tryby BLAKE3 niedostępne w SHA-256: długość wyjścia, tryb kluczowany, wyprowadzanie kluczy; obsługa błędów b3sum"
---

# Tryby BLAKE3 i obsługa błędów b3sum

## Kiedy czytać ten plik

Czytaj go, gdy zwykła suma kontrolna nie wystarcza: trzeba skrócić lub wydłużyć skrót, uwierzytelnić dane tajnym
kluczem, wyprowadzić klucze podrzędne z jednego materiału albo rozróżnić w skrypcie błędy `b3sum` (brak pliku,
niezgodność sumy). W większości zadań weryfikacji integralności wystarczy zwykłe `b3sum plik` opisane w `SKILL.md`.

## Spis treści

1. Co odróżnia BLAKE3 od SHA-256
2. Zmienna długość wyjścia
3. Tryb kluczowany
4. Wyprowadzanie kluczy
5. Obsługa błędów
6. Kiedy sięgać po te tryby

## 1. Co odróżnia BLAKE3 od SHA-256

BLAKE3 to pełnoprawna funkcja kryptograficzna z trybami, których SHA-256 nie oferuje bez dodatkowych konstrukcji
(takich jak HMAC): dowolna długość wyjścia, tryb z kluczem (MAC) i wyprowadzanie kluczy. Format wyjścia zwykłego
`b3sum` jest zgodny z `sha256sum` (`<skrót>  <nazwa>`), ale algorytm jest inny: sumy BLAKE3 i SHA-256 tego samego
pliku nie są porównywalne.

## 2. Zmienna długość wyjścia

Opcja `--length N` (`-l`) ustawia długość skrótu w bajtach. BLAKE3 jest funkcją o rozszerzalnym wyjściu (XOF):

- `b3sum --length 16 plik` daje 32 znaki szesnastkowe zamiast 64;
- `echo "test" | b3sum --length 64` daje 128 znaków szesnastkowych;
- krótszy skrót jest początkiem dłuższego: pierwsze bajty wyniku `--length 64` są identyczne z wynikiem domyślnym
  (przykład: `--length 16` dało `54ff62074c1e1003f56ac2815226e6ad`, a domyślny skrót tego pliku zaczyna się od
  `54ff62074c1e1003`).

Zastosowania: krótkie identyfikatory treści (deduplikacja, klucz pamięci podręcznej) przy 8–16 bajtach, dłuższy
materiał pseudolosowy z ziarna przy większej długości.

## 3. Tryb kluczowany

Opcja `--keyed` czyta 32-bajtowy klucz ze standardowego wejścia przed danymi. Skrót staje się kodem uwierzytelniania
wiadomości (MAC): potwierdza integralność danych oraz to, że nadawca zna tajny klucz. Zastępuje to konstrukcję
HMAC-SHA256 jedną funkcją. Zwykła suma kontrolna chroni przed przypadkowym uszkodzeniem, ale nie przed celowym
podmianą pliku wraz z sumą; skrót kluczowany chroni także przed tym, jeśli klucz pozostaje tajny.

Klucz musi mieć dokładnie 32 bajty. Nie wpisuj go w wierszu poleceń, bo trafi do listy procesów i historii powłoki:
czytaj go z pliku z prawami 0600 albo z menedżera sekretów.

## 4. Wyprowadzanie kluczy

Opcja `--derive-key KONTEKST` czyta materiał źródłowy ze standardowego wejścia i wypisuje klucz pochodny:

```bash
echo -n "material-klucza-tajny" | b3sum --derive-key "Danaco Nexus 2026-09-28 klucz przykladowy v1" --raw
```

Wynik to 32-bajtowy klucz, deterministyczny dla tej samej pary materiał i kontekst, a inny dla innego kontekstu.
Pozwala to uzyskać wiele niezależnych kluczy podrzędnych (na przykład osobny na projekt) z jednego materiału
źródłowego, zapamiętując tylko materiał i nazwę kontekstu. Kontekst ma być stałym, opisowym napisem, unikalnym dla
zastosowania.

## 5. Obsługa błędów

| Sytuacja | Komunikat | Kod wyjścia |
|---|---|---|
| plik nie istnieje | `b3sum: nieistniejacy-plik.xyz: No such file or directory (os error 2)` | 1 |
| `--check` i zmieniony plik | `plik.txt: FAILED` oraz `WARNING: 1 computed checksum did NOT match` | 1 |
| `--check` i wszystko zgodne | `plik.txt: OK` | 0 |

Obie sytuacje błędu kończą się kodem 1, ale różnią się tekstem. W skrypcie, który ma odróżnić „plik nie istnieje” od
„suma się nie zgadza”, czytaj tekst komunikatu, a nie tylko kod wyjścia.

## 6. Kiedy sięgać po te tryby

- Weryfikacja integralności pliku lub eksportu: zwykłe `b3sum`, `--check`.
- Token weryfikacyjny dla API klienta, podpis wiadomości wspólnym sekretem: `--keyed`.
- Klucze podrzędne do szyfrowania partii danych z jednego sekretu bazowego: `--derive-key`.
- Skrót dłuższy lub krótszy niż 256 bitów: `--length`.

Tryby kryptograficzne dobrze znać, żeby nie sięgać po cięższe narzędzia (`openssl`) tam, gdzie `b3sum` wystarcza. Nie
zastępują jednak podpisu cyfrowego (GPG, minisign): sama suma daje integralność, a podpis daje autentyczność wobec
odbiorcy bez wspólnego sekretu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `b3sum` · danaco-id-0249 · plik `references/tryby-blake3.md`
