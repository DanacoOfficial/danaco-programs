---
skill: sd-cpp
danaco-id: danaco-id-0047
program: sd-cpp
plik: references/prompty.md
temat: "Budowa promptu dla modeli sd-cpp: struktura sceny, kadr i wolna przestrzeń, różnice między Z-Image, FLUX.2, Qwen-Image, Chroma i SDXL, napisy, język, prompt negatywny"
---

# Prompty

## Kiedy czytać ten plik

Czytaj po etapie koncepcji (`references/koncepcja-obrazu.md`), gdy zamieniasz ideę na tekst dla generatora, i za każdym razem, gdy zmieniasz model: każda
architektura czyta prompt innym enkoderem, więc inaczej reaguje na te same słowa.

## Zasada wspólna: opisuj scenę, nie jakość

Enkoder tekstu to model językowy lub T5. Rozumie zdania, więc pisz jedno–trzy zdania o tym, co ma być widoczne, w kolejności od najważniejszego. Słowa o jakości
(`masterpiece`, `8k`, `ultra detailed`, `trending on artstation`) nie opisują niczego widocznego: w modelach z enkoderem językowym zmieniają kompozycję bez
poprawy ostrości (pomiar na planszy w `references/przyklady-pasieka.md`). Zamiast nich podaj aparat, obiektyw, światło i materiał.

## Struktura promptu

| Element | Przykład | Po co |
|---|---|---|
| podmiot | `A single jar of linden honey on a white windowsill` | bohater; jeden daje czytelną kompozycję |
| światło | `late afternoon sun passing through the jar, throwing a warm golden patch on the wall` | nastrój i głębia; kierunek, miękkość, źródło |
| kadr | `the whole jar fully visible in the right third of the frame` | położenie i kompletność podmiotu |
| wolna przestrzeń | `large calm empty plaster wall on the left left free for a headline` | miejsce na tekst, przycisk |
| paleta | `warm cream and amber palette` | spójne barwy; nazwij je słowami |
| medium | `50mm photograph, shallow depth of field` | wygląd: aparat, obiektyw, głębia ostrości |
| nastrój | `quiet mood` | jedna fraza na końcu |

Gotowy wzór pliku kierunków: `assets/kierunki-wzor.tsv`.

## Kadr i wolna przestrzeń

Model sam wybiera kadr i wybiera go ciasno: podmiot bywa ucięty, a wolne miejsce na nagłówek znika. Dwa zdania na końcu promptu to naprawiają: gdzie stoi podmiot
i że jest cały oraz co jest puste i po której stronie. Przy wąskim banerze (16:9, 3:1) pisz to zawsze. Sprawdź wynik miarą `spokoj_L` i `spokoj_P`
z `scripts/ocena-wariantow.sh`: strona, na której ma stać tekst, ma mieć wyraźnie mniejszą liczbę niż strona z podmiotem.

## Różnice między modelami

| Model | Enkoder | Jak pisać | Prompt negatywny |
|---|---|---|---|
| Z-Image-Turbo | Qwen3-4B | naturalne zdania, polski rozumie; czysty, reklamowy obraz | brak: `--cfg-scale 1` wyłącza go, opisz to, co ma być |
| FLUX.2 klein | Qwen3-4B | naturalne zdania; bardziej fotograficzny od Z-Image; wrażliwy na geometrię obiektów (w audycie 02.10.2026 kubek z dwoma uchami), sprawdzaj każdy wariant | brak przy `--cfg-scale 1` |
| Qwen-Image 2512 | Qwen2.5-VL 7B | długie, szczegółowe zdania; najbogatszy obraz (szkło, odbicia, faktura) i poprawny napis w scenie w próbie | brak przy `--cfg-scale 1` (Lightning) |
| Chroma1-HD | T5-XXL | zdania i fragmenty; `--cfg-scale 4`, 12 kroków (zestaw `$CHROMA`) | przy CFG powyżej 1 tak (`-n`), czas kroku rośnie dwukrotnie |
| SDXL RealVisXL | CLIP-L i CLIP-G | krótkie frazy z przecinkami; zmierzony 11.10.2026 (`references/modele.md`), napisów nie odtwarza wiernie | przy CFG powyżej 1 tak (`-n "blurry, deformed, text, watermark"`) |

Wniosek praktyczny: prompt napisany jak do rozmowy działa w pierwszych trzech modelach, a w SDXL zamień go na frazy. Nie przenoś negatywów z SDXL do modeli
destylowanych: nie zadziałają, a model i tak je zignoruje.

## Język: polski czy angielski

Enkodery Qwen rozumieją polski, ale kompozycja z polskiego opisu bywa inna niż z angielskiego, a szczegóły faktur giną częściej. Zasada: pisz po angielsku,
po polsku tylko wtedy, gdy opisujesz coś lokalnego (nazwa potrawy, wygląd polskiej wsi), i zawsze porównaj wynik. Polecenia kadru i wolnej przestrzeni pisz
wprost w obu językach.

## Napisy w obrazie

Zasada nadrzędna: tekst klienta (nazwa firmy, hasło, cena) dokładasz poza generatorem, w `magick`, `inkscape` albo HTML z fontem marki. Generator służy
do tła z miejscem na ten tekst. Napis w obrazie dopuszczasz tylko wtedy, gdy jest elementem sceny (szyld na budynku, nadruk na kubku) i sprawdzasz go literka
po literce. Pomiar (10.10.2026, jedna próba na model, `assets/przyklady/napis-w-scenie.jpg`): szyld „MIÓD LIPOWY” na zielonych drzwiach, napis podany w prompcie literalnie
(`reads exactly: MIÓD LIPOWY`), 512 × 288. Z-Image-Turbo i Qwen-Image 2512 z Lightning napisały oba wyrazy poprawnie, łącznie z Ó. To jedna próba na model, więc o każdym
napisie w obrazie decyduje oglądanie; drobny napis na etykiecie (brief bez koncepcji, `references/przyklady-pasieka.md`) wyszedł jako wymyślone litery.

## Kroki i CFG

Modele destylowane (Z-Image-Turbo, FLUX.2 klein, Qwen-Image z Lightning) mają ustaloną liczbę kroków: 4 (Z-Image też 8) i `--cfg-scale 1`. Zmiana kroków zmienia
kompozycję tak samo jak zmiana ziarna, więc nie zmieniaj jej, gdy porównujesz prompty. Model niedestylowany (Chroma, SDXL) potrzebuje 12–30 kroków i CFG 4–7;
czas rośnie proporcjonalnie.

## Iteracja

1. Zmieniaj jedną rzecz na próbę (jedno zdanie lub słowo), zostaw ziarno i kroki.
2. Każdy obraz oglądaj, zanim zmienisz cokolwiek. Zapisz, co zadziałało.
3. Po dwóch próbach bez poprawy zmień ideę lub kadr, nie słownictwo.
4. Ziarno wygrywa z promptem: jeśli kompozycja jest zła we wszystkich próbach na jednym ziarnie, zmień ziarno przed zmianą promptu.

## Rozpoznawanie przyczyny zła

| Objaw | Najczęstsza przyczyna | Poprawka |
|---|---|---|
| podmiot ucięty | brak opisu kadru | zdanie o położeniu i kompletności |
| brak miejsca na tekst | brak opisu wolnej przestrzeni | zdanie o pustym obszarze i jego stronie |
| obraz „taki sam jak zawsze” | prompt banalny | wróć do koncepcji |
| zbyt wiele elementów | kilka podmiotów i nastrojów | jeden podmiot, jeden nastrój |
| dziwne litery | napis w obrazie | usuń, dołóż w `magick` |
| dwa źródła cienia | światło nieopisane | jedno źródło i jego kierunek |
| plastikowa skóra, wygładzone twarze | model destylowany przy bliskim planie | szerszy kadr, inny model (Qwen-Image) albo światło boczne |
| obiekt z dwoma uchami, sześć palców | geometria modelu | inne ziarno; sprawdzaj geometrię w każdym wariancie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sd-cpp` · danaco-id-0047 · plik `references/prompty.md`
