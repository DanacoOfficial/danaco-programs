---
skill: danaco-web-katalog
danaco-id: danaco-id-0099
program: danaco-web-katalog
plik: references/przerabianie-na-marke.md
temat: "Przerabianie witryny z presetu na markę: blok marki w tokens.css, krój, treść, podmiana fikcyjnej marki, układ strony głównej, obrazy i ruch"
---

# Przerabianie gotowca na markę

Kiedy czytać ten plik: po złożeniu witryny z presetu (`zloz-witryne.sh`), gdy trzeba zrobić z niej stronę konkretnej marki. Preset
jest półproduktem: ma poprawną strukturę, dostępność i stany, a nie ma marki. Przeróbka to sześć dźwigni; zmiana tylko jednej
(zwykle koloru) zostawia stronę rozpoznawalną jako preset. Ogólne zasady doboru koloru, kroju i skali: paczka `tailwindcss`
(`references/kolor-i-kontrast.md`, `typografia-i-rytm.md`); tu tylko mechanika Kitu.

## Sześć dźwigni

| # | Dźwignia | Gdzie | Narzędzie |
|---|---|---|---|
| 1 | kolor marki | blok `@danaco:marka` na końcu `themes/<motyw>/tokens.css` | `scripts/blok-marki.py` |
| 2 | krój nagłówków | `themes/<motyw>/fonts/` + `meta.json` (`fonts`) + `--font-heading` | pliki z `kit/kroje/` (30 krojów) |
| 3 | nazwa, kontakt, adres, ton | `site.yaml` (`site`, `cta`, `footer`) i `content/` | `scripts/podmien-marke.py` |
| 4 | układ strony głównej | `pages[0]` w `site.yaml`: `replace: true` i własne `sections` | `danaco-web-katalog pokaz ID --json` |
| 5 | obraz, logo, ikona | `public/`, `site.logo` albo `site.logoIcon` | paczki obrazowe; `danaco-ikona` |
| 6 | ruch i gęstość | `--space-section`, `--radius-*`, `--duration-*` w `tokens.css` | edycja tokenów |

## Kolejność operacji

1. **Skopiowany motyw jest Twój.** `zloz-witryne.sh` kopiuje motyw do `themes/` projektu. Zmiany robisz w kopii, nigdy w
   `kit/themes` (tylko do odczytu).
2. **Kolor marki** jednym poleceniem:

   ```bash
   python3 -I $SKILL_DIR/scripts/blok-marki.py '#8A4B1F' --motyw themes/warm-earth/tokens.css --dopisz themes/warm-earth/tokens.css
   ```

   Skrypt zamienia kolor wejściowy na skalę `--brand-50…950` w OKLCH i dobiera stopień na `--color-primary` tak, by miał
   co najmniej 4,5:1 na `--color-bg`, `--color-surface` i `--color-surface-2` (kolor główny bywa tekstem linku) oraz
   by tekst na przycisku miał 4,5:1; osobno dla trybu ciemnego. Wywołanie jest idempotentne: stary blok jest zastępowany.
   Gdy skrypt kończy się kodem 1, kolor jest za jasny albo za szary dla tego motywu: zmień jasność koloru, nie próg.
3. **Krój nagłówków**: wybierz krój z `kit/kroje/` (lista w `danaco-kroj`), skopiuj plik WOFF2 do `themes/<motyw>/fonts/`, dopisz
   wpis w `meta.json` (`fonts`) i `--font-heading: "<Rodzina>", var(--font-body);` w `tokens.css`. Zmieniaj krój nagłówków,
   krój tekstu zostaw z motywu (czytelność długich akapitów jest przetestowana). Polskie znaki sprawdź zrzutem: „ąęłńóśźż”
   w nagłówku.
4. **Marka i treść**: `site.name`, `site.url`, `contact`, `tagline`, `description` w `site.yaml`, potem
   `podmien-marke.py KATALOG --nowa NAZWA --domena DOMENA`. Skrypt podmienia nazwę, jej wariant bez polskich znaków (adresy
   e-mail i domeny) i domenę, a potem wypisuje pozostałe wystąpienia (odmiany, np. „Soli”), które poprawiasz ręcznie.
5. **Strona główna**: zastąp domyślny układ własnym (`replace: true`, `sections: [...]`). To najczęściej jedyny sposób na
   pozbycie się tekstu domyślnego typu `home`. Każda sekcja z `przyklad_props` → własne treści, nie zmieniony tylko tytuł.
6. **Nazwa pakietu**: `package.json` (`name`, `description`); `public/favicon.svg` z kolorem marki.
7. **Kontrola**: `kontrola-witryny.cjs` w trybie jasnym i ciemnym z `--zakazane "<stara marka>,lorem"`.

## Treść: zasady

| Zasada | Powód | Pomiar |
|---|---|---|
| po polsku, z `lang="pl"`, bez „Lorem”, „Kliknij tutaj”, „Dowiedz się więcej” bez celu | treść domyślna ujawnia gotowiec | `--zakazane` |
| nagłówek mówi, co strona daje, nie kim jest firma | pierwsze dwie sekundy | test czytania samych nagłówków |
| liczby tylko prawdziwe (rok założenia, liczba rodzajów) | wymyślone liczby niszczą zaufanie szybciej niż ich brak | każda liczba ma źródło w karcie |
| kwoty z `&nbsp;` przed walutą, daty długie („14 października”) | rozdzielona kwota i data to typowy błąd składu | przegląd zrzutu |
| jedno główne CTA, ta sama etykieta w hero, w środku i na końcu | rozproszone wezwania obniżają konwersję | policz etykiety |
| etykiety przycisków: czasownik + przedmiot („Zamów chleb”) | „Wyślij”, „OK” nie mówią, co się stanie | przegląd |

## Układ strony głównej: przykład przeróbki

Domyślna strona główna presetu `restaurant`: hero z atrapą okna, sześć kart „Od czego zacząć”, tło `muted`, puste pole i CTA
„Porozmawiajmy o Twoim projekcie”. Po przeróbce: hero typograficzne z liczbą godzin, trzy zasady z numerami, trzy kroki z czasem,
CTA z konkretną ofertą. Kod: `assets/przyklad-zakwas/home-sekcje.yaml`, pełny przebieg i liczby: `references/przyklad-piekarnia.md`.

## Obrazy

Kit nie ma zdjęć marki: sekcje bez obrazu używają `Placeholder`, który wygląda jak atrapa. Do oddania zastąp go prawdziwym
zdjęciem klienta albo wybierz wariant sekcji bez obrazu. Zdjęcia stockowe i obrazy generowane: programy dziedzin `grafika` i
`obraz` (przetwarzanie do WebP/AVIF), zasoby i ikony: `danaco-zasoby`, `danaco-ikona`. Każdy obraz ma `alt` (pole `alt` jest
w schemacie obrazu Kitu, więc budowa zatrzymuje się bez niego).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-web-katalog` · danaco-id-0099 · plik `references/przerabianie-na-marke.md`
