---
skill: comfyui
danaco-id: danaco-id-0954
program: comfyui
plik: references/przyklady.md
temat: "Rozpracowane przykłady pracy w ComfyUI z obrazami wzorcowymi: koncepcja kontra banał, słowa o jakości, tekst w obrazie, powiększenie, język i liczba kroków"
---
# Przykłady rozpracowane

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy chcesz zobaczyć, jak wygląda dobra i zła praca na tym samym briefie, albo gdy musisz uzasadnić decyzję klientowi obrazem. Wszystkie
przykłady pochodzą z jednej serii pomiarów z 10.10.2026 (Z-Image Turbo, 8 kroków, ziarno 1, 576 × 320, o ile nie podano inaczej). Plansze leżą w `assets/przyklady/`.

Brief wspólny: baner strony pracowni stolarskiej „Brzoza”; odbiorca to osoby ceniące ciszę i naturalne materiały; na obrazie ma zostać miejsce na nagłówek.

## 1. Koncepcja kontra banał (`assets/przyklady/banal-idea-kadr.jpg`)

| Krok | Prompt (skrót) | Wynik | Wniosek |
|---|---|---|---|
| A. bez koncepcji | `wooden furniture workshop, professional photo, high quality, 4k` | stół w warsztacie, narzędzia, brak miejsca na tekst | banał branży (tabela w `references/koncepcja-obrazu.md`) |
| B. z ideą | `A single birch dining chair in an almost empty room, low morning sun from the left casting a long soft shadow across a plastered wall, large calm empty area of wall on the right left free for a headline, muted warm greys and pale wood, 35mm photograph, shallow depth of field, quiet minimal mood` | cichy kadr, ale krzesło ucięte przy dolnej krawędzi | pomysł działa, forma jeszcze nie |
| C. z ideą i kadrem | prompt B plus `the whole chair fully visible in the lower left third of the frame with empty floor below it` | całe krzesło, długi cień, wolna ściana po prawej | użyteczny baner |

Pomiary skryptem: A jasność 0,468, kontrast 0,237, ostrość 138,1; B 0,591, 0,188, 34,9. Wysoka ostrość A wynika z mnóstwa narzędzi, a nie z lepszej jakości.

Dlaczego C jest dobry: ma jedną myśl (pauza), jeden podmiot, jedno źródło światła i jawnie opisany układ. Nic w obrazie nie wymaga objaśnienia.
Dlaczego B został odrzucony: kadr, który model dobrał sam, ucina podmiot; model nie wie, że potrzebujesz całego krzesła.

Czego nie zrobiono: nie dopisano „professional”, „modern”, „high quality”. Te słowa niczego nie opisują.

## 2. Słowa o jakości nie pomagają (`assets/przyklady/slowa-o-jakosci.jpg`)

Prompt B plus `masterpiece, best quality, ultra detailed, 8k, trending on artstation, award-winning, highly detailed`, to samo ziarno.

Wynik: inna kompozycja, ostrość 28,4 wobec 34,9, brak poprawy szczegółów. Dopisek zmienił scenę, bo każde słowo trafia do
enkodera tekstu i przesuwa obraz, a ten model nie ma „trybu wysokiej jakości” uruchamianego takimi hasłami.

Reguła: każde słowo w prompcie opisuje coś, co ma być widać (aparat, światło, materiał, kadr). Słowa o jakości usuń.

## 3. Napisy w obrazie (`assets/przyklady/tekst-w-obrazie.jpg`)

| Prompt (skrót) | Co wyszło |
|---|---|
| plakat, duży czarny nagłówek `BRZOZA`, poniżej mały napis `pracownia stolarska`, rysunek gałązki brzozy po prawej | nagłówek `BRZOZA` poprawny; mały napis przeczytany jako `pracownia staroska` (zgubiona litera, zniekształcone `o`) zamiast `stolarska` |
| plakat, duży czarny nagłówek `ŻÓŁTY ŚWIT` w lewym górnym rogu, rysunek gałązki po prawej | nagłówek poprawny, łącznie z `Ż`, `Ó`, `Ł` i `Ś` |

Wniosek z dwóch prób (nie reguła ogólna): krótki, duży nagłówek bywa czytelny, także z polskimi znakami; mały tekst jest zawodny. Przy tej niepewności
procedura jest jedna: napis dokładaj poza generatorem (`magick -annotate` albo HTML z fontem marki), a jeśli musi być w obrazie, to krótki, duży i oglądany
w 100% przed oddaniem. Obejrzenie jest obowiązkowe, bo nie da się przewidzieć, czy kolejne ziarno nie zepsuje liter.

## 4. Powiększenie szkicu (`assets/przyklady/powiekszenie-img2img.jpg`)

Szkic C powiększono do 864 × 480 i dopracowano `img2img` z `denoise` 0,35. Struktura tynku i drewna została dorysowana, kompozycja i paleta pozostały
(dssim 0,021; ostrość 14,2 → 17,4). Czas 513 s na obciążonym serwerze. Szczegóły: `references/powiekszanie-i-img2img.md`.

## 5. Język promptu (`assets/przyklady/jezyk-promptu.jpg`)

Ta sama scena opisana po angielsku (przykład 1B) i po polsku (`Pojedyncze brzozowe krzesło w prawie pustym pokoju, niskie poranne światło z lewej strony…`),
to samo ziarno. Oba prompty zostały zrozumiane (brzozowe krzesło, poranne światło, długi cień na tynku), lecz kompozycje różnią się: w polskim krzesło stoi
na środku, a wolnej ściany po prawej nie ma. Kadr i wolną przestrzeń trzeba więc opisać wprost niezależnie od języka (`references/prompty.md`).

## 6. Liczba kroków (`assets/przyklady/kroki-4-8-12.jpg`)

Ten sam prompt i ziarno przy 4, 8 i 12 krokach: 84 s, 171–234 s i 225 s. Wszystkie trzy obrazy są poprawne, ale każdy ma inny kadr; 4 kroki dają użyteczny
szkic w połowie czasu. Liczba kroków jest zmienną kompozycji tak jak ziarno: zmieniaj ją osobno od promptu.

## 7. Plansza szkiców z `scripts/szkice.py` (`assets/przyklady/plansza-szkicow.jpg`)

Dwa kierunki z `assets/kierunki-wzor.tsv` (cisza i skala), jedno ziarno, 384 × 384; zadania trwały 358 s (pierwsze, z wczytaniem modeli, przy obciążonym
serwerze) i 162 s. Plansza ma wiersz na kierunek i kolumnę na ziarno. Kierunki różnią się ideą, nie stylem: jedno krzesło przy pustej ścianie kontra mały stołek
w ogromnej jasnej hali. Na tej planszy wybiera się kierunek, a dopiero potem dopracowuje obraz.

## Wzór karty koncepcji dla przykładu 1

```yaml
rdzen: Pracownia robi meble dla ludzi, którzy cenią ciszę.
wybrany_kierunek: cisza (krzesło jako pauza)
odrzucone: skala, dom po meblach (słabszy związek z marką), zaskoczenie (zbyt odległe od oferty)
test_koncepcji: opowiadalna w jednym zdaniu; działa na miniaturze; zostawia miejsce na nagłówek
prompt: wariant C
ziarno: 1
rozmiar: 576x320
```

Pełny wzór karty: `assets/karta-koncepcji.yaml`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `comfyui` · danaco-id-0954 · plik `references/przyklady.md`
