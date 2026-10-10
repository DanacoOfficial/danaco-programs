---
skill: sd-cpp
danaco-id: danaco-id-0047
program: sd-cpp
plik: references/koncepcja-obrazu.md
temat: "Etap koncepcji przed promptem: rdzeń, złoża znaczeń, kierunki o różnych ideach, test koncepcji, banały branż, przekład idei na scenę i kadr"
---

# Koncepcja przed obrazem

## Kiedy czytać ten plik

Czytaj przed każdym obrazem, który ma coś znaczyć: baner, tło sekcji, okładka, ilustracja do tekstu, moodboard, grafika do mediów. Model dyfuzyjny nie ma
pomysłu. Zwraca najbardziej prawdopodobny obraz dla Twoich słów, a prawdopodobny znaczy pospolity. Idea musi więc powstać przed promptem. Ogólna metoda
twórcza: skill `myslenie-koncepcyjne`; tu jej zastosowanie do obrazów z sd-cpp.

## Dlaczego to jest etap, a nie ozdoba

Na CPU jeden szkic to minuta, finał kilka minut. To tanie, więc kusi, żeby generować „aż wyjdzie ładnie”. Ale ładnie to nie znaczy z ideą: trzydzieści
wariantów banału to wciąż banał. Wzorce z galerii (`wzorce-przegladaj -k obraz`) łączą trzy cechy: jedną myśl w obrazie, ograniczoną paletę i powietrze
w kompozycji. Agent bez koncepcji dostarcza przeciwieństwo: wiele elementów, przesycone barwy, podmiot na środku bez powodu.

## Przebieg

1. **Rdzeń** w jednym zdaniu: kto patrzy, co ma poczuć albo zrobić, o czym jest marka lub tekst. Przykład (pasieka z lipowym miodem, strona internetowa):
   „Miód to lato zamknięte w słoiku, dla ludzi, którzy lubią powoli”.
2. **Złoża znaczeń**: nazwa (Pasieka Lipowa: lipa, kwiat, zapach, cień), materiał i proces (wosk, szkło, światło przez miód), obietnica (powolność, pochodzenie),
   banały branży do ominięcia (tabela niżej).
3. **Kierunki**: co najmniej cztery, każdy w jednym zdaniu, bez słów o stylu. To mają być różne myśli, nie różne filtry tego samego obrazu:
   - miód jako światło (słoik, który świeci jak lampa);
   - skala (jeden ul w ogromnej łące: praca w ciszy);
   - pauza (cień lipy na stole, herbata, nikt się nie spieszy);
   - nieobecność (kapelusz pszczelarza na palu płotu: ktoś właśnie zszedł z pola).
4. **Test koncepcji** dla każdego kierunku (tak/nie, każde „nie” zmienia albo odrzuca kierunek):
   - da się opowiedzieć jednym zdaniem;
   - forma niesie przekaz bez objaśnienia, a po objaśnieniu daje „aha”;
   - związek z marką jest nieoczywisty, ale uczciwy;
   - różni się od banału branży i od pozostałych kierunków;
   - działa w miniaturze 20% i w jednym kolorze;
   - zostawia miejsce na to, co obraz ma obsłużyć (nagłówek, przycisk).
5. **Przekład na scenę**: z idei wynikają podmiot, kadr, światło, paleta i wolna przestrzeń (tabela niżej). Dopiero scena trafia do promptu
   (`references/prompty.md`).
6. **Szkice** (`scripts/seria-wariantow.sh`): każdy kierunek w 2 ziarnach, plansza, wybór według pytania „która idea”, nie „który ładniejszy”.
7. **Karta koncepcji** (`assets/karta-koncepcji.yaml`): wybrany kierunek, odrzucone z powodem, uzasadnienie formy i koloru. Idzie do klienta z obrazem.

## Banały branżowe obrazów generowanych (omiń albo odwróć)

| Branża | Banał |
|---|---|
| technologia, AI | świecąca sieć węzłów, mózg z obwodów, humanoidalny robot, niebieskie hologramy, neonowe miasto |
| prawo | waga, młotek sędziowski, kolumny, uścisk dłoni nad dokumentem |
| finanse | wykres w górę, monety, drapacze chmur, strzałka |
| medycyna | stetoskop, biały fartuch, serce z linią tętna |
| ekologia | liść w dłoniach, kula ziemska w dłoniach |
| żywność, miód | pszczoła makro, plaster z sześciokątami, kapiący miód z łyżki |
| meble, rzemiosło | stół warsztatowy z narzędziami, wióry w świetle, ręce z heblem |
| podróże | plecak na szczycie, ręce rozłożone na tle zachodu |
| edukacja | żarówka, stos książek, absolwenci w togach |

Jeden banał bywa uprawniony, gdy jest jedynym wyraźnym odniesieniem. Dodaj wtedy jedno odstępstwo zmieniające jego znaczenie (waga leży na boku
i trzyma kałużę światła). Jedno odstępstwo, nie trzy.

## Idea schodzi do promptu

| Element idei | Co wpisać |
|---|---|
| myśl przewodnia | jeden podmiot, puste otoczenie, spokojne światło |
| nastrój | pora dnia, kierunek i miękkość światła, paleta nazwana słowami („cream and amber”) |
| funkcja obrazu (tło pod nagłówek) | gdzie jest wolna przestrzeń („large calm empty plaster wall on the left”) |
| kadr | pełny podmiot w kadrze i jego miejsce („fully visible in the right third”) |
| medium | aparat i obiektyw („50mm photograph, shallow depth of field”) zamiast słów o jakości |

## Błąd typowy etapu

Wykonanie poprawne technicznie, ale płaskie: prompt typu „honey jar, professional product photo, high quality” daje ostry słoik na białym tle, bez myśli,
bez nastroju, bez miejsca na tekst. Dowód z pomiaru jest w `references/przyklady-pasieka.md`: ten sam model, to samo ziarno, brief bez koncepcji
i z koncepcją. Różnicy nie mierzy żaden wskaźnik, widać ją dopiero na planszy kierunków: dlatego plansza i oko są obowiązkowe.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sd-cpp` · danaco-id-0047 · plik `references/koncepcja-obrazu.md`
