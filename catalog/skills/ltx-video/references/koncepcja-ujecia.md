---
skill: ltx-video
danaco-id: danaco-id-1271
program: ltx-video
plik: references/koncepcja-ujecia.md
temat: "Etap koncepcji przed generowaniem klipu: rdzeń ujęcia, kierunki różniące się ideą, test koncepcji, banały wideo AI i przekład idei na opis ruchu"
---
# Koncepcja przed klipem

## Kiedy czytać ten plik

Sięgnij po ten plik przed każdym klipem, który ma coś znaczyć: tło sekcji strony, intro, pętla pod nagłówkiem, wstawka do prezentacji, ujęcie do zwiastuna. Model
wideo nie ma pomysłu: zwraca najbardziej prawdopodobny ruch dla słów, które mu dasz, więc bez idei powstaje „ładny przelot nad czymś”. Klip trwa 2–4 sekundy, a
jedna sekunda kosztuje na tym serwerze 70–200 s liczenia, więc idea ma powstać przed pierwszym uruchomieniem, nie po nim.
Ogólną metodę opisuje skill `myslenie-koncepcyjne`; poniżej jej zastosowanie do krótkich klipów.

## Co jest inne niż w obrazie

| Obraz | Klip |
|---|---|
| liczy się kadr w jednej chwili | liczy się zmiana w czasie: co jest inne na końcu niż na początku |
| podmiot może stać | podmiot musi coś zrobić albo kamera musi się ruszyć, inaczej powstaje poruszony obraz |
| kompozycja jest zamrożona | kompozycja płynie; kadr początkowy i końcowy mogą różnić się znaczeniem |
| wolne miejsce na tekst jest stałe | miejsce na tekst musi zostać wolne przez cały klip, także gdy podmiot się porusza |

Silna idea klipu mieści się w zdaniu o zmianie: „pusty pokój wypełnia się światłem”, „brzozowy las przesuwa się obok jak taśma”, „lis zatrzymuje się i patrzy w kamerę”.
Idea bez zmiany jest zdjęciem.

## Przebieg etapu

1. **Rdzeń ujęcia** (jedno zdanie): kto patrzy, gdzie klip się pojawi (tło pod tekstem, pętla, wstawka), co ma poczuć. „Tło sekcji „O nas”, spokojne, ma uspokajać”.
2. **Źródła znaczeń**: marka i jej obietnica, miejsce, materiał, pora dnia, banały branży do ominięcia (tabela niżej).
3. **Kierunki różniące się ideą**, co najmniej cztery, każdy w jednym zdaniu bez słów o stylu. Różne kierunki to różne myśli o zmianie: przybliżanie (zbliżenie
   ujawnia szczegół), przejście (jedno światło zastępuje drugie), obecność (podmiot patrzy w kamerę), cisza (prawie nic się nie zmienia, ale oddycha).
4. **Test koncepcji** dla każdego kierunku:
   - da się ją opowiedzieć jednym zdaniem o zmianie;
   - zmiana jest widoczna w 2 sekundach, bez dźwięku;
   - klip zapętla się albo kończy sensownie, gdy ma pracować jako pętla;
   - zostawia stałe miejsce na tekst lub przycisk;
   - nie wymaga tego, czego model nie umie (sekcja „Ograniczenia modelu”).
5. **Przekład na opis**: z idei wynikają podmiot, jedna czynność, ruch kamery, światło i paleta. Dopiero ten opis trafia do promptu (`references/prompty-wideo.md`).
6. **Szkic** w małej rozdzielczości i krótko (`references/parametry-i-czasy.md`): 2–3 ziarna na kierunek, plansza klatek (`scripts/plansza-klatek.sh`), wybór
   jednego kierunku i zapis karty (`assets/karta-ujecia.yaml`). Dopiero wybrany kierunek dostaje pełną rozdzielczość.

## Banały klipów AI (omiń lub odwróć)

| Banał | Dlaczego przeszkadza | Odwrócenie |
|---|---|---|
| przelot dronem nad górami, miastem, lasem | każdy model generuje to najchętniej, nie niesie myśli | kamera na wysokości oczu podmiotu, jeden szczegół na pierwszym planie |
| powolne nalewanie płynu, krople, „slow motion” | mylone z marketingiem napojów | zwykły ruch w normalnym tempie z jedną nietypową cechą |
| świecąca sieć, dane płynące w przestrzeni, hologram | banał technologii | konkretny przedmiot i ręka, która go dotyka |
| postać idąca do kamery przez mgłę | domyślna scena generatora | postać odchodzi, kadr zostaje pusty |
| bokeh i flary na wszystko | zasłania brak szczegółu | ostry plan i prosty ruch |
| człowiek patrzący w dal ze smutkiem | pusta emocja | czynność, która pokazuje nastrój (zamyka okno, odkłada kubek) |

Jeden banał bywa uprawniony, gdy jest jedynym wyraźnym odniesieniem; dodaj do niego jedno odstępstwo, które zmienia znaczenie, nie trzy.

## Ograniczenia modelu (z dokumentacji modelu, niemierzone na tym serwerze; omiń je w koncepcji)

| Idea | Czemu nie | Zamiast |
|---|---|---|
| czytelny napis albo logo w ruchu | litery rozpływają się | napis dołóż w `ffmpeg` (drawtext) albo HTML nad klipem |
| twarz mówiąca z poprawnym ruchem ust | brak dźwięku i synchronizacji | `ltx-video` robi tło; mowa z twarzy to `python-awatar-latentsync`, `python-awatar-musetalk` |
| dwie postacie w dokładnej interakcji rąk | dłonie i kontakt się mylą | jedna postać, ręce poza kadrem albo daleko |
| szybka akcja, bieg, walka | ruch rozmywa się w artefakty | wolny ruch, kamera blisko podmiotu |
| wierny produkt z wymiarami i etykietą | kształt dryfuje | render w `blender` albo zdjęcie i ruch kamery w `ffmpeg` |
| ciągły ruch dłuższy niż 4 s | sprawdzono do 97 klatek (3,9 s); dłuższe nie były mierzone i kosztują więcej niż liniowo | kilka klipów po 2–4 s sklejonych (`references/obraz-na-wideo.md`) |

## Przykład z pomiaru

Brief: tło sekcji pracowni „Brzoza”, 2 s, 512 × 320. Idea „las przesuwa się, a w kadrze jest jedna czynność”: lis idzie przez śnieg, kamera sunie wzdłuż brzóz, niebo nad drzewami
zostaje wolne. Wynik (`assets/przyklady/plansza-lis-512.jpg`, 49 klatek w 142 s): podmiot z czytelną czynnością, ciągły ruch kamery, stała linia horyzontu i jasne niebo na nagłówek.
Ten sam opis w 768 × 512 i 97 klatkach (3,9 s) zajął 831 s i zachował spójność sceny do końca klipu.

## Typowe błędy etapu

| Błąd | Skutek | Poprawka |
|---|---|---|
| prompt zaczyna się od stylu („cinematic, 4k”) zamiast od zdarzenia | scena bez ruchu | pierwsze zdanie: kto co robi |
| kilka czynności w jednym klipie | model robi połowę z każdej | jedna czynność na klip |
| pełna rozdzielczość od pierwszej próby | godzina na wynik, którego idea nie przeszła testu | szkic 256 × 160 albo 512 × 320 z 9–25 klatkami |
| klip bez planu użycia | brak miejsca na tekst, zła proporcja | kadr i proporcje z rdzenia ujęcia |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ltx-video` · danaco-id-1271 · plik `references/koncepcja-ujecia.md`
