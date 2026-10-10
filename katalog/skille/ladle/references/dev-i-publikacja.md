---
skill: ladle
danaco-id: danaco-id-1088
program: ladle
plik: references/dev-i-publikacja.md
temat: "Serwer deweloperski, oglądanie zbudowanego katalogu, zrzuty historii i wysyłka klientowi"
---

# Dev, podgląd i publikacja

Kiedy czytać ten plik: chcesz obejrzeć katalog w przeglądarce, zrobić zrzuty historii albo przekazać katalog klientowi.

## Serwer deweloperski

```bash
bash scripts/przygotuj-projekt.sh .
cp assets/vite.config.mjs .
timeout 600 ladle serve -p 20990 --viteConfig vite.config.mjs </dev/null > serve.log 2>&1 &
```

Serwer odpowiada po ok. 2 s, przy pierwszym uruchomieniu Vite optymalizuje zależności (komunikat `new dependencies optimized … reloading`). Zmiany w historiach odświeżają stronę same. Po pracy zakończ proces (`kill`, `timeout`).

## Katalog zbudowany

`ladle build` zapisuje stronę statyczną w `build/` (z `meta.json`). Do oglądania wystarczy `jwebserver -d "$PWD/build" -p 20991` albo `ladle preview`. Adres historii z parametrami: `/?story=<id>&mode=preview&theme=dark&width=390`. Czysty adres `/` otwiera pierwszą historię z menu.

## Zrzuty historii

`python3 scripts/zrzuty-historii.py build zrzuty --port 20992 --motyw dark --szerokosc 390 --wysokosc 200` zapisuje `zrzuty/<id>-<motyw>.png` i wypisuje nazwę każdej historii. Zrzuty służą do:

- oglądania przez agenta: obejrzyj skrajne historie (długi tekst, wyłączony, ciemny motyw);
- regresji wizualnej: zrzuty „przed” i „po” porównaj `odiff` (przed porównaniem usuń zmienność skryptem stabilizującym z paczki `shot-scraper`).

Zrzut `Story not found` oznacza zły identyfikator: porównaj go z `meta.json`.

## Wysyłka klientowi

Katalog to strona statyczna: `build/` wgraj na hosting plików. Adres historii działa także z parametrami, ale ścieżkę `/` obsługuje serwer bez przepisywania tras, bo Ladle czyta stan z zapytania. Dla publikacji w podkatalogu użyj opcji `--base` albo pola `base` i po wgraniu zrób zrzut, żeby potwierdzić ścieżki zasobów. Interfejs jest po angielsku: dołącz jedno zdanie instrukcji (menu po lewej, panele pod komponentem, skrót `d` dla ciemnego motywu).

## Porządek

Katalog `build/`, `node_modules` i zrzuty usuń po pracy, jeśli nie są częścią repozytorium. Pliki próbne trzymaj w `$TMPDIR`, nie w katalogu domowym.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ladle` · danaco-id-1088 · plik `references/dev-i-publikacja.md`
