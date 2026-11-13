---
skill: godot
danaco-id: danaco-id-0020
program: godot
plik: references/game-concept.md
temat: "Koncepcja gry przed kodem: rdzeń, pętla, kadr, styl, test, banały"
---

# Koncepcja gry przed kodem: rdzeń, pętla, kadr, styl, test, banały

Kiedy czytać ten plik: zawsze przed pierwszym plikiem projektu gry lub wizualizacji. Prototyp poprawny technicznie,
ale bez idei, jest typowym wynikiem agenta: kwadrat porusza się po szarym polu, zbiera kółka, licznik w rogu.
Wszystko działa i nic nie zostaje w pamięci. Idea decyduje o tym, co jest bohaterem kadru, jaka jest paleta,
co się rusza i dlaczego gracz chce zagrać drugi raz. Metoda ogólna: skill `myslenie-koncepcyjne`; tu jej
przeniesienie na ekran gry.

## Spis treści

1. Rdzeń w jednym zdaniu
2. Złoża znaczeń
3. Trzy kierunki różne ideą
4. Test koncepcji
5. Karta gry
6. Kadr, kolor, krój, światło: reguły z progami
7. Banały gier do ominięcia
8. Przykład: Latarnik

## 1. Rdzeń w jednym zdaniu

Zdanie, które mówi, co gracz ma czuć i co jest przedmiotem napięcia. Dobre: „światło to waluta i zasób: masz je,
dopóki ruszasz się po ciemności”. Złe: „wciągająca gra arcade”. Z rdzenia wynika mechanika, nie odwrotnie.

## 2. Złoża znaczeń

Wypisz skojarzenia z trzech źródeł: z rdzenia (światło, ciemność, ogień, wyczerpanie), z wybranej metafory ruchu
(latarnia, pochodnia, świetlik) i z miejsca (noc, morze, jaskinia). Wybierz złoże nieoczywiste, ale z podłożem:
ciemność jako plansza, światło jako postać. Złoże daje mechanikę (poświata ujawnia obiekty), wygląd (jedna ciepła
barwa na granatowym tle) i ton (cichy, skupiony).

## 3. Trzy kierunki różne ideą

Każdy w jednym zdaniu i różny co do **mechaniki, kadru albo bohatera**, nie co do koloru tego samego pomysłu.
Przykład dla rdzenia „zbierasz, zanim zgaśnie”:

- **Latarnik**: noc, jedna postać-światło, iskry gasną po 6 s, seria zbiera mnożnik; kadr z góry, ciemny granat i bursztyn.
- **Ogród papierowy**: jasne tło z grubym papierem, zbierasz kwiaty nim zwiędną, ruch ma tarcie jak po ścianie; wycinanki, ciepła biel.
- **Szachownica**: plansza o równej siatce, ruch skokowy co pole, zbierasz w rytm metronomu; geometria, dwie barwy, krój o twardej krzywiźnie.

Wybór: ten, który da się opowiedzieć jednym zdaniem i narysować bez zasobów zewnętrznych.

## 4. Test koncepcji

Dla każdego kierunku, przed kodem:

1. Czy da się go opowiedzieć bez słów „fajny” i „wciągający”?
2. Czy zmiana jednego elementu (barwy, bohatera, zasady) zmienia przekaz? Jeśli nie, to filtr, nie idea.
3. Czy podałby się za wzorzec konkurencji z tej samej półki? Jeśli tak, to banał.
4. Czy pętla 30 s zawiera decyzję (ryzyko, wybór celu, rezygnację), a nie samo klikanie?
5. Czy da się go narysować bez zasobów zewnętrznych tak, by wyglądał na zamierzony?

## 5. Karta gry

Zapisz przed kodem (w katalogu sesji, nie w repozytorium):

| Pole | Treść |
|---|---|
| rdzeń | jedno zdanie |
| pętla 30 s | co robi gracz, co traci, co zyskuje, kiedy przegrywa |
| kamera i kadr | z góry / z boku / izometria; rozdzielczość bazowa (zalecane 1280x720) |
| paleta | tło, akcent główny, akcent drugi; neutralne tylko dla tekstu pomocniczego |
| krój | jeden, z polskimi znakami; rozmiary: podpis, treść, bohater (np. 15 / 22 / 52) |
| światło i ruch | co świeci, co się porusza bez wejścia gracza |
| stany ekranu | start, rozgrywka, nagroda, koniec, pusty |
| ryzyka | co może się nie udać (np. czytelność obiektów w ciemności) |

## 6. Kadr, kolor, krój, światło: reguły z progami

Wynikają z przeglądu 48 wzorców i z pomiarów prototypu Latarnik (sekcja „Przykład: Latarnik” poniżej). Nie są dogmatem; odstępstwo ma mieć powód.

| Obszar | Reguła | Próg do sprawdzenia |
|---|---|---|
| bohater kadru | jeden punkt, na który patrzy oko: postać, światło lub cel | po przymrużeniu oczu widać jedną plamę |
| paleta | tło + 1 akcent główny + 1 pomocniczy; reszta to odcienie tła | najwyżej 3 odcienie spoza tła w jednym kadrze |
| tło | nie czysta czerń ani szarość: odcień o nasyceniu, np. granat 0,055/0,075/0,13 | jasność tła poniżej 0,05 przy ciemnym motywie |
| tekst | skala bohater : podpis co najmniej 3 : 1 | 52 pt / 15 pt = 3,5 |
| kontrast | tekst treści 4,5 : 1, duży tekst 3 : 1, obiekt do zebrania względem tła 3 : 1 | `scripts/ocena-zrzutu.py` |
| krawędź | HUD odsunięty od brzegu co najmniej 5% szerokości | 60 px przy 1280 |
| światło | źródło ma poświatę (blend addytywny, gradient radialny), nie tylko kolor | poświata widoczna na tle o jasności poniżej 0,05 |
| ruch | gracz przyspiesza i hamuje (`move_toward`), nie skacze do prędkości | przyspieszenie 6–10 × prędkość na sekundę |
| informacja | stan nigdy tylko kolorem: mnożnik tekstem „x3”, koniec czasu pulsem i liczbą | każdy stan ma kształt, tekst albo ruch |

## 7. Banały gier do ominięcia

| Banał | Dlaczego słaby | Zamiast |
|---|---|---|
| kwadrat na szarym polu | nic nie mówi o świecie | postać z poświatą, plansza z siatką i ramką o niskim kontraście |
| domyślny motyw Godot | szary, bez hierarchii | `motyw.tres` z jednym krojem, jednym akcentem i stylem fokusu |
| tęczowe monety | brak jednej barwy | jeden akcent, obiekty w drugim akcencie |
| napis „Game Over” białym na czarnym | brak charakteru | tekst z fabuły gry („Latarnia zgasła”) i wynik w barwie akcentu |
| licznik FPS i debug w rogu | ślad pracy, nie gry | żadnych napisów deweloperskich w gotowym ekranie |
| emoji jako ikony | niespójna kreska | kształt rysowany w `_draw()` albo SVG z `inkscape` |
| losowość bez ziarna | testy niepowtarzalne | `RandomNumberGenerator` z `seed` |

## 8. Przykład: Latarnik

Rdzeń: „światło to waluta: zbierasz iskry, zanim zgasną, a ciemność jest planszą”. Złoże: latarnia morska, noc.
Wybrany kierunek spośród trzech powyżej: pierwszy, bo mechanika (poświata ujawnia obiekty, iskry mają licznik życia)
niesie ideę bez zasobów zewnętrznych. Karta: kadr z góry 1280x720, paleta granat `#0e1321` + bursztyn `#ffb347`
(gracz, wynik) + morski `#4fd1c5` (iskry, mnożnik), krój Sora 15/22/52, poświata addytywna wokół gracza, pierścień
odliczający życie iskry. Pełny przebieg z pomiarami: `example-lighthouse-keeper.md`; kod w `assets/gra-szablon/`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `godot` · danaco-id-0020 · plik `references/game-concept.md`
