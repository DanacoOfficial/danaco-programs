---
skill: comfyui
danaco-id: danaco-id-0954
program: comfyui
plik: references/prompty.md
temat: "Budowa promptu dla Z-Image Turbo: struktura opisu sceny, kadr i wolna przestrzeń, język polski i angielski, napisy w obrazie, liczba kroków, iteracja"
---
# Prompty

## Kiedy czytać ten plik

Sięgnij po ten plik po etapie koncepcji (`references/koncepcja-obrazu.md`), gdy zamieniasz ideę na tekst dla generatora. Model Z-Image Turbo czyta prompt
enkoderem Qwen3-4B: rozumie zwykłe zdania, nie potrzebuje słów kluczowych rozdzielonych przecinkami ani „zaklęć” o jakości.

## Struktura promptu

Pisz jedno–trzy zdania w kolejności od najważniejszego. Każdy element opisuje coś, co ma być widoczne.

| Element | Przykład | Po co |
|---|---|---|
| podmiot | `A single birch dining chair` | co jest bohaterem; jeden podmiot daje czytelną kompozycję |
| otoczenie | `in an almost empty room` | tło i skala |
| światło | `low morning sun from the left casting a long soft shadow across a plastered wall` | nastrój i głębia; podaj kierunek i miękkość |
| wolna przestrzeń | `large calm empty area of wall on the right left free for a headline` | miejsce na tekst, przycisk |
| kadr | `the whole chair fully visible in the lower left third of the frame with empty floor below it` | położenie i kompletność podmiotu |
| paleta | `muted warm greys and pale wood` | spójne barwy |
| medium | `35mm photograph, shallow depth of field` | wygląd: aparat, obiektyw, głębia ostrości |
| nastrój | `quiet minimal mood` | jedna fraza na końcu |

Gotowy wzór: `assets/kierunki-wzor.tsv`.

## Czego nie wpisywać

- Słów o jakości: `masterpiece, best quality, 8k, ultra detailed, trending on artstation, award-winning`. Zmierzono: nie poprawiły ostrości i zmieniły kompozycję
  (`references/przyklady.md`, przykład 2).
- Określeń pustych: `modern`, `professional`, `beautiful`, `creative`. Nie opisują niczego widocznego.
- Wielu podmiotów i wielu nastrojów naraz: model uśrednia, a obraz wychodzi bez wyrazu.
- Nazw artystów, marek, znanych postaci i logo.
- Negatywnych opisów („bez ludzi”). Ten model, z `cfg` 1 i węzłem `ConditioningZeroOut`, nie ma pola negatywnego promptu. Opisz to, co ma być, na przykład „an empty room”.

## Kadr i wolna przestrzeń

Model sam wybiera kadr, a zwykle wybiera go ciasno: podmiot bywa ucięty, a wolne miejsce na tekst znika. Dwa zdania na końcu promptu to naprawiają:

1. położenie i kompletność: `the whole chair fully visible in the lower left third of the frame`;
2. co jest wolne: `with empty floor below it`, `large calm empty wall on the right`.

Pomiar (10.10.2026, to samo ziarno): bez tych zdań krzesło było ucięte przy dolnej krawędzi; z nimi całe, z miejscem na nagłówek
(`assets/przyklady/banal-idea-kadr.jpg`).

## Język: polski czy angielski

Ten sam opis scen po polsku i po angielsku (zmierzone 10.10.2026, to samo ziarno, 576 × 320, `assets/przyklady/jezyk-promptu.jpg`):

- prompt polski (`Pojedyncze brzozowe krzesło w prawie pustym pokoju, niskie poranne światło z lewej strony…`) został zrozumiany: powstało brzozowe krzesło,
  poranne światło i długi cień na tynku;
- kompozycja wyszła inna niż w prompcie angielskim (krzesło na środku, ucięte, bez wolnej ściany po prawej): polecenia kadru i wolnej przestrzeni
  nadal trzeba pisać wprost, w obu językach;
- różnicy jakości między językami nie da się wywnioskować z jednej pary obrazów.

Zasada pracy: pisz po angielsku (tak powstały wszystkie wzorce w `assets/`), a po polsku wtedy, gdy opisujesz coś lokalnego, i zawsze sprawdź wynik.

## Napisy w obrazie

| Przypadek | Wynik próby (10.10.2026) | Postępowanie |
|---|---|---|
| duży krótki nagłówek angielski (`BRZOZA`) | poprawny | dopuszczalny, po obejrzeniu w 100% |
| duży krótki nagłówek polski z ogonkami (`ŻÓŁTY ŚWIT`) | poprawny (jedna próba) | dopuszczalny, po obejrzeniu w 100% |
| mały dodatkowy napis (`pracownia stolarska`) | błędny: `pracownia staroska` | nie polegaj; dołóż w `magick` |
| długi tekst, cennik, dane kontaktowe | nie sprawdzano; spodziewaj się błędów | zawsze poza generatorem |

Dwie próby to za mało, by obiecać stałą poprawność, więc o każdym napisie w obrazie decyduje oglądanie wyniku. Najpewniej: obraz bez tekstu i napis w
`magick -gravity … -annotate` albo w HTML z fontem marki (`references/integracje.md`).

## Liczba kroków i parametry

Model Z-Image Turbo jest destylowany do 8 kroków z `cfg` 1 i samplerem `res_multistep`; to wartości domyślne grafów z `assets/`. Zmieniaj je tylko eksperymentalnie
(`--ustaw 8.steps=N`). Wyniki prób z 4 i 12 krokami: sekcja „Kroki” niżej.

## Kroki

Pomiar 10.10.2026, ten sam prompt i ziarno 1, 576 × 320 (`assets/przyklady/kroki-4-8-12.jpg`):

| Kroki | Czas zadania | Ostrość | Obraz |
|---|---|---|---|
| 4 | 84 s | 39,7 | poprawny: krzesło przy dolnej krawędzi, światło i cień, pusta ściana po prawej |
| 8 (domyślne) | 171–234 s przy obciążeniu | 34,9 | poprawny, ale inny kadr |
| 12 | 225 s | 29,3 | poprawny, światło miększe; bez wyraźnej przewagi nad 4 krokami |

Wnioski: liczba kroków zmienia kompozycję tak samo jak zmiana ziarna, więc nie wolno jej zmieniać w trakcie porównywania promptów. Czas rośnie liniowo z krokami
(czasy zależą też od obciążenia serwera). Do szkiców 4 kroki wystarczają i skracają próbę o połowę; wybranego szkicu nie powtarzaj od zera na 8 krokach (wyjdzie inna scena), tylko powiększ go przez `img2img`. To wynik jednej sceny i jednego ziarna, więc
przy ważnym obrazie sprawdź oba warianty.

## Iteracja

1. Zmieniaj jedną rzecz na próbę (jedno zdanie lub jedno słowo) i zostaw ziarno.
2. Zapisuj każdą próbę w `receptury.jsonl` (`--receptura`).
3. Po dwóch próbach bez poprawy zmień ideę lub kadr, nie słownictwo.
4. Gdy wybrany szkic ma ideę i kompozycję, przejdź do powiększenia (`references/powiekszanie-i-img2img.md`).

## Rozpoznawanie przyczyny zła

| Objaw | Najczęstsza przyczyna | Poprawka |
|---|---|---|
| podmiot ucięty | brak opisu kadru | zdanie o położeniu i kompletności |
| brak miejsca na tekst | brak opisu wolnej przestrzeni | zdanie o pustym obszarze i jego stronie |
| obraz „taki sam jak zawsze” | prompt banalny, bez idei | wróć do koncepcji |
| zbyt wiele elementów | kilka podmiotów i nastrojów | zostaw jeden podmiot i jeden nastrój |
| dziwne litery | napis w obrazie | usuń napis, dołóż go poza generatorem |
| dwa źródła cienia | brak opisu światła | podaj jedno źródło i jego kierunek |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `comfyui` · danaco-id-0954 · plik `references/prompty.md`
