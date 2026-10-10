---
skill: fastwan
danaco-id: danaco-id-1129
program: fastwan
plik: references/diagnoza.md
temat: "Diagnoza FastWan: objaw, przyczyna, naprawa oraz lista kontrolna przed i po generowaniu"
---

# Diagnoza

## Kiedy czytać ten plik

Czytaj, gdy `fastwan` kończy się błędem, nie tworzy pliku albo daje film, który wygląda źle.

## Objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak pliku wyniku, w logu `ERROR` | zła ścieżka `-i`, zapis do katalogu bez uprawnień | `ujecie.sh` sprawdza zdjęcie; `-o` w katalogu projektu |
| proces zabity, brak pamięci | drugi proces dyfuzyjny albo 17+ klatek w dużym rozmiarze | `free -g`, jeden proces, mniej klatek, `--vae-tiling` |
| postać bez twarzy, plamy | rozdzielczość poniżej 320 px | 352×640 albo 384×384 |
| klatki prawie identyczne | opis bez nazwanego ruchu | czasownik ruchu i kierunek (`opis-ujecia.md`) |
| kolorowe plamki światła | niskie klatkaż i szum modelu przy opisie bez zdjęcia | zdjęcie startowe, inne ziarno |
| twarz odpływa od zdjęcia | zbyt długie ujęcie | 17 klatek lub mniej, sklejanie ujęć |
| `unknown argument` i cała pomoc | literówka w opcji `sd-cli` | `sd-cpp --help` |
| ostrzeżenie `total_steps != custom_sigmas_count - 1` | sigmy ustawiają 3 kroki | zamierzone, pomiń |
| `auto-fit: no GPU devices` | brak GPU | informacja, praca na CPU |
| film 0,3 s zamiast sekundy | 5 klatek przy 16 kl./s | 17 klatek to ok. 1 s |

## Lista kontrolna

Przed generowaniem:
1. Opis po angielsku z nazwanym ruchem; jeden ruch na ujęcie.
2. Zdjęcie startowe w proporcjach wyniku.
3. Boki wielokrotnością 32, klatki `4n+1`, `-o` w katalogu projektu.
4. `free -g`: co najmniej 24 GB wolnej pamięci.

Po generowaniu:
1. `ffprobe`: wymiary i liczba klatek zgodne z zamówieniem.
2. `siatka-klatek.sh` i obejrzenie siatki narzędziem Read: czy ruch jest widoczny, czy twarz i dłonie są spójne.
3. Dopiero potem przekodowanie do MP4 i dołożenie napisów lub dźwięku.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fastwan` · danaco-id-1129 · plik `references/diagnoza.md`
