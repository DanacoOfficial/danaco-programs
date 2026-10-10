---
skill: tailwindcss
danaco-id: danaco-id-1246
program: tailwindcss
plik: references/gotowce.md
temat: "Start od profesjonalnych gotowców zamiast pustej kartki: bloki-ui, danaco-web-katalog, motyw-shadcn, dembrandt i designlang; wybór, adaptacja i pułapki"
---

# Gotowce zamiast pustej kartki

Kiedy czytać ten plik: na początku budowy każdej sekcji, strony albo ekranu, **zanim** napiszesz
pierwszy układ od zera. Gotowiec to profesjonalnie dopracowany układ z rytmem, stanami i
proporcjami, których model sam rzadko osiąga. Twoja praca to koncepcja (`koncepcja.md`), tokeny,
treść i poprawki z pomiaru, a nie wymyślanie od nowa siatki cennika.

## Skąd brać

| Potrzeba | Program | Skala | Co dostajesz |
|---|---|---|---|
| pojedyncza sekcja lub komponent w HTML + Tailwind, React, Vue, Svelte | `bloki-ui` | 13 405 bloków, 45 bibliotek, bez sieci | kod do skopiowania (`szukaj`, `pokaz`, `kopiuj`) |
| sekcje spójne w jednym systemie, motywy, presety branżowe, typy podstron, szablony | `danaco-web-katalog` | Kit: 261 sekcji, 51 motywów, 12 presetów, 65 typów podstron; kolekcja: 816 szablonów, 11 327 bloków | opisy, `props`, **zrzuty ekranu** w trybach jasny i ciemny, na komputerze i telefonie |
| komponenty React (przyciski, formularze, okna) | `shadcn` | rejestr shadcn/ui | kod w `src/components/ui` projektu |
| motyw kolorystyczny komponentów | `motyw-shadcn` | 42 presety | zmienne CSS jasne i ciemne w `@theme inline` |
| system projektowy istniejącej strony wzorcowej lub klienta | `dembrandt`, `designlang` | dowolny adres | tokeny (kolory z rolami, typografia, odstępy, cienie) do `@theme` |
| ikony, kroje, ilustracje | `danaco-zasoby`, `danaco-ikona`, `danaco-kroj` | — | zasoby graficzne (paczek tych programów nie zmieniasz) |

Kolejność zapytania: **Kit** (`danaco-web-katalog`, spójny system z motywami) → **bloki**
(`bloki-ui`, szeroki wybór) → od zera (tylko gdy nic nie pasuje do **koncepcji**).

## Przepływ: od koncepcji do gotowca

1. Karta koncepcji gotowa (`koncepcja.md`): wiesz, czego szukasz (przekaz, gęstość, ton).
2. Wyszukaj 3–5 kandydatów w kategoriach potrzebnych sekcji (hero, cennik, FAQ, formularz,
   stopka, panel).
3. **Obejrzyj zrzuty**, zanim skopiujesz kod: Kit ma gotowe PNG (`zrzuty` w wyniku `--json`).
4. Wybierz 2–3 do pętli wariantów (`petla-wariantow.md`) i zmierz.
5. Zaadaptuj zwycięzcę: tokeny projektu, treść po polsku, nagłówki, stany.
6. Zmierz ponownie i obejrzyj; porównaj z karą koncepcji.

## `bloki-ui`

```bash
bloki-ui szukaj cennik --framework html --limit 6        # lista: id, framework, nazwa, ścieżka
bloki-ui szukaj pricing --framework react --limit 3      # nazwa angielska też działa
bloki-ui pokaz bloki-html-tailwind-4/pricing/pricing-trzy-plany > blok.html     # kod z nagłówkiem
bloki-ui kopiuj bloki-html-tailwind-4/pricing/pricing-trzy-plany ./sekcje       # plik do projektu
bloki-ui kategorie --framework html                      # kategorie z liczbą bloków
```

Wynik `szukaj` ma kolumny: id, framework, nazwa, ścieżka (oraz kolumnę metadanych). Brak wyników daje
kod 1: spróbuj nazwy angielskiej albo frazy (`bento`, `testimonial`). Bloki Tailwind wymagają
Tailwinda w projekcie — zbuduj CSS `tailwindcss` (skanuje skopiowane pliki). Bloki HTML
z części bibliotek to pełne dokumenty z `lang="en"`: bierz samą sekcję.

**Sprawdzone na serwerze** (10.10.2026, po wycofaniu przestarzałych bibliotek: `szukaj cennik --framework html`
zwraca 5 pozycji; porównanie trzech wariantów w pętli: `petla-wariantow.md`).

## `danaco-web-katalog`

```bash
danaco-web-katalog statystyki                                  # Kit: 261 sekcji, 51 motywów; kolekcja: 15 527 bloków
danaco-web-katalog szukaj cennik --json --limit 5               # tylko Kit; --kolekcja dodaje bloki zewnętrzne
danaco-web-katalog szukaj formularz --kategoria contact --tryb dark --urzadzenie phone --json
danaco-web-katalog pokaz pricing/billing-toggle --json          # pliki, schemat, przyklad_props, zrzuty
danaco-web-katalog motywy --limit 0                             # 51 motywów z opisami, np. law-classic, agri-farm, artist-portfolio
```

Wynik `--json` zawiera `id`, `opis`, `warianty`, ścieżki plików komponentu (`Section.astro`, `schema.ts`,
`example.json`) i **ścieżki PNG zrzutów** (motyw, tryb, urządzenie, wariant) — obejrzyj je narzędziem
Read. Przykład: `pricing/billing-toggle` w motywie `law-classic` (jasny, komputer) to cennik z
szeryfowym nagłówkiem, przełącznikiem okresu bez JavaScriptu, kartą polecaną w granatowym obrysie i
spójną drabiną odstępów. Dla projektu na Kicie (Astro + Tailwind 4) sekcje korzystają z tokenów motywu
(nie z wartości w klasach) i mają przykładowe dane po polsku; **Kit jest tylko do odczytu** —
kopiuj do projektu. Złożenie całej witryny: `scripts/zloz-witryne.sh` w paczce `danaco-web-katalog`.

## `motyw-shadcn`

```bash
motyw-shadcn --lista | head                                           # 42 presety tweakcn
motyw-shadcn modern-minimal --glowny '#895737' --promien 0.75rem -o app/globals.css
motyw-shadcn modern-minimal --glowny '#c08552' --format hex -o motyw.css   # kontrola kontrastu skryptem programu
```

`--glowny` zmienia `--primary`, `--ring`, `--sidebar-primary`, ale **nie** zmienia
`--primary-foreground`: biały tekst na jasnym kolorze marki daje 3,13:1 (porażka). Zawsze zmierz
(`apca-kontrast`, `kontrast-motywu.py` w paczce `motyw-shadcn`) i popraw przez plik JSON. `-o`
nadpisuje cały `globals.css`. Wzorzec zmiennych w `@theme inline` jest taki sam jak w tej paczce
(`tokeny-theme.md`): role (`--background`, `--primary`) przełączane klasą `.dark`.

## `dembrandt` i `designlang`

Gdy punktem wyjścia jest istniejąca strona (klienta, wzorcowa, własna wcześniejsza):

```bash
timeout 150 dembrandt https://adres --json-only --no-sandbox > tokeny.json 2> log.txt   # kolory z rolami, typografia, odstępy
timeout 150 dembrandt https://adres --tailwind --no-sandbox                              # szkic motywu Tailwind v4 (output/<domena>/theme.css)
env -u DISPLAY designlang https://adres -o audyt --no-history --quiet                    # 35 plików: DTCG, tailwind-v4, shadcn, DESIGN.md
```

Sprawdzone na wzorcu Nexus Home (serwowanym lokalnie na wolnym porcie): `dembrandt` odczytał
tokeny po nazwach z `@theme` strony (`--color-atrament`, `--color-atrament-przygaszony`), role kolorów
(`accent`, `onColor`, `hover`), skalę typografii (np. `display` Newsreader 80 px/1,02/−2,24 px,
`heading-2` 48 px/1,08) i pewność kolorów. Wynik traktuj jako **szkic**: stan `:hover` i część odstępów
nie jest wykrywana (ostrzega o tym `designlang`), kontrast przelicz własnym pomiarem. Pułapki
programów: lokalna strona na wolnym porcie (nie na stałym 8899), `--json-only` ze stdout do pliku
i stderr osobno, `timeout`, `--no-sandbox`. Szczegóły: paczki `dembrandt` i `designlang`.

Zastosowania w pracy z Tailwind:

| Cel | Droga |
|---|---|
| projekt „w stylu” strony wzorcowej | `dembrandt --tailwind` → `@theme` → własna koncepcja (nie kopia) |
| audyt spójności strony klienta | `designlang URL` + pomiar paczki (`zrzuty-i-pomiar.mjs`) |
| kontrola dryfu wyglądu po zmianach | `dembrandt URL --compare baza.json` (kod 1 przy zmianie) |
| porównanie z konkurencją | tabela: kolor główny, liczba kolorów, skala pisma, kontrast |

## Jak adaptować gotowiec

Lista kontrolna po skopiowaniu:

- [ ] **Tokeny**: kolory, kroje, promienie z `@theme` projektu (wartości `#hex`, `rounded-xl` z bloku
      zamień na role). Skrypt `szkielet-projektu.sh` daje bazę.
- [ ] **Koncepcja**: czy blok pasuje do karty (przekaz, gęstość, ton)? Jeśli gradient, glassmorphism albo
      kolor akcentu bloku sprzecza z kartą, usuń je.
- [ ] **Treść**: po polsku, konkretna, z liczbami; ceny w złotych (`18&nbsp;000&nbsp;zł`), spacje twarde,
      cudzysłowy „…”; `lang="pl"`.
- [ ] **Semantyka**: jeden `h1` na stronę (blok zwykle ma `h2`), nazwy dostępne przycisków i linków,
      etykiety pól, `alt` obrazów.
- [ ] **Stany**: hover, `focus-visible`, disabled, błąd, ładowanie, pusty (`stany-komponentow.md`).
- [ ] **Zewnętrzne zależności**: skrypty CDN, fonty z sieci, obrazy z hostów zewnętrznych usuń lub
      zastąp lokalnymi.
- [ ] **Pomiar** (`petla-wariantow.md`): 0 błędów przed oddaniem.
- [ ] **Ślad źródła**: zapisz w notatce zadania, z którego bloku powstała sekcja (id i biblioteka).

## Pułapki

| Pułapka | Objaw | Co robić |
|---|---|---|
| patchwork z kilku bibliotek | trzy różne promienie, cztery odcienie niebieskiego | wszystko na tokeny projektu |
| blok bez Tailwinda w projekcie | surowy tekst bez stylu | zbuduj CSS (`tailwindcss -i … -o …`) |
| `szukaj` w Kicie bez `--kolekcja` | pusty wynik, choć blok istnieje | dodaj `--kolekcja` lub `--rodzaj blok` |
| listy ucięte do 20 pozycji | brak motywu na liście | `--limit 0` |
| blok „angielski” | `lang="en"`, teksty EN, waluta $ | przepisz treść i `lang` |
| gotowiec wygląda dobrze tylko na zrzucie | brak stanów, słaby kontrast | pętla wariantów i pomiar |
| kopiowanie bez zrozumienia układu | psuje się przy innej treści | testuj z prawdziwą, dłuższą treścią |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `references/gotowce.md`
