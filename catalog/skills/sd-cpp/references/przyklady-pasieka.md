---
skill: sd-cpp
danaco-id: danaco-id-0047
program: sd-cpp
plik: references/przyklady-pasieka.md
temat: "Rozpracowany brief od koncepcji do wyboru: baner Pasieki Lipowej, brief bez koncepcji i z ideą, plansza czterech kierunków, miary, porównanie trzech modeli"
---

# Przykład: baner Pasieki Lipowej

## Kiedy czytać ten plik

Czytaj, gdy robisz pierwszy obraz z tej paczki albo chcesz porównać swój tok pracy z wzorcem. Wszystkie obrazy powstały 10.10.2026 skryptem
`scripts/seria-wariantow.sh` na CPU i zostały obejrzane; pliki są w `assets/przyklady/`.

## Zlecenie

Strona małej pasieki z miodem lipowym. Potrzebny poziomy baner 16:9 na górę strony, z nagłówkiem po jednej stronie obrazu. Marka mówi o powolności i pochodzeniu.

## Krok 0: brief bez koncepcji (kontrola)

Prompt: `honey jar, professional product photo, high quality, 4k, modern, beautiful`. Z-Image-Turbo, 512 × 288, ziarno 1.

Wynik (`assets/przyklady/bez-koncepcji-i-z-idea.jpg`, lewa strona): poprawny słoik na białym tle, ustawiony centralnie, bez nastroju. Na etykiecie model dopisał napisy,
w tym wymyślone drobne litery, więc kadru nie dałoby się użyć bez retuszu. Środek kadru zajmuje słoik, więc nie ma miejsca na nagłówek.
`ocena-estetyki`: 4,4, najniżej z całej serii (wszystkie obrazy z ideą: 4,9–5,9). To jest przeciętny obraz AI: ostry, czysty i bez myśli.

## Krok 1: koncepcja

Rdzeń: „Miód to lato zamknięte w słoiku, dla ludzi, którzy lubią powoli”. Złoża znaczeń: lipa (kwiat, cień, zapach), szkło i światło, nieśpiesznie. Banały branży do
ominięcia: pszczoła w makro, plaster z sześciokątami, kapiący miód. Cztery kierunki o różnych ideach:

| Kierunek | Idea w jednym zdaniu |
|---|---|
| `lato_w_sloiku` | Słoik świeci w słońcu jak lampa i zostawia na ścianie plamę letniego światła. |
| `ul_w_skali` | Jeden mały ul w ogromnej łące: praca w ciszy, bez pośpiechu. |
| `cien_lipy` | Cień liści na starym stole, herbata i drewniana łyżka: pauza. |
| `kapelusz` | Kapelusz pszczelarza na palu płotu, nikogo w kadrze: ktoś właśnie zszedł z pola. |

## Krok 2: szkice (Z-Image-Turbo, 4 kierunki × 2 ziarna)

`bash "$SKILL_DIR/scripts/seria-wariantow.sh" kierunki.tsv --model z-image --ziarna 1,2`: 8 obrazów, na serwerze obciążonym od 61 do 176 s na obraz, razem około 15 minut.
Plansza: `assets/przyklady/plansza-szkicow-z-image.jpg`.

## Krok 3: oglądanie (pętla wzroku)

| Kierunek | Co widać | Decyzja |
|---|---|---|
| `lato_w_sloiku` | idea czytelna: miód świeci, na ścianie plama światła i cień słoika; gładka ściana po lewej na nagłówek | wybrany |
| `ul_w_skali` | piękna łąka i drzewo, ale bohaterem jest drzewo, a ul tonie w trawie; miejsca na tekst dużo, myśli o miodzie mało | odrzucony: obraz o drzewie |
| `cien_lipy` | stół wypełnia cały kadr, brak pustej strony pod tekst mimo prośby w prompcie; liście o kształcie innym niż lipowe | odrzucony: brak miejsca, brak lipy |
| `kapelusz` | model narysował zwykły słomkowy kapelusz, bez siatki; idea nieobecności przestała się czytać | odrzucony: idea zgubiona |

Dwa ziarna dały w każdym kierunku ten sam wniosek, więc nie było powodu na trzecie.

## Krok 4: miary (`scripts/ocena-wariantow.sh`)

| Obraz | spokoj_L | spokoj_P | estetyka |
|---|---|---|---|
| `lato_w_sloiku` s1 / s2 | 0,4 / 0,5 | 7,7 / 7,9 | 5,84 / 5,75 |
| `ul_w_skali` s1 / s2 | 2,1 / 2,5 | 6,3 / 6,8 | 5,54 / 4,90 |
| `cien_lipy` s1 / s2 | 8,8 / 6,6 | 5,7 / 7,3 | 5,50 / 5,69 |
| `kapelusz` s1 / s2 | 4,6 / 4,0 | 2,4 / 3,1 | 5,66 / 5,57 |

Miara potwierdziła oko: lewa strona słoika jest gładka (poniżej 1,5), a blat stołu zajęty (6,6–8,8). Estetyka nie rozstrzygnęła: różnice poniżej 0,3, a najniższy
wynik z serii kierunków (4,9) dostał obraz z dwoma ulami zamiast jednego. Do wyboru kierunku liczyło się oko. Uwaga: miara patrzy na pasy brzegowe, więc słoik na środku
(brief bez koncepcji) wygląda „spokojnie” po obu stronach, choć środek kadru jest zajęty; kadr zawsze oceń wzrokiem.

## Krok 5: model docelowy

Ten sam prompt `lato_w_sloiku`, ziarno 1, w trzech modelach (`assets/przyklady/trzy-modele-slik.jpg`, czasy w `references/modele.md`):

- **Z-Image-Turbo**: czysty obraz o reklamowym wyglądzie, ściana gładka, najszybszy.
- **FLUX.2 klein**: bardziej fotograficzny, faktura tynku i szkła; ściana nieco bardziej ziarnista (`spokoj_L` 1,7); słoik bez nakrętki.
- **Qwen-Image 2512 Lightning**: najbogatszy obraz, szkło i odbicia; kadr mniej posłuszny (słoik bliżej środka); 22 minuty przy obciążonym serwerze.

Decyzja: do banera wystarcza Z-Image-Turbo lub FLUX.2 klein; Qwen-Image tylko wtedy, gdy potrzebne jest zbliżenie produktu. Wybrany obraz po zmianie modelu ogląda się od nowa,
bo to nowy obraz.

## Karta koncepcji

Wypełniona w `assets/karta-koncepcji.yaml`: kierunek wybrany, odrzucone z powodem, uzasadnienie koloru i formy.

## Co z tego wynika dla Twojej pracy

1. Koncepcja zmieniła obraz bardziej niż jakikolwiek model: baner bez idei dostał najniższą estetykę i zajęty środek kadru.
2. Trzy z czterech kierunków odpadły z powodu kadru lub idei, nie jakości technicznej: gdybyś oceniał tylko miarą, wybrałbyś gorzej.
3. Napis na etykiecie w briefie bez koncepcji to dowód, że drobny tekst w obrazie jest zawsze do wymiany w `magick`.
4. Prompt kończy się poleceniem kadru, ale model nie zawsze je wykonuje; miara `spokoj_L` i `spokoj_P` pokazuje to w sekundach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sd-cpp` · danaco-id-0047 · plik `references/przyklady-pasieka.md`
