---
skill: zdjecia-szukaj
danaco-id: danaco-id-0625
program: zdjecia-szukaj
plik: references/zbior-zdjec-i-licencje.md
temat: "Zbiór Unsplash Lite na serwerze, kolumny indeksu, źródła online, licencje zdjęć stockowych i zasady dotyczące osób na zdjęciach"
---

# Zbiór zdjęć i licencje

## Kiedy czytać ten plik

Czytaj go, gdy trzeba wiedzieć, co zawiera lokalny zbiór zdjęć przeszukiwany przez `zdjecia-szukaj`, jak zbudowany jest
indeks, które pliki wolno opublikować, jakie są źródła online i co wolno zrobić ze zdjęciem z danej licencji.

## Spis treści

1. Zbiór Unsplash Lite
2. Kolumny indeksu
3. Zakres tematyczny
4. Źródła online
5. Licencje zdjęć
6. Osoby na zdjęciach
7. Czego nie publikować

## 1. Zbiór Unsplash Lite

Zbiór leży w `/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite` (tylko do odczytu dla kont; zapis robi właściciel
serwera). To Unsplash Lite Dataset w wersji 1.4.0, 25 000 zdjęć.

| Element | Zawartość | Zastosowanie |
|---|---|---|
| `indeks.tsv` | indeks 25 000 zdjęć | wyszukiwanie przez `zdjecia-szukaj` |
| `podglad/` | miniatury o szerokości 640 px | oglądanie wyników, tylko wewnętrznie |
| `1920/` | kopie o szerokości 1920 px | źródło dla `--pobierz`, tylko wewnętrznie |
| `dane/` | pliki zbioru | dane wyjściowe zbioru |
| `manifest.json` | opis zbioru | metadane |

Plik na stronę wydaje wyłącznie `zdjecia-szukaj --pobierz`: zdjęcie 1920 px pochodzi z kopii `1920/` bez sieci, inne
rozmiary są pobierane z Unsplash.

## 2. Kolumny indeksu

Indeks ma kolumny: photo_id, orientacja (pozioma, pionowa, kwadratowa), szerokość, wysokość, opis, opis_ai, słowa
kluczowe (do 25, po angielsku, według pewności), kolory (nazwa i kod hex), fotograf, login, miejsce, kraj, strona
zdjęcia, URL obrazu, blur_hash, ścieżka miniatury i licencja.

Zastosowanie kolumn:

- `orientacja`, `szerokość` i `wysokość` sterują opcjami `--orientacja` i `--min-szer`,
- `kolory` sterują opcją `--kolor` i pomagają dobrać zdjęcie do barw marki,
- `blur_hash` służy do placeholdera podczas ładowania,
- `fotograf` i `strona zdjęcia` służą do podpisu autora,
- `licencja` zapisuje się w pliku `.licencja.txt` obok pobranego zdjęcia.

Słowa kluczowe są angielskie. Program tłumaczy słownikiem około 150 polskich słów (las, góry, biuro, kawa, ludzie,
miasto, zachód, zima, jedzenie i inne); pozostałe słowa podawaj po angielsku.

## 3. Zakres tematyczny

Zbiór jest mocno przyrodniczy: krajobrazy, góry, morze, miasto, architektura, zwierzęta, jedzenie. Zdjęć biurowych
i ludzi przy pracy jest mało, więc przy takich tematach używaj `--online`.

## 4. Źródła online

| Źródło | Jak | Klucz |
|---|---|---|
| Openverse, Wikimedia Commons, Pexels, Unsplash (API) | `szukaj-zdjec` albo `zdjecia-szukaj --online` | `PEXELS_API_KEY`, `UNSPLASH_ACCESS_KEY` |
| Pixabay | `pixabay szukaj "..."` | `PIXABAY_API_KEY` |
| Openverse obrazy i audio, NASA, Jamendo | `stock-szukaj openverse-obrazy "forest" --komercyjne`, `stock-szukaj nasa "apollo"` | zależnie od źródła |

Tryb online wymaga sieci, której w piaskownicy agenta nie ma. Klucze trzymaj w zmiennych środowiskowych, nigdy w
plikach projektu.

## 5. Licencje zdjęć

| Licencja | Komercyjnie | Atrybucja | Uwagi |
|---|---|---|---|
| Unsplash License | tak, bez opłat | nie, mile widziana | nie sprzedawać niezmienionych kopii; nie budować konkurencyjnego serwisu |
| Unsplash Dataset Terms | przechowywanie i użytek wewnętrzny | brak | nie publikować zbioru, miniatur `podglad/` ani katalogu `1920/`; plik na stronę przez `--pobierz` |
| Pexels License | tak | nie | nie sprzedawać niezmienionych kopii; osoby na zdjęciach bez sugerowania poparcia |
| Pixabay Content License | tak | nie | nie sprzedawać bez zmian, nie używać jako znaku towarowego |
| Wikimedia Commons | per plik | zależnie od licencji | sprawdzaj każdy plik (`szukaj-zdjec`) |
| CC BY | tak | tak: autor, tytuł, licencja, odsyłacz | podpis przy zdjęciu lub w stopce |
| CC BY-SA | tak, utwór zależny na tej samej licencji | tak | w materiałach klienta omijaj |
| NC, ND lub bez licencji | nie lub bez zmian | brak | tylko prace niekomercyjne i wewnętrzne |

Atrybucja nie jest wymagana dla Unsplash, ale dobra praktyka to podpis „Fot. autor / Unsplash” w stopce lub
podpisie zdjęcia; tekst znajdziesz w pliku `.licencja.txt`.

## 6. Osoby na zdjęciach

Wolne licencje stockowe nie dają zgody modela. W reklamie, zdrowiu, polityce i tematach wrażliwych unikaj
rozpoznawalnych osób albo używaj zdjęć z sesji klienta. Zdjęcia produktów klienta i ludzi do reklam to zadanie
własnej sesji, nie zbioru stockowego.

## 7. Czego nie publikować

- Miniatur z `podglad/`: to kopie wewnętrzne.
- Katalogu `1920/` w całości: warunki zbioru zabraniają publikacji zbioru.
- Zdjęć bez pliku `.licencja.txt` w repozytorium projektu.
- Zdjęć z wątpliwym pochodzeniem: wróć do wyszukiwania i wydaj plik przez `--pobierz`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zdjecia-szukaj` · danaco-id-0625 · plik `references/zbior-zdjec-i-licencje.md`
