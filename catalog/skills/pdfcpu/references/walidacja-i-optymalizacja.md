---
skill: pdfcpu
danaco-id: danaco-id-0429
program: pdfcpu
plik: references/walidacja-i-optymalizacja.md
temat: "Walidacja relaxed i strict, optymalizacja, rozmiar, naprawa"
---

# Walidacja i optymalizacja

Kiedy czytać ten plik: gdy plik budzi wątpliwości (nie otwiera się, błąd w programie odbiorcy), przed wysyłką
ważnego dokumentu, albo gdy plik jest większy, niż powinien.

## 1. Walidacja

```bash
pdfcpu validate plik.pdf                    # relaxed (domyślny): twarda kontrola
pdfcpu validate -m strict plik.pdf          # pedantyczna zgodność ze specyfikacją
pdfcpu validate -q plik.pdf; echo $?        # w skryptach: sam kod
```

| Tryb | Kiedy | Uwaga |
|---|---|---|
| relaxed | zawsze jako kontrola przed wysyłką | zgłasza uszkodzone obiekty, brak głównego słownika, błędny xref |
| strict | gdy odbiorca wymaga zgodności (archiwum, przetarg) | zgłasza `invalid date` dla dat `D:20261010…Z` z `typst` i `img2pdf`, choć są poprawne w PDF 2.0 |

Komunikat błędu mówi, gdzie jest problem: `read context: root version: missing root dict` oznacza plik, który nie jest PDF
(albo jest ucięty). Zdarza się, że relaxed przepuszcza plik, który czytnik odrzuca; obejrzyj wtedy zrzut.

Kolejność naprawy: `pdfcpu validate` → `qpdf --check` → `qpdf we.pdf naprawiony.pdf` (kod 3 = ostrzeżenia przy udanej
naprawie) → `mutool clean we.pdf wy.pdf` → ponowna walidacja i zrzut.

Zgodność z PDF/A i PDF/UA to nie `validate`, tylko `verapdf`.

## 2. Optymalizacja

```bash
pdfcpu optimize we.pdf wy.pdf
ls -l we.pdf wy.pdf
```

`optimize` usuwa zdublowane zasoby (fonty, obrazy, słowniki) i zwija strukturę; nie przekodowuje zdjęć. Zyski:

| Plik | Efekt |
|---|---|
| złożony z kilku PDF z tym samym fontem (`merge`) | zwykle wyraźny: font zostaje raz |
| utworzony przez `pdfcpu create` | zerowy (30 681 B przed i po, zmierzone) |
| katalog ze zdjęciami wysokiej rozdzielczości | niewielki: o rozmiarze decyduje obraz |

Przy dużych zdjęciach: `mutool clean -gggz` z próbkowaniem albo `gs -dPDFSETTINGS=/ebook` (mniejszy plik, niższa jakość;
sprawdź zrzut). `optimize` raz na końcu łańcucha, przed szyfrowaniem.

## 3. Czego nie obiecuj

- „Plik jest poprawny” po samym `validate`: poprawna struktura nie znaczy poprawnego wyglądu.
- „Plik jest mały”: podaj liczby (rozmiar przed i po) i zrzut po optymalizacji.
- „Plik jest zgodny z PDF/A”: tylko po `verapdf`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pdfcpu` · danaco-id-0429 · plik `references/walidacja-i-optymalizacja.md`
