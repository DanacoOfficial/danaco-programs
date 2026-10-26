---
skill: godot
danaco-id: danaco-id-0020
program: godot
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do gry: koncepcja, prototyp, zrzut, ocena, poprawka, eksport"
---

# Od zlecenia do gry: koncepcja, prototyp, zrzut, ocena, poprawka, eksport

Kiedy czytać ten plik: na początku każdego zlecenia „zrób grę”, „zrób interaktywną wizualizację”,
„prototyp mechaniki”. Daje kolejność kroków i decyzje na każdym etapie. Model piszący grę z głowy oddaje
projekt, który się uruchamia, ale wygląda jak ćwiczenie z samouczka: szary interfejs z domyślnym motywem,
prostokąty bez światła, logika sklejona z węzłami (nietestowalna), eksport nigdy nie sprawdzony w przeglądarce.
Kolejność poniżej temu zapobiega, bo każdy krok kończy się czymś, co da się zmierzyć albo obejrzeć.

## Spis treści

1. Kolejność kroków i budżet czasu
2. Krok 1: zlecenie na rdzeń i ograniczenia
3. Krok 2: przegląd wzorców
4. Krok 3: koncepcja
5. Krok 4: szkielet i logika przed grafiką
6. Krok 5: sceny, interfejs, zrzut
7. Krok 6: ocena i poprawka
8. Krok 7: eksport i kontrola celu
9. Kiedy wracać do koncepcji

## 1. Kolejność kroków i budżet czasu

| Krok | Wynik | Narzędzie | Orientacyjny czas |
|---|---|---|---|
| 1 zlecenie | rdzeń w zdaniu, platformy, sterowanie, długość sesji | rozmowa | 2 min |
| 2 wzorce | 3 cechy wspólne dobrych i 3 banały | `wzorce-przegladaj` | 3 min |
| 3 koncepcja | 3 różne kierunki, wybór, karta gry | `koncepcja-gry.md` | 10 min |
| 4 szkielet i logika | projekt z testami logiki na zielono | `scripts/nowy-projekt.sh`, `scripts/testy.sh` | 10 min |
| 5 sceny i UI | pierwsze zrzuty stanów gry | `scripts/zrzut-sekwencji.sh` | 15 min |
| 6 ocena | pomiar i obejrzenie, najwyżej 3 poprawki | `scripts/ocena-zrzutu.py`, Read | 10 min |
| 7 eksport | Linux, Web (obejrzany w przeglądarce), Windows | `export_presets.cfg`, `playwright` | 10 min |

Jeden obrót kroków 5–6 to około dwóch minut: zrzut sekwencji trwa 5–6 s, pomiar ułamek sekundy. Dlatego
iteruje się tanio, a drogie rzeczy (eksport Web, film) zostawia na koniec.

## 2. Krok 1: zlecenie na rdzeń i ograniczenia

Ustal pięć rzeczy, zanim otworzysz edytor tekstu:

1. **Rdzeń w jednym zdaniu**, co gracz ma czuć. „Zbierasz światło, zanim zgaśnie” jest rdzeniem; „gra zręcznościowa” nie jest.
2. **Platforma docelowa**: Web (tylko `gl_compatibility`, klawiatura i mysz, rozmiar pobrania ma znaczenie), Linux/Windows
   (pad, pełny ekran), albo wizualizacja bez celu wydania (wtedy liczy się kadr i zrzut).
3. **Sterowanie**: które akcje (cztery kierunki, jedna akcja, mysz). Od tego zależą akcje w mapie wejścia.
4. **Długość sesji**: pętla podstawowa ma się zamknąć w 30–60 s. Dłuższa pętla nie mieści się w jednym zrzucie ani teście.
5. **Zasoby**: model 3D zrobi `blender`, ikony i znaki `inkscape`, muzykę dział `dzwiek`. Bez nich grafikę buduje się
   proceduralnie (kształty w `_draw()`, gradienty, światło): wygląda spójnie i nie niesie cudzych plików.

## 3. Krok 2: przegląd wzorców

Hook wymaga przeglądu galerii przed pracą wizualną. Dla gier i interaktywnych wizualizacji użyj grupy `web`
(interfejsy aplikacji, strony, komponenty): to najbliższy materiał dla ekranu gry, bo galeria nie ma osobnej
kategorii gier.

```bash
wzorce-przegladaj arkusz -k web --arkuszy 2 --kolumny 6 --wiersze 4
wzorce-przegladaj losowo -k web --arkuszy 1 --kolumny 6 --wiersze 4
```

Obejrzyj każdy wskazany arkusz (Read) i zapisz trzy cechy wspólne najlepszych wzorców oraz trzy banały. Z przeglądu
48 wzorców (10.10.2026) przenoszą się na ekran gry trzy rzeczy: jedna dominująca barwa tła z jednym akcentem
(reszta neutralna), duża skala typografii jako bohater ekranu (liczba punktów kilkukrotnie większa od podpisu)
oraz brak szarej „zupy” (każdy element ma rolę: tło, treść, akcent). Banały do ominięcia: domyślny motyw Godot
(szary panel, biały tekst), siatka równych kart bez hierarchii, kolor jako jedyny nośnik informacji.

## 4. Krok 3: koncepcja

Plik `koncepcja-gry.md`. Nie piszesz kodu, dopóki nie masz karty gry: rdzeń, pętla 30 s, kadr, paleta (3 barwy
z rolami), krój, światło i ruch. Trzy kierunki muszą się różnić ideą, nie kolorem.

## 5. Krok 4: szkielet i logika przed grafiką

```bash
bash $SKILL_DIR/scripts/nowy-projekt.sh /ścieżka/do/projektu "Nazwa gry"
cd /ścieżka/do/projektu && bash $SKILL_DIR/scripts/testy.sh
```

Wzorzec `assets/gra-szablon` ma gotowe: mapę wejścia, motyw interfejsu z krojem, stan gry jako klasę bez węzłów,
sceny rozdzielone na rolę (plansza, gracz, obiekt do zebrania, interfejs), testy na zielono i presety eksportu.
Zamiast pisać od zera, zmieniasz: zasady w `skrypty/stan_gry.gd`, obiekty w scenach, wygląd w `motyw.tres`.
Logikę (punkty, czas, zasady rozmieszczenia, warunki końca) pisz i testuj **przed** scenami: `testy-logiki.md`.
Gra, której zasady przechodzą testy, daje zrzutom pewność, że widzisz błąd wyglądu, a nie błąd reguły.

## 6. Krok 5: sceny, interfejs, zrzut

Sceny pisane tekstowo: `sceny-tscn-tekstowo.md`. Interfejs i sterowanie: `sterowanie-i-interfejs.md`.
Zrzuty stanów, nie jeden zrzut: start, środek rozgrywki, seria (stan nagrody), koniec rundy, stan pusty.

```bash
bash $SKILL_DIR/scripts/zrzut-sekwencji.sh res://sceny/plansza.tscn zrzuty/gra "30:-;120:ruch_prawo+ruch_gora;200:x30;330:-"
```

## 7. Krok 6: ocena i poprawka

Pomiar (`scripts/ocena-zrzutu.py`) i obejrzenie (Read) według `zrzuty-i-ocena.md`. Poprawiasz **jedną** wadę na obrót
i robisz kolejny zrzut. Trzecia iteracja bez poprawy oznacza błąd w koncepcji, nie w parametrach.

## 8. Krok 7: eksport i kontrola celu

Presety w `assets/gra-szablon/export_presets.cfg` (Linux, Web, Web z wątkami, Windows). Eksport „udany” (kod 0) nie
dowodzi, że gra działa: Web otwórz w przeglądarce przez `playwright` i obejrzyj zrzut (`eksport.md`), Linux uruchom
z `--headless --quit-after`, Windows sprawdź na strefie `windows`.

## 9. Kiedy wracać do koncepcji

Gdy po trzech poprawkach ekran nadal nie ma jednego punktu, na który patrzy oko; gdy pętla 30 s nie daje decyzji
(gracz robi to samo przez całą rundę); gdy opis gry nie mieści się w jednym zdaniu. Wtedy zmieniasz kierunek, nie
suwaki.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `godot` · danaco-id-0020 · plik `references/przeplyw-pracy.md`
