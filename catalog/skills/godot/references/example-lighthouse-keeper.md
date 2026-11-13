---
skill: godot
danaco-id: danaco-id-0020
program: godot
plik: references/example-lighthouse-keeper.md
temat: "Rozpracowany przykład: gra Latarnik od koncepcji do eksportu, z pomiarami"
---

# Rozpracowany przykład: Latarnik

Kiedy czytać ten plik: gdy chcesz zobaczyć cały obrót pracy na realnej grze: zlecenie, przegląd wzorców, koncepcja,
logika z testami, sceny, zrzuty, poprawki, eksport. Kod gry jest w `assets/gra-szablon/` (7 testów logiki, 4 sceny,
motyw); wszystkie liczby poniżej zmierzono na danaco-nexus 10.10.2026.

## Spis treści

1. Zlecenie
2. Przegląd wzorców
3. Koncepcja
4. Logika przed grafiką
5. Pierwsze zrzuty i dwie poprawki
6. Stany i pomiar
7. Eksport
8. Co z przykładu przenieść

## 1. Zlecenie

„Zrób krótką grę zręcznościową na przeglądarkę i pulpit, klawiatura, runda do minuty, ma wyglądać dopracowanie.”
Rdzeń z rozmowy: refleks i ryzyko, bez opowieści. Platformy: Web, Linux, Windows.

## 2. Przegląd wzorców

Grupa `web`, 3 arkusze po 24 wzorce. Trzy cechy wspólne najlepszych: jedna ciemna lub jednobarwna scena z jednym
akcentem; typografia jako bohater (liczba kilkukrotnie większa od podpisu); detal rysowany (pierścienie, poświata,
siatka) zamiast gotowych ikon. Trzy banały do ominięcia: szary panel domyślnego motywu, równe karty bez hierarchii,
kolor jako jedyny sygnał.

## 3. Koncepcja

Rdzeń: „światło to waluta: zbierasz iskry, zanim zgasną; ciemność jest planszą”. Trzy kierunki (Latarnik, Ogród
papierowy, Szachownica; opisane w `game-concept.md`) różnią się mechaniką i bohaterem. Wybrany Latarnik, bo idea
(poświata ujawnia obiekty, iskry mają licznik życia) obchodzi się bez zasobów zewnętrznych. Karta: kadr z góry 1280x720,
paleta `#0e1321` / `#ffb347` / `#4fd1c5`, krój Sora 15/22/52, runda 45 s, mnożnik do x5 z oknem serii 1,6 s.

## 4. Logika przed grafiką

`StanGry` (punkty, mnożnik, czas, koniec; sygnały) i `GeneratorIskier` (pozycja poza strefą gracza) napisane i
przetestowane, zanim powstała pierwsza scena: 7 testów, kod 0. Czas przekazywany jawnie, losowanie z ziarnem. Dopiero
potem sceny `gracz`, `iskra`, `hud`, `plansza` i motyw.

## 5. Pierwsze zrzuty i dwie poprawki

Pierwszy zrzut sekwencji (`"20:-;100:ruch_prawo+ruch_gora;200:-;300:x30"`) pokazał trzy wady, których żaden test
nie wykrył:

| Wada na zrzucie | Przyczyna | Poprawka |
|---|---|---|
| gracz wyszedł nad ramkę areny (w prawym górnym rogu poza obrysem) | domyślny obszar ruchu w `Gracz` różnił się od narysowanej ramki | jedna stała `OBSZAR` w `plansza.gd`, przekazywana graczowi w `_ready()` |
| poświata ledwo widoczna na granacie | alfa 0,55, skala 1,6 | alfa 0,8, skala 2,2, gradient z górką (`0.3` w środku) |
| iskry zbyt drobne, pierścień ginie | promień 11 | promień 14 |

Drugi zrzut potwierdził poprawki: gracz zatrzymuje się na ramce, poświata czytelnie ujawnia obiekty.

## 6. Stany i pomiar

Obejrzane stany: start (45 s, trzy iskry), rozgrywka (gracz i poświata w ruchu), nagroda (wynik 10 po zbiorze, zrzut
z filmu `FILM=...`), koniec (`x30`: panel „Latarnia zgasła”, wynik, przycisk z widocznym obrysem fokusu).

Pomiar `ocena-zrzutu.py` na zrzucie końca rundy:

| Obszar | Kontrast | Udział treści | Uwaga |
|---|---|---|---|
| cały kadr | 11,7 | 0,18 | jasność 0,028 (ciemny motyw) |
| wynik (bursztyn na granacie) | 10,4 | 0,08 | powyżej progu 4,5 |
| czas (biały na poświacie) | 7,56 | 0,77 | poświata obniża kontrast, nadal powyżej progu |
| przycisk (ciemny tekst na bursztynie) | 10,4 | 0,22 | |

Skala tekstu 52 / 15 = 3,5 (próg 3). Wyniki gry: seria zbiórek co 0,5 s daje 10 + 20 + 30, przerwa dłuższa niż 1,6 s
zeruje mnożnik (testy).

## 7. Eksport

Presety Linux, Web, Web z wątkami, Windows: wszystkie cztery kody 0. Rozmiary: Linux 73,6 MB (jeden plik),
Windows 109,4 MB, Web `index.wasm` 39,5 MB (z wątkami 38,8 MB), `index.pck` 89 KB (testy i zrzuty wyłączone).
Linux uruchomiony z `--headless --quit-after 5` wypisał wersję silnika. Web z wątkami przez `scripts/serwer-web.py`
(nagłówki COOP i COEP): gra działa, zrzut z Chromium obejrzany. Ten sam eksport z `python3 -m http.server` bez nagłówków
pokazał ekran błędu o braku `Cross-Origin Isolation` i `SharedArrayBuffer` (pomiar zwrócił `ok`: błąd widać dopiero
na obejrzanym zrzucie). Przed eksportem do `build/` dodano pusty `build/.gdignore`; bez niego eksport zostawiał pliki
`.import` w katalogu wyniku.

## 8. Co z przykładu przenieść

1. Logika i testy przed scenami; sceny dopiero na zielonych testach.
2. Idea z rdzenia steruje mechaniką, paletą i kadrem; nic z zewnątrz.
3. Zrzut po każdej zmianie wyglądu; poprawiasz jedną wadę na obrót.
4. Jedno źródło prawdy dla wymiarów (`OBSZAR`), jeden motyw dla interfejsu.
5. Eksport sprawdzony w miejscu docelowym, nie tylko kodem wyjścia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `godot` · danaco-id-0020 · plik `references/example-lighthouse-keeper.md`
