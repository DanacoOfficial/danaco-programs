---
skill: magick
danaco-id: danaco-id-0976
program: magick
plik: references/wsady-i-pomiar-czasu.md
temat: "Wsadowe przetwarzanie setek plików: równoległość, pomiar czasu, wybór silnika"
---
# Wsady i pomiar czasu

Kiedy czytać ten plik: masz od kilkunastu do tysięcy plików. Przy pojedynczym pliku nic z tego nie ma znaczenia; przy setkach różnica to minuty albo godziny, a czas trzeba zmierzyć, nie zgadywać.

## Skrypt

```bash
bash $SKILL_DIR/scripts/wsad-z-pomiarem.sh KATALOG_WEJ KATALOG_WY 800 webp magick 8 80
bash $SKILL_DIR/scripts/wsad-z-pomiarem.sh KATALOG_WEJ KATALOG_WY 800 webp vips   8 80
```

Argumenty: katalog wejściowy, wyjściowy, szerokość, format, silnik (`magick` albo `vips`), liczba procesów, jakość. Wyniki trafiają do `KATALOG_WY/SILNIK/`, na stdout leci jedna linia: liczba wyników z liczbą wejść, czas łączny, czas na plik, procesy, suma megabajtów. Oryginały nie są zmieniane. Różnica między „wejść” a „wyników” to błędy; pierwsze trzy skrypt wypisze.

## Zmierzone (10.10.2026, 60 zdjęć JPEG 1920 px, do WebP 800 px, jakość 80, serwer obciążony: średnia 46 na 32 rdzeniach)

| Silnik | 1 proces | 4 procesy | 8 procesów |
|---|---|---|---|
| `magick` (`OMP_NUM_THREADS=1`) | 17,2 s | 4,6 s | 2,5 s |
| `vipsthumbnail` | 17,7 s | 4,9 s | 2,3 s |

Wnioski:

- **Równoległość procesów daje 7×**: osiem procesów skraca 17 s do 2,5 s. To jest główna dźwignia przy wsadzie, ważniejsza niż wybór silnika.
- Na zdjęciach do 2 Mpx `magick` jest równy `vips`. Przewaga `vips` (2× szybciej, kilka razy mniej pamięci) pojawia się przy dużych obrazach: aparaty 24+ Mpx, skany, mozaiki; powyżej 256 Mpx `magick` zatrzyma polityka (limit 256 MP, 1 GiB pamięci), a `vips` przetwarza strumieniowo.
- **`OMP_NUM_THREADS=1` w każdym z równoległych procesów**: `magick` sam wielowątkowo rozbija obraz, a osiem procesów po cztery wątki rywalizuje o rdzenie i wynik bywa gorszy niż osiem po jednym. W pętli sekwencyjnej (jeden proces) zostaw domyślne wątki.
- `-thumbnail` łączy skalowanie z usunięciem metadanych i jest przeznaczone do miniatur; do zdjęć na stronę używaj `-resize` z jawnym filtrem i wyostrzeniem, żeby kontrolować wynik.

## Zasady dla wspólnego serwera

- `nice -n 10`, procesów najwyżej tyle, ile przyznaje zlecenie (zwykle 4–8), `timeout` na całość.
- Czasy obserwowane pod obciążeniem są zawyżone i niepowtarzalne; porównuj silniki **w tym samym uruchomieniu**, jeden po drugim, nie z liczbami z innych dni.
- Dla wsadów ponad 10 min uruchom w tle, zapisz PID i zatrzymuj po PID, nigdy po nazwie procesu.

## Wzorce, które działają

Pętla z `xargs` (każdy plik niezależny, nazwy ze spacjami bezpieczne):

```bash
find we -maxdepth 1 -name '*.jpg' -print0 | nice -n 10 xargs -0 -P 8 -I{} \
  sh -c 'OMP_NUM_THREADS=1 magick "$1" -auto-orient -resize "1600x>" -strip -quality 82 "wy/$(basename "$1")"' _ {}
```

`mogrify` do jednego katalogu (jeden proces, wątki wewnętrzne; wygodne do kilkudziesięciu plików):

```bash
magick mogrify -path wy -format webp -resize '800x>' -quality 80 we/*.jpg     # bez -path nadpisuje oryginały
```

Pomiar własnym poleceniem: `/usr/bin/time -f '%e s, %M kB szczytu' polecenie` zwraca czas i szczyt pamięci; szczyt przy `magick` na obrazie 24 Mpx to rząd 0,5–1 GiB (blisko limitu polityki), więc wiele równoległych procesów na dużych plikach kończy się `cache resources exhausted`.

## Po wsadzie: kontrola

1. Liczba wyjść równa liczbie wejść (`ls wy | wc -l`).
2. Losowe 6 plików na arkusz (`arkusz-porownawczy.sh`) i `Read`: żaden obrócony, żaden pusty.
3. Najmniejszy i największy plik (`ls -S wy | sed -n '1p;$p'`): skrajne rozmiary zdradzają obrazy uszkodzone albo puste.
4. `scripts/kontrola-obrazu.sh` na próbce: orientacja, GPS, profil.
5. Podaj w raporcie: liczba plików, silnik, procesy, czas łączny i na plik, suma przed i po.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `magick` · danaco-id-0976 · plik `references/wsady-i-pomiar-czasu.md`
