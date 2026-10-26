---
skill: hyperframes
danaco-id: danaco-id-1139
program: hyperframes
plik: references/koncepcja-ruchu.md
temat: "Etap koncepcji grafiki ruchomej w HyperFrames: idea przed kodem, kierunki, test koncepcji klatkami, banały do ominięcia"
---

# Koncepcja przed kodem

## Kiedy czytać ten plik

Czytaj przed zbudowaniem każdej kompozycji, w której o jakości decyduje pomysł: plansza tytułowa, wideo
produktowe, wyjaśnienie, napisy, animowane dane. Ogólna metoda leży w skillu zarządzanym
`myslenie-koncepcyjne`; ten plik dopasowuje ją do ruchu w HTML.

## 0. Rdzeń, złoża, idee, test (zanim wybierzesz kierunek)

1. **Rdzeń:** jedno zdanie o tym, co marka albo projekt obiecuje, bez przymiotników. („Nic nie ginie między
   rozmowami” zamiast „inteligentna przestrzeń pracy”.)
2. **Złoża znaczeń:** wypisz 5–8 obrazów i zjawisk związanych z rdzeniem (pamięć: ślad, wyrysowana linia,
   kartka, która się zapełnia; cisza przed decyzją; odcisk). Z jednego złoża powstaje jedna idea.
3. **Idee w jednym zdaniu każda,** trzy różne: „tytuł zbiera się z rozproszonych liter” (kolaps), „tytuł jest
   jednym uderzeniem po ciszy” (cios), „światło przesuwa się przez nazwę jak przez metal” (przesuw). Idea ma
   być związana z projektem nieoczywiście, ale z podłożem: tytuł zbierający się z liter ma sens dla produktu
   o pamięci i kontekście, a dla banku nie ma.
4. **Test koncepcji:** czy idea działa bez dźwięku? Czy kolor i forma mówią to samo co nazwa? Czy dałoby się
   ją podstawić pod konkurenta? Jeśli tak, odrzuć.

Typowy błąd agenta: film poprawny technicznie, ale płaski, bez idei. Cechą wspólną dobrych wzorców (zwiastuny,
plansze premier) jest jeden bohater kadru, jeden kolor akcentu użyty do jednej rzeczy, skok skali między
napisem głównym a pomocniczym i rytm z pauzą.

Po wyborze kierunku porównaj go na krótkich próbkach (`przeplyw-zwiastunu.md`, `ocena-klatek.md`).

## 1. Cztery pytania przed pierwszym wierszem HTML

1. **Co widz ma zapamiętać po 5 sekundach?** Jedno zdanie albo jedna liczba. Wszystko, co mu nie służy, wypada.
2. **Co jest bohaterem ruchu?** Jeden element, który się zmienia (liczba rosnąca do wartości, linia
   łącząca dwa punkty, słowo zmieniające się w inne), a nie sześć elementów wjeżdżających po kolei.
3. **Jaki jest rytm?** Rozpisz kluczowe momenty w sekundach (wejście, punkt kulminacyjny, pauza, wyjście);
   pauza jest częścią rytmu, nie dziurą.
4. **Czemu HTML?** Kompozycja ma sens, gdy zmieniają się dane (`--batch`), wymiary (poziom, pion, kwadrat) albo
   tekst; jeśli nie, rozważ `ffmpeg drawtext` albo montaż.

## 2. Kierunki, nie warianty

Zanim zbudujesz, opisz co najmniej trzy kierunki różniące się **ideą**, nie kolorem: np. dla planszy
tytułowej „tytuł pisany na oczach widza z kursorem”, „tytuł odsłaniany przesuwającą się maską”, „tytuł jako
liczba, która zmienia się do wartości marki”. Wybierz jeden z uzasadnieniem (jedno zdanie, odwołanie do
przekazu z pytania 1). Warianty jednego pomysłu (ta sama animacja w innym kolorze) nie są kierunkami.

## 3. Test koncepcji klatkami

Koncepcję sprawdza szkic, nie kod końcowy: `hyperframes snapshot . --at 0.5,1.5,3` na statycznym układzie
(stan końcowy bez animacji). Pytania do arkusza `contact-sheet.jpg`:

- Czy w klatce kulminacyjnej widać przekaz bez dźwięku i bez czytania podtytułu?
- Czy hierarchia jest czytelna z odległości (tytuł co najmniej 3 razy większy od tekstu pomocniczego)?
- Czy kadr ma puste miejsce celowo, a nie z braku pomysłu?

Dopiero potem animacja, a po niej render `draft` i arkusz klatek co pół sekundy
(`references/kontrola-wyniku.md`).

## 4. Banały do ominięcia

| Banał | Zamiast tego |
|---|---|
| wszystko wjeżdża z dołu z zanikaniem i `power3.out` | jeden ruch główny, reszta statyczna; różne eases dla różnych ról (wejście ostre, ruch ciągły łagodny) |
| rozmyta kula gradientu w rogu ciemnego tła | tło wynikające z marki lub treści (siatka danych, faktura papieru, kolor zdjęcia) |
| neonowe fiolety i cyjany bez powodu | paleta z materiałów marki, jeden kolor akcentu użyty do jednej rzeczy |
| napis „Innowacyjne rozwiązania” | konkretna liczba, nazwa, efekt; tekst, którego nie da się podstawić pod inną firmę |
| każda scena trwa tyle samo | czasy proporcjonalne do ważności; pauza przed punktem kulminacyjnym |
| animacja bez ostatniej klatki do „zatrzymania” | końcowa klatka czytelna jako samodzielny kadr (miniatura, plansza końcowa) |

## 5. Przykład: idea wyznacza wykonanie

Zlecenie: „plansza o skróceniu czasu raportu z 6 godzin do 20 minut”. Wersja banalna: tytuł, podtytuł, pasek
postępu. Wersja z ideą: dwa słowa „6 godz.” i „20 min” na jednym wierszu; pierwsze liczy się do tyłu i
zostaje przekreślone linią, która rysuje się przez cały kadr (`strokeDashoffset`), a „20 min” przejmuje kadr.
Bohater ruchu to linia, zdarzeń jest trzy (liczenie, przekreślenie, przejęcie), reszta jest statyczna.
Zmienne `--variables` podmieniają obie wartości, więc ta sama idea obsłuży serię (`--batch`) kolejnych raportów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hyperframes` · danaco-id-1139 · plik `references/koncepcja-ruchu.md`
