---
skill: fastwan
danaco-id: danaco-id-1129
program: fastwan
plik: references/bledy-typowe-agenta.md
temat: "Czego agent zwykle nie robi albo robi źle przy generowaniu ujęć wideo i jak to naprawić"
---

# Błędy typowe agenta

## Kiedy czytać ten plik

Przed pierwszym ujęciem w zleceniu i gdy wynik rozczarowuje. Każdy błąd ma postać: co agent robi, dlaczego to szkodzi, jak robić.

| Błąd | Dlaczego szkodzi | Jak robić |
|---|---|---|
| generuje od razu 17 klatek w docelowym rozmiarze | 3–4 minuty i 23,5 GB na jedno losowanie; wada widoczna już na 5 klatkach | najpierw trzy warianty po 5 klatek (`warianty.sh`), potem jedno ujęcie docelowe |
| oddaje pierwszy wynik | rozrzut między ziarnami jest większy niż między opisami | co najmniej trzy ziarna i wybór wzrokiem |
| ufa kodowi wyjścia 0 | proces kończy się sukcesem także przy filmie statycznym lub rozpadniętym | miary z `miary.tsv` i obejrzenie siatki narzędziem Read |
| schodzi do 192×320, bo szybciej | postać zniekształcona, więc ocena wariantów nie ma sensu; zaoszczędzone 60 s kosztuje wybór na ślepo | najmniejszy sensowny rozmiar to 352×640 (pion) lub 384×384 |
| opis „calm, subtle motion” | brak czasownika ruchu daje klatki jak zdjęcie (ruch poniżej 0,008) | czasownik i kierunek: `steam rises slowly`, `the camera pushes in` |
| dwa lub trzy ruchy w jednym ujęciu | model uśrednia je w rozmycie | jedno ujęcie, jeden ruch; reszta w montażu |
| prosi model o napis, logo lub tekst na kubku | model nie pisze tekstu; wychodzą znaki-widma | napis dokłada `ffmpeg` (`integracje.md`) |
| opisuje to, co już widać na zdjęciu startowym | nie wnosi ruchu | opisz zmianę: co ma się zdarzyć |
| zdjęcie poziome do kadru pionowego | zniekształcenie lub przycięcie | przytnij zdjęcie do proporcji wyniku przed generowaniem |
| zmienia ziarno i opis naraz | nie wiadomo, co poprawiło wynik | porównując opisy trzymaj ziarno; porównując ziarna trzymaj opis |
| powiększa wariant innym ziarnem lub opisem | to jest inne ujęcie, wybór przepada | to samo ziarno, ten sam opis, większy rozmiar |
| 17 klatek portretu, a potem dalej „na jednym oddechu” | twarz odpływa od zdjęcia | sklejaj ujęcia, każde z ostatniej klatki poprzedniego |
| każde ujęcie to najazd na twarz w studiu | ujęcie bez myśli, płaskie | karta ujęcia: co się zmienia i dlaczego to niesie sens (`przeplyw-pracy.md`) |
| dwa procesy dyfuzyjne naraz | brak pamięci, oba giną | `free -g`, jedno generowanie, ciężka próba przez kolejkę |
| plik wynikowy w bieżącym katalogu | gubi się lub trafia do katalogu zarządzanego | `-o` w katalogu projektu |

## Przykład: słaby i dobry opis

Słaby: `beautiful cinematic video of a cup, amazing quality, subtle motion` — przymiotniki bez podmiotu i ruchu, wynik jak
zdjęcie.

Dobry: `close-up of a ceramic cup on a dark wooden table, thin steam rises slowly from the cup, the camera pushes in
slightly, warm soft window light from the left` — podmiot i kadr, jeden ruch kamery, jeden ruch w kadrze, światło.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fastwan` · danaco-id-1129 · plik `references/bledy-typowe-agenta.md`
