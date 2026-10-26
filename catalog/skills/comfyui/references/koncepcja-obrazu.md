---
skill: comfyui
danaco-id: danaco-id-0954
program: comfyui
plik: references/koncepcja-obrazu.md
temat: "Etap koncepcji przed generowaniem obrazu: rdzeń projektu, kierunki różniące się ideą, test koncepcji, banały branżowe i przekład idei na scenę"
---
# Koncepcja przed obrazem

## Kiedy czytać ten plik

Sięgnij po ten plik przed każdym zadaniem, w którym obraz ma coś znaczyć: tło strony, grafika sekcji, okładka, baner, moodboard, ilustracja do
artykułu. Model dyfuzyjny nie ma pomysłu: zwraca najbardziej prawdopodobny obraz dla słów, które mu dasz. Idea musi więc powstać przed promptem.
Ogólną metodę opisuje skill `myslenie-koncepcyjne`; poniżej jej zastosowanie do obrazów z ComfyUI.

## Dowód: ten sam brief, dwa sposoby pracy

Brief: baner strony pracowni stolarskiej „Brzoza”. Zmierzone 10.10.2026 na Z-Image Turbo, 576 × 320, to samo ziarno (`assets/przyklady/banal-idea-kadr.jpg`).

| Podejście | Prompt (skrót) | Wynik |
|---|---|---|
| bez koncepcji | `wooden furniture workshop, professional photo, high quality, 4k` | poprawny, ale pospolity stół w warsztacie; nie wyróżnia pracowni i nie zostawia miejsca na nagłówek |
| z ideą | krzesło jako pauza: jedno brzozowe krzesło w prawie pustym pokoju, poranne światło z lewej, długi cień, wolna ściana na nagłówek | spokojny kadr z nastrojem, ale krzesło ucięte przy dolnej krawędzi |
| z ideą i kadrem | to samo plus „całe krzesło w dolnej lewej trzeciej części kadru, pusta podłoga pod nim” | kompletny baner: krzesło, światło, cień i wolna ściana na tekst |

Wniosek: pomysł daje charakter, a jawnie opisany kadr nadaje mu użyteczną formę. Model nie domyśli się, że potrzebujesz miejsca na nagłówek ani że krzesło ma być całe.

## Przebieg etapu

1. **Rdzeń projektu** (jedno zdanie): kto patrzy, co ma poczuć lub zrobić po obejrzeniu, o czym jest marka. „Pracownia, która robi meble dla ludzi ceniących ciszę”.
2. **Złoża znaczeń**: nazwa (litery, słowa, skojarzenia), materiał i proces, obietnica dla odbiorcy, kontekst branży oraz jej banały do ominięcia (tabela niżej).
3. **Kierunki różniące się ideą**, co najmniej cztery, każdy w jednym zdaniu bez słów o stylu: cisza, rzemiosło w ruchu, skala (jeden mebel w dużym świetle),
   zaskoczenie (mebel w nieoczekiwanym miejscu), człowiek i jego korzyść (dom po meblach). Różne kierunki to różne myśli, a nie warianty jednego rysunku.
4. **Test koncepcji** dla każdego kierunku:
   - da się ją opowiedzieć w jednym zdaniu;
   - forma niesie przekaz bez objaśnienia, a po objaśnieniu daje „aha”;
   - związek z marką jest nieoczywisty, ale uczciwy;
   - odróżnia od konkurencji i od banału branży;
   - działa w małej skali i w jednym kolorze (miniatura planszy);
   - zostawia miejsce na to, co obraz ma obsłużyć (tekst, przycisk).
5. **Przekład na scenę**: z idei wynikają podmiot, kadr, światło, paleta i wolna przestrzeń. Dopiero scena trafia do promptu (`references/prompty.md`).
6. **Szkice**: po 2–3 ziarna na kierunek, plansza, wybór jednego kierunku i zapis karty koncepcji (`assets/karta-koncepcji.yaml`).

## Banały branżowe w obrazach AI (omiń lub odwróć)

| Branża | Banał |
|---|---|
| technologia, AI | świecąca sieć węzłów, mózg z obwodów, humanoidalny robot, niebieskie hologramy, miasto neonowe |
| prawo | waga, młotek sędziowski, kolumny, uścisk dłoni nad dokumentem |
| finanse | wykres w górę, monety, drapacze chmur, strzałka |
| medycyna | stetoskop, biały fartuch, serce z linią tętna |
| ekologia | liść w dłoniach, kula ziemska w dłoniach |
| meble, rzemiosło | stół warsztatowy z narzędziami, wióry w świetle, ręce z heblem |
| edukacja | żarówka, stos książek, absolwenci w togach |

Jeden banał bywa uprawniony, gdy jest jedynym wyraźnym odniesieniem; wtedy dodaj do niego jedno odstępstwo, które zmienia jego znaczenie (waga leży na boku i trzyma kałużę
światła; stół stoi w pustym pokoju). Jedno odstępstwo, nie trzy: nadmiar zmian rozmywa ideę.

## Jak idea schodzi do promptu

| Element idei | Co wpisać w prompt |
|---|---|
| myśl przewodnia (cisza, pauza) | puste otoczenie, jeden podmiot, spokojne światło |
| nastrój | pora dnia, kierunek i miękkość światła, paleta („muted warm greys and pale wood”) |
| funkcja obrazu (tło pod nagłówek) | gdzie ma być wolna przestrzeń („large calm empty wall on the right”) |
| kadr | pełny podmiot w kadrze, jego położenie („in the lower left third”) |
| medium | aparat i obiektyw („35mm photograph, shallow depth of field”) zamiast słów o jakości |

## Typowe błędy etapu

| Błąd | Skutek | Naprawa |
|---|---|---|
| prompt zamiast koncepcji („nowoczesna, profesjonalna grafika”) | obraz bez przekazu | rdzeń, kierunki, test, dopiero prompt |
| cztery kierunki w różnych stylach tej samej myśli | wybór „który ładniejszy” zamiast „która idea” | kierunki o różnych ideach |
| idea opisana w karcie, ale niewidoczna w obrazie | plansza nie różni się od banału | przenieś ideę do sceny (kadr, światło, wolna przestrzeń) |
| wszystko naraz w jednym prompcie | model uśrednia | jedna myśl, jeden podmiot, kilka wyraźnych cech |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `comfyui` · danaco-id-0954 · plik `references/koncepcja-obrazu.md`
