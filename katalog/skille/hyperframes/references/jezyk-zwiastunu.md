---
skill: hyperframes
danaco-id: danaco-id-1139
program: hyperframes
plik: references/jezyk-zwiastunu.md
temat: "Język zwiastunu kinowego: anatomia 30 sekund, rytm, hierarchia, kamera, światło i ziarno z progami"
---

# Język zwiastunu kinowego

## Kiedy czytać ten plik

Czytaj, gdy film ma wyglądać jak zwiastun, a nie jak prezentacja: zapowiedź produktu, plansza premierowa, intro
kanału, film o wydarzeniu. Reguły zmierzono na szablonie `assets/zwiastun-30s.html` (obejrzane klatki, ocena
rytmu w `ocena-klatek.md`); liczby traktuj jako punkt wyjścia do strojenia, nie jako prawo.

## Po czym widz poznaje „slajdy”

Slajd: wszystkie elementy wjeżdżają tym samym ruchem w tym samym czasie, każda scena trwa tyle samo, tło jest
wszędzie takie samo, ruchu nie ma w pauzach. Zwiastun: **zmienne tempo**, twarde cięcia zamiast przenikania,
pauza przed uderzeniem, jeden bohater w kadrze, kamera, która nigdy nie stoi, i tekst jako obraz, nie podpis.

## Anatomia 30 sekund

| Czas | Rola | Co dzieje się w kadrze | Dlaczego |
|---|---|---|---|
| 0–2,6 s | otwarcie | czerń, linia światła rozwija się od środka, pod nią zapowiedź drobnym pismem; cięcie do czerni | widz uczy się rytmu: powoli, cicho, z obietnicą |
| 2,6–10,2 s | dwa zdania | słowo po słowie z rozmyciem do ostrości, powolny najazd (skala 1 do 1,07), czerń 0,2 s między zdaniami | budowa napięcia; zdanie ma nieść przekaz bez obrazu |
| 10,4–19 s | uderzenia | pojedyncze słowa w ogromnym kroju, każde krótsze od poprzedniego (mnożnik 0,78), błysk na trafieniu | przyspieszenie to „montaż”; bez niego film jest jednostajny |
| 19–21 s | cisza | czerń i jedno ciche zdanie | kontrast dla uderzenia tytułu; pauza jest częścią rytmu |
| 21–27 s | tytuł | odsłonięcie według wybranego kierunku, dwie linie akcentu | punkt kulminacyjny, jeden, nie trzy |
| 27–30 s | plansza końcowa | rok i podpis, zejście do czerni w 0,6 s | klatka do miniatury i do zapamiętania |

Proporcje: najwięcej czasu ma otwarcie i zdania (ok. 40%), uderzenia ok. 30%, pauza z tytułem ok. 20%. Zmiana
długości filmu zmienia proporcje, nie liczbę ról: film 15 s ma te same role w skrócie (jedno zdanie, trzy uderzenia).

## Rytm: liczby

- Czas pojedynczego uderzenia: od 2,4 s (pierwsze) do 0,55 s (ostatnie); każde krótsze o 20–25%. Poniżej 0,45 s
  słowo przestaje być czytelne.
- Czerń między scenami 0,15–0,3 s. Dłuższa czerń niż 3 s w środku filmu to dziura, nie pauza.
- Wejście słowa w zdaniu 0,5 s, odstęp między słowami 0,3 s; wszystkie słowa zdania widoczne razem co najmniej
  1 s, bo tyle czyta się krótkie zdanie.
- Uderzenie: skala 1,28 do 1 w 0,2 s `expo.out` i biały błysk 0,55 do 0 w 0,3 s. Ten sam ruch w każdym
  uderzeniu jest zaletą (rytm), różnicą ma być długość.
- Ostatnia klatka tytułu stoi co najmniej 2 s: dźwięk może wtedy wybrzmieć, a widz przeczytać nazwę.

## Hierarchia i typografia

- Dwa poziomy skali na kadr: ogromny (240–330 px, krój wąski i ciężki) i drobny (22–30 px, szeroki rozstaw
  0,4–0,6 em). Skoku mniejszego niż 5 razy widz nie odczyta jako hierarchii.
- Jeden krój w rodzinie zmiennej wystarczy: `Archivo` ma oś szerokości (`font-stretch` 62–125%), więc uderzenie jest
  wąskie i ciężkie, a tytuł szeroki i rozstawiony; to jedna decyzja projektowa zamiast dwóch krojów.
- Wersaliki z rozstawem dla zapowiedzi, tytułu i podpisów; litery małe tylko w tekście, który ma brzmieć jak głos.
- Kolor: czerń prawie pełna (`#050506`), biel lekko ciepła (`#f1f0ec`), jeden akcent (`#e9b44c`) użyty do jednej
  rzeczy: światła (linia, podkreślenie tytułu, rok). Akcent na wszystkim przestaje być akcentem.

## Kamera, światło i faktura

- **Najazd kamery:** każda scena ma `scale` 1 do 1,03–1,07 w całym czasie trwania, `ease: "none"`. Ruch jest ledwo
  widoczny i właśnie dlatego kadr „żyje”. Najazd większy niż 10% rozmywa tekst.
- **Wstrząs:** 5–6 przesunięć po 0,05 s o malejącej amplitudzie (14, 11, 8, 5, 2, 0 px), zawsze z tablicy, nigdy
  z `Math.random()`. Wstrząs tylko na uderzeniu tytułu albo ostatniego słowa.
- **Światło:** linia z `box-shadow` w kolorze akcentu i `scaleX` od środka (`expo.inOut`); przesuw światła przez
  tekst to `background-position` gradientu z `background-clip: text`.
- **Ziarno:** kafel szumu SVG w `mix-blend-mode: screen`, krycie 0,07–0,10, przesuwany `steps(900)` na 30 s,
  czyli 30 przesunięć na sekundę. Gładki dryf wygląda jak tapeta, skokowy jak taśma.
- **Winieta:** radialne przyciemnienie krawędzi do 0,65; centrum kadru bez zmian.
- **Pasy kinowe 2,39:1:** dwa czarne pasy po 138 px na płótnie 1920x1080. Pasy dają „kino” w jednej linijce, ale
  ucinają pole bezpieczne: tekst ma leżeć między pasami (od y = 138 do y = 942).

## Lista kontrolna

- Dźwięk bez obrazu opowiada całość? Zwiastun ma działać na zasadzie: obraz bez dźwięku jest czytelny, dźwięk bez
  obrazu jest rytmem.
- W filmie jest co najmniej jedna pauza, jedno przyspieszenie i jedno uderzenie (rytm).
- Najdłuższy odcinek bez ruchu poniżej 3 s (poza ostatnią klatką).
- Jeden kolor akcentu, dwa poziomy skali, jeden krój.
- Ostatnia klatka daje się użyć jako miniatura.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hyperframes` · danaco-id-1139 · plik `references/jezyk-zwiastunu.md`
