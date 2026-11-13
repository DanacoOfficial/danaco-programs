---
skill: danaco-faces
danaco-id: danaco-id-0098
program: danaco-faces
plik: references/quality-and-evaluation.md
temat: "Kolejność obróbki, dobór siły rekonstrukcji, ocena jakości przed i po, czasy na CPU, zdjęcia archiwalne"
---

# Jakość przywracania twarzy i ocena wyniku

Kiedy czytać ten plik: gdy przygotowujesz zdjęcie dla klienta (portret, awatar, zdjęcie archiwalne),
wybierasz siłę rekonstrukcji, oceniasz wynik albo planujesz obróbkę wielu zdjęć.

## Kolejność obróbki

1. Kadr i orientacja (obrót, przycięcie) — detektor słabo widzi twarze obrócone o 90° i bardzo małe.
2. Szum i tło całego kadru: `--tlo` (Real-ESRGAN x2) albo osobny program do powiększania; GFPGAN zmienia
   tylko obszar twarzy — tło, ubranie i napisy zostają zaszumione.
3. Twarze: `scripts/przywroc-twarze.py`, model ładowany raz dla całej listy plików.
4. Usunięcie tła, kompresja, metadane — dopiero na końcu (usunięcie tła przed GFPGAN pogarsza detekcję).

## Siła rekonstrukcji

GFPGAN dorysowuje szczegóły (rzęsy, zęby, fakturę skóry). Na zdjęciach rodzinnych i archiwalnych pełna
siła potrafi zmienić rysy osoby. Przygotuj warianty `--mieszanie 0.5`, `0.7` i `1.0`, złóż je
`scripts/zestawienie.py` z oryginałem i daj klientowi wybór. Na materiałach dokumentalnych i prawnych
(identyfikacja osoby) wynik nie może zastąpić oryginału — to rekonstrukcja, nie odtworzenie.

## Ocena wyniku

- Licz twarze: skrypt wypisuje `twarzy N`; 0 to brak detekcji (kod wyjścia 2), nie błąd modelu.
- Oglądaj zestawienie przed i po w pełnej rozdzielczości: oczy (symetria, odbicia), zęby, granica wklejonej
  twarzy z włosami i tłem, zgodność koloru skóry z szyją.
- Nie oceniaj ostrości wariancją Laplace'a: szum podbija tę miarę, więc zaszumione wejście wypada
  „ostrzej” niż czysty wynik (pomiar 01.10.2026: 372,9 przed, 115,1 po przy wizualnie lepszym wyniku).
  Do liczbowego porównania używaj miar percepcyjnych z programu oceny jakości obrazu.

## Czasy na tym serwerze (CPU, 10.10.2026, przy obciążeniu innymi zadaniami)

| Operacja | Czas |
|---|---|
| wczytanie GFPGAN | 0,8 s (z Real-ESRGAN 2,6 s) |
| portret 256 px → 512 px, jedna twarz | 1,9 s |
| zdjęcie z dwiema twarzami 512×256 → 1024×512 | 3,9 s |
| portret z `--tlo` (Real-ESRGAN x2) | 9,0 s |
| detekcja dwóch twarzy do anonimizacji | poniżej 1 s po wczytaniu modelu |

Czas rośnie z liczbą twarzy i rozdzielczością. Przy wsadzie uruchamiaj jeden proces z listą plików,
`nice -n 10`, `OMP_NUM_THREADS` najwyżej 8.

## Dane osobowe

Twarze to dane osobowe: pliki trzymaj w katalogu zadania, nie w katalogach wspólnych, a po oddaniu
pracy usuń kopie robocze. Metadane EXIF (data, GPS, urządzenie) świadomie zachowaj albo usuń przed
wysłaniem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-faces` · danaco-id-0098 · plik `references/quality-and-evaluation.md`
