---
skill: kroje-szukaj
danaco-id: danaco-id-0578
program: kroje-szukaj
plik: references/dobor-kroju-i-webfonty.md
temat: "Dobór kroju z polskimi znakami do strony lub aplikacji oraz przygotowanie webfontu WOFF2 z podzbiorem polskim"
---

# Dobór kroju i webfonty

## Kiedy czytać ten plik

Czytaj go, gdy po znalezieniu kandydatów programem `kroje-szukaj` trzeba wybrać jeden krój do tekstu,
nagłówków, interfejsu albo kodu, gdy krój ma trafić na stronę jako webfont (WOFF2, podzbiór znaków,
`@font-face`, preload) albo gdy na stronie brakuje polskich znaków mimo poprawnego kroju.

## Spis treści

1. Procedura doboru
2. Zestawienia sprawdzone
3. WOFF2 z podzbiorem polskim
4. Zakres znaków
5. CSS i preload
6. Kroje Fontsource i npm
7. Typowe błędy

## 1. Procedura doboru

1. Ustal rolę kroju: tekst ciągły (sans lub serif o dużej wysokości x), nagłówki (display, grotesk), interfejs
   (sans z cyframi tabelarycznymi) albo kod (mono).
2. Znajdź kandydatów z kompletem znaków, na przykład kategoria sans, polskie znaki i krój zmienny.
3. Sprawdź wagi z wyniku: do tekstu potrzebujesz co najmniej wag 400 i 700 z kursywą.
4. Obejrzyj polskie znaki w realnym tekście, na przykład „Zażółć gęślą jaźń. ŻÓŁW, ĄĘ, łódź, źdźbło”. Ogonki w
   ą i ę muszą być wyraźne, a kreska w ł nie może zlewać się z sąsiednimi literami. Szybki podgląd PNG robisz
   biblioteką `fonttools` z Pillow albo stroną testową w Chromium.
5. Zapisz wybór razem z licencją (kolumna `licencja`) w dokumentacji projektu.

Ocena wzrokowa nie zastępuje kontroli pliku: krój z podstawionymi glifami z kroju zastępczego wygląda poprawnie
w przeglądarce, a w PDF albo w aplikacji pokaże kwadraty.

## 2. Zestawienia sprawdzone

| Zastosowanie | Zestawienie |
|---|---|
| strona ogólna | Inter z Source Serif 4 |
| dokumentacja i produkt | IBM Plex Sans, IBM Plex Serif i IBM Plex Mono |
| edytorskie | Manrope z Literata |
| nagłówki wyraziste | Space Grotesk (nagłówki) z Inter |
| kontrast szeryfowy | Fraunces z Instrument Sans |
| narzędzia dla programistów | Geist z Geist Mono |
| styl klasyczny | Antykwa Półtawskiego lub Antykwa Toruńska (nagłówki) z Iwona |
| dokumenty biurowe | TeX Gyre Heros i TeX Gyre Termes jako wolne zamienniki Helvetiki i Timesa |

## 3. WOFF2 z podzbiorem polskim

Polecenie `/danaco-nexus/danaco-programs/bin/pyftsubset` (od 29.09.2026 środowisko `kod/narzedzia/fonttools`, fontTools 4.66
z biblioteką `brotli`) zapisuje WOFF2 wprost, bez `uvx` i bez sieci. Skrypt `scripts/podzbior-polski-woff2.sh`
wykonuje całość razem z plikiem CSS. Ręcznie:

```bash
F=/danaco-nexus/danaco-programs/zasoby/web/kroje/google/ofl/inter/'Inter[opsz,wght].ttf'
pyftsubset "$F" --unicodes="U+0000-00FF,U+0104-0107,U+0118-0119,U+0141-0144,U+015A-015B,U+0179-017C,U+2010-2027,U+2030-203A,U+20AC,U+2122" --layout-features='*' --flavor=woff2 --output-file=inter-pl.woff2
```

Zmienny Inter po takim podzbiorze ma około 95 KB. Dla kroju statycznego zrób osobne pliki na każdą wagę i styl.
Osie zmienne można zawęzić przed podzbiorem poleceniem `fonttools varLib.instancer` z argumentami
`wght=400:700` i `opsz=drop`.

## 4. Zakres znaków

| Zakres | Zawartość |
|---|---|
| U+0000-00FF | Basic Latin i Latin-1, w tym ó i Ó |
| U+0104-0107, U+0118-0119 | Ą ą Ć ć Ę ę |
| U+0141-0144 | Ł ł Ń ń |
| U+015A-015B | Ś ś |
| U+0179-017C | Ź ź Ż ż |
| U+2010-2027, U+2030-203A | typografia: półpauza, pauza, cudzysłowy „”, wielokropek |
| U+20AC | euro |
| U+2122 | znak towarowy |

Podzbiór `latin` z Google Fonts bez `latin-ext` nie zawiera ą, ę, ł, ś, ź i ż, bo te litery leżą w Latin
Extended-A. Dlatego własny podzbiór z powyższego zakresu jest pewniejszy niż gotowe pliki CSS z sieci.

## 5. CSS i preload

Deklaracja `@font-face` powinna powtarzać ten sam zakres w `unicode-range`:

```css
@font-face {
  font-family: "Inter";
  src: url("/fonts/inter-pl.woff2") format("woff2");
  font-weight: 100 900;
  font-style: normal;
  font-display: swap;
  unicode-range: U+0000-00FF, U+0104-0107, U+0118-0119, U+0141-0144, U+015A-015B, U+0179-017C, U+2010-2027, U+2030-203A, U+20AC, U+2122;
}
```

Preload dodaj tylko dla kroju tekstu głównego: `<link rel="preload" href="/fonts/inter-pl.woff2" as="font"
type="font/woff2" crossorigin>`. Atrybut `crossorigin` jest wymagany nawet przy tej samej domenie.

## 6. Kroje Fontsource i npm

Kroje z `kroje/fontsource/<id>` mają gotowy plik `<id>.css` z `@font-face`: skopiuj katalog `static/` i plik CSS do
projektu. W projektach npm użyj `@fontsource-variable/<rodzina>` z magazynu pnpm (instalacja
`pnpm install --prefer-offline`).

## 7. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| WOFF2 się nie tworzy, brak `brotli` | użyto środowiska `dane` zamiast narzędzia | `pyftsubset` z `/danaco-nexus/danaco-programs/bin` |
| brak ą ę ł na stronie | podzbiór `latin` bez `latin-ext` | własny podzbiór z sekcji 3 |
| ogonki z innego kroju | brak glifów w pliku, podstawiony krój zastępczy | wybierz krój z `polskie_znaki = tak` |
| zbyt duży plik | cały krój zamiast podzbioru | podzbiór i zawężenie osi |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kroje-szukaj` · danaco-id-0578 · plik `references/dobor-kroju-i-webfonty.md`
