---
skill: szukaj-zdjec
danaco-id: danaco-id-0614
program: szukaj-zdjec
plik: references/pomiary-rozmiary-i-licencje.md
temat: "szukaj-zdjec: czasy wyszukiwania i pobierania, rozmiary zdjęć z Openverse i Wikimedia, opcja --duze, filtr --komercyjne a licencje SA i ND, kolejność preferencji licencji, pole uznanie"
---

# Pomiary, rozmiary i licencje w szukaj-zdjec

**Kiedy czytać ten plik.** Sięgnij po niego, gdy wybierasz zdjęcie do konkretnego użycia (strona, druk, tło), oceniasz czas i liczbę pobieranych plików, albo ustalasz, jakie licencje przepuszcza filtr `--komercyjne`. Pomiary z 02.10.2026 (zapytanie „autumn forest”, domyślnie Openverse i Wikimedia) oraz próby z rejestru z 01.10.2026.

## Rozmiary pobranych zdjęć

| Źródło | Rozmiar pobranego pliku | Uwagi |
|---|---|---|
| Openverse bez `--duze` | 1024×683, 1024×768, 680×1024, 500×334, 500×375 | tylko do małych formatów w sieci |
| Openverse z `--duze` | od 2048×1360 do 6000×4000 (10 z 10 wyników co najmniej 2048 px) | druk i tła pełnoekranowe |
| Wikimedia | do 3840 px (podgląd); oryginał 5000×4348 zapisany jako 3840×3339 | program pobiera `url_podgladu` |

- Oryginał z Wikimedia pobierzesz osobno z adresu `url_obrazu` (sprawdzony wymiar 5000×4348).
- Opcja `--duze` nie dotyczy Wikimedia; rozmiar zdjęć z tego źródła nie jest sterowalny tą flagą.
- Opcja `--duze` działa dla Openverse i Pexels.

## Czasy

| Wywołanie | Czas |
|---|---|
| wyszukiwanie podstawowe, dwa źródła | 1,854 s |
| pobranie 4 plików (do 3,86 MB) | 6,516 s |
| samo Openverse | 2,990 s |
| samo Wikimedia | 0,810 s |
| orientacja pozioma | 2,044 s |
| zdjęcia duże | 1,221 s |
| orientacja kwadratowa | 0,677 s |
| trzy filtry naraz | 2,480 s |
| Pexels lub Unsplash bez klucza | poniżej 0,04 s |

Dodatkowe filtry nie wydłużają zauważalnie wyszukiwania. Czas zależy głównie od liczby źródeł i rozmiaru pobieranych plików.

## Licencje w wyniku

- W jednym wyniku zapytania „autumn forest” trafiły się: CC BY 2.0 (6), domena publiczna (3), CC BY 4.0 (3), CC BY-SA (3) i CC0 (1).
- Bez `--komercyjne` wynik obejmuje wszystkie licencje, także niekomercyjne i zakazujące przeróbek (np. CC BY-NC-ND).
- `--komercyjne` usuwa licencje NC, ale zostawia SA i ND.
- Pole `uznanie` to gotowy angielski tekst uznania autorstwa.

## Kolejność preferencji do grafik reklamowych

1. CC0 i domena publiczna.
2. CC BY (wymaga autora).
3. CC BY-SA (wymusza licencję na przeróbce).
4. Nigdy ND ani NC.

## Zawartość pliku z metadanymi

Obok każdego pobranego obrazu powstaje plik `.json` z polami: `tytul`, `autor`, `licencja`, `url_licencji`, `url_obrazu`, `url_strony`, `szerokosc`, `wysokosc`, `uznanie`.
Nazwy plików mają postać `źródło-numer.jpg`, np. `openverse-01.jpg`, a metadane leżą w `openverse-01.jpg.json`.

## Limit liczby plików

Każde zdjęcie to dwa pliki (obraz i `.json`), więc `--pobierz` z dużym `-n` i wieloma źródłami szybko zwiększa liczbę plików. Liczba wyników `-n` dotyczy każdego źródła osobno (do 50).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `szukaj-zdjec` · danaco-id-0614 · plik `references/pomiary-rozmiary-i-licencje.md`
