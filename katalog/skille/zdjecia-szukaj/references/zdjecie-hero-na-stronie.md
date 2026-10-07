---
skill: zdjecia-szukaj
danaco-id: danaco-id-0625
program: zdjecia-szukaj
plik: references/zdjecie-hero-na-stronie.md
temat: "Zdjęcie hero i tła sekcji na stronie: wybór kadru, rozmiary, formaty, HTML z srcset, placeholder, atrybucja i błędy"
---

# Zdjęcie hero na stronie

## Kiedy czytać ten plik

Czytaj go, gdy zdjęcie znalezione programem `zdjecia-szukaj` ma trafić na stronę jako hero, tło sekcji albo grafika
wpisu, gdy trzeba przygotować kilka rozmiarów i formatów, gdy zdjęcie obciąża stronę albo gdy `--pobierz` kończy się
błędem.

## Spis treści

1. Procedura
2. Wybór kadru
3. Rozmiary i formaty
4. HTML
5. Placeholder
6. Atrybucja
7. Błędy

## 1. Procedura

1. Wyszukaj kandydatów: temat, orientacja pozioma, duża szerokość i podgląd miniatur.
2. Obejrzyj 3 do 5 miniatur (narzędzie Read na ścieżce `podglad/<id>.jpg` albo wynik z `--podglad`).
3. Sprawdź kompozycję i kolory (sekcja 2).
4. Pobierz potrzebne rozmiary do katalogu zdjęć projektu.
5. Wstaw HTML z `srcset` (sekcja 4).
6. Zachowaj plik `.licencja.txt` w repozytorium.

## 2. Wybór kadru

- Miejsce na tekst: jednolite niebo, rozmyte tło, spokojny kolor.
- Kolory zgodne z marką: kolumna `kolory` indeksu zawiera nazwę i kod hex.
- Brak znaków towarowych i rozpoznawalnych twarzy w materiale reklamowym.
- Orientacja pozioma dla hero, pionowa dla kart i wąskich kolumn.
- Szerokość źródła co najmniej taka jak największy rozmiar na stronie.

## 3. Rozmiary i formaty

Zalecane szerokości dla hero: 2560, 1920, 1280 i 768 px; formaty `avif`, `webp` i `jpg`.

| Szerokość | Źródło |
|---|---|
| 1920 px, JPG | kopia lokalna zbioru, bez sieci |
| inne szerokości i formaty | Unsplash, wymagana sieć (w piaskownicy agenta jej nie ma) |

Skrypt `scripts/pobierz-zdjecie.sh` pobiera wiele par szerokość i format jednym wywołaniem, na przykład
`1920`, `1280:avif`, `768:webp`.

## 4. HTML

Hero jest zwykle elementem największej treści (LCP), więc ma `fetchpriority="high"` i nie ma `loading="lazy"`:

```html
<picture>
  <source type="image/avif" srcset="/img/hero-1280.avif 1280w, /img/hero-1920.avif 1920w" sizes="100vw">
  <img src="/img/hero-1920.jpg" srcset="/img/hero-1280.jpg 1280w, /img/hero-1920.jpg 1920w" sizes="100vw"
       width="1920" height="1280" alt="Opis treści zdjęcia po polsku" fetchpriority="high">
</picture>
```

Zasady:

- `width` i `height` równe wymiarom pliku zapobiegają przesunięciom układu,
- `alt` opisuje treść zdjęcia po polsku; zdjęcie czysto dekoracyjne ma `alt=""`,
- zdjęcia poniżej pierwszego ekranu mają `loading="lazy"`.

## 5. Placeholder

Kolumna `blur_hash` pozwala wyświetlić rozmyty obraz podczas ładowania (pakiety `blurhash` lub `thumbhash` z
magazynu pnpm). Prostsza metoda to dominujący kolor z kolumny `kolory` jako `background-color` kontenera.

## 6. Atrybucja

Atrybucja nie jest wymagana, ale dobra praktyka to podpis „Fot. autor / Unsplash” w stopce lub podpisie. Autor i
adres zdjęcia są w pliku `.licencja.txt` oraz w indeksie (kolumny `fotograf` i `strona zdjęcia`).

## 7. Błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `--pobierz` zwraca błąd | zdjęcie usunięto z Unsplash po wydaniu zbioru | wybierz inne zdjęcie |
| błąd przy innej szerokości | brak sieci w piaskownicy | użyj 1920 px albo wykonaj pobranie na koncie z siecią |
| hero ładuje się wolno | za duży plik lub brak `srcset` | kilka szerokości, `avif`, `fetchpriority` |
| tekst nieczytelny na zdjęciu | zbyt złożone tło | kadr z miejscem na tekst, nakładka |
| miniatury na stronie | skopiowano `podglad/` | tylko plik z `--pobierz` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zdjecia-szukaj` · danaco-id-0625 · plik `references/zdjecie-hero-na-stronie.md`
