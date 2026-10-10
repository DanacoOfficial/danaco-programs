---
skill: histoire
danaco-id: danaco-id-1083
program: histoire
plik: references/dev-i-publikacja.md
temat: "Serwer deweloperski, oglądanie zbudowanego katalogu, zrzuty wariantów i wysyłka klientowi"
---

# Dev, podgląd i publikacja

Kiedy czytać ten plik: chcesz obejrzeć katalog w przeglądarce, zrobić zrzuty wariantów albo przekazać katalog klientowi.

## Serwer deweloperski

```bash
bash scripts/przygotuj-projekt.sh .
timeout 600 histoire dev -p 20970 </dev/null > dev.log 2>&1 &
```

Start zajmuje ok. 20 s: pierwsze żądanie przed gotowością kończy się odmową połączenia. Czekaj w pętli na kod 200, a po pracy zakończ proces (`kill`, `timeout`). Komunikaty `Failed to resolve dependency: flexsearch …` na początku logu nie przeszkadzają. Przy każdej zmianie pliku `.story.vue` strona odświeża się sama.

## Katalog zbudowany

`histoire build` zapisuje stronę statyczną w `.histoire/dist`. Do oglądania lokalnie wystarczy `jwebserver -d "$PWD/.histoire/dist" -p 20971`. Przy `routerMode: "hash"` działają adresy historii, a każdy wariant ma stały adres `__sandbox.html?storyId=…&variantId=…`. Lista identyfikatorów jest w `histoire.json`.

## Zrzuty wariantów

`python3 scripts/zrzuty-wariantow.py .histoire/dist zrzuty --port 20972 --szerokosc 400 --wysokosc 120` zapisuje `zrzuty/<id wariantu>.png` i wypisuje tytuł każdego. Szerokość 390 odpowiada telefonowi, 1280 komputerowi. Zrzuty są podstawą do:

- oglądania przez agenta: obejrzyj zrzuty skrajnych wariantów i oceń zawijanie, kontrast i odstępy;
- regresji wizualnej: zrzuty „przed” i „po” porównaj `odiff` (przed porównaniem usuń zmienność przez skrypt stabilizujący z paczki `shot-scraper`, bo katalog zawiera animacje przejść).

## Wysyłka klientowi

Katalog to zwykła strona statyczna: katalog `.histoire/dist` można wgrać na dowolny hosting plików. Dla adresów bez przepisywania tras ustaw `routerMode: "hash"`. Po wgraniu otwórz adres wariantu z `__sandbox.html` i zrób zrzut, żeby sprawdzić, że ścieżki zasobów są poprawne w miejscu publikacji. Klient widzi interfejs po angielsku (Controls, Docs), więc dołącz jedno zdanie instrukcji: wybierz wariant po lewej, zmieniaj właściwości po prawej.

## Porządek

Katalog `.histoire/`, `node_modules` i zrzuty usuń po pracy, jeśli nie są częścią repozytorium; w repozytorium dopisz je do `.gitignore`. Pliki próbne trzymaj w `$TMPDIR`, nie w katalogu domowym.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `histoire` · danaco-id-1083 · plik `references/dev-i-publikacja.md`
