---
skill: danaco-web-catalog
danaco-id: danaco-id-0099
program: danaco-web-catalog
plik: references/selection-for-concept.md
temat: "Dobór presetu, motywu i sekcji do karty koncepcji: macierz branża–preset–motyw, archetypy strony głównej z sekcji Kitu, rubryka oceny, porównanie motywów"
---

# Dobór presetu, motywu i sekcji do koncepcji

Kiedy czytać ten plik: po wypełnieniu karty koncepcji, przed `zloz-witryne.sh` i przed ułożeniem strony głównej. Model wybiera
preset po nazwie branży i motyw z pierwszej pozycji listy. Kit ma 51 motywów, a każdy preset poleca ich 8–9; pozostałe są
równie dobre, gdy pasują do idei, i to one dają stronie inny charakter niż pierwsza strona wyników konkurencji.

## Macierz: charakter marki do presetu i motywu

Preset daje mapę strony i treść przykładową (strukturę, kolekcje, typy podstron), motyw daje wygląd. Są niezależne: preset
`restaurant` z motywem `craft-workshop` jest poprawną kombinacją.

| Marka | Preset (struktura) | Motyw podstawowy z `recommendedThemes` | Motywy spoza listy presetu, które mogą lepiej nieść ideę |
|---|---|---|---|
| piekarnia, kawiarnia, bistro rzemieślnicze | `restaurant` | `warm-lifestyle` | `warm-earth` (glina, len, Lora), `craft-workshop` (len, miedź, Literata), `neo-retro` (musztarda, druk), `gastro-bistro` (ciemna zieleń, terakota, Playfair) |
| pracownia, stolarnia, ceramika | `ecommerce-showcase` albo `agency` | `warm-lifestyle` | `craft-workshop`, `artist-portfolio`, `warm-earth` |
| kancelaria, notariusz | `law-firm` | `law-classic` | `law-notarial` (zieleń butelkowa, Literata), `patent-office` (burgund, Source Serif) |
| przychodnia, gabinet | `medical` | `law-modern` | `medical-calm` (błękit, mięta), `foundation-care` (ciepła zieleń) |
| produkt SaaS | `saas` | `saas-bright` | `premium-dark`, `tech-cloud` (indygo, cyjan, Space Grotesk), `startup-launch` |
| agencja, studio | `agency` | `creative-bold` | `creative-studio` (turkus, koral), `brutalist`, `swiss-grid`, `neon` |
| szkoła, kursy | `education` | `saas-bright` | `education-campus` (butelkowa zieleń, ochra), `kids-play`, `pastel` |
| urząd, instytucja | `institution` | `institution` | `public-office`, `high-contrast` (cel AAA) |
| deweloper, nieruchomości | `real-estate` | `premium-dark` | `realestate-lux` (piaskowy kamień, mosiądz) |
| ekspert, trener, twórca | `personal-brand` | `editorial` | `editorial-serif`, `minimal-swiss`, `photo-gallery` |
| firma usługowa lokalna | `local-services` | `warm-lifestyle` | `construction-site`, `industry-steel`, `logistics-route`, `agri-farm` |
| portal wiedzy, wydawca | `legal-portal` | `editorial` | `editorial-serif`, `patent-office` |

Pełna lista presetów: `danaco-web-catalog presety --limit 0`; motywów: `motywy --limit 0` (51). Opis charakteru motywu jest w jego
`meta.json` (`character`, `inspiration`, `fontRoles`).

## Jak wybrać motyw

1. Wypisz 3 motywy: pierwszy z `recommendedThemes`, drugi z tabeli wyżej (spoza listy), trzeci kontrastowy wobec idei.
2. Złóż jedną stronę dla każdego (tylko zmiana `site.theme`, bo motyw nie wpływa na strukturę) i zmierz każdą
   `kontrola-witryny.cjs`. Trzy zrzuty obok siebie (`scripts/arkusz-kandydatow.py` albo `magick … +append`) oglądasz jednym
   spojrzeniem.
3. Oceń test mrużenia: czy po zmrużeniu oczu widać jeden punkt ciężkości i jeden akcent?
4. Wybrany motyw kopiujesz do projektu i dopiero w kopii zmieniasz kolor marki (blok `@danaco:marka`).

Motyw ciemny z założenia (`defaultMode: dark`: `premium-dark`, `neon`, `gaming-arena`, `fashion-runway`, `mono`, `photo-gallery`,
`podcast-studio`, `sport-club`, `auto-motors`, `tech-cloud`, `glass`) wybieraj, gdy treścią są zdjęcia, produkt na ekranie albo
nocny charakter marki; dla marki rzemieślniczej, medycznej i urzędowej jasny jest bezpieczniejszy.

## Archetypy strony głównej z sekcji Kitu

Strona główna składa się z 4–6 sekcji, a każda odpowiada na jedno pytanie odwiedzającego. Archetyp strony wynika z pola „Dowód”
karty koncepcji.

| Dowód marki | Hero | Środek | Zamknięcie |
|---|---|---|---|
| proces, czas, rzemiosło | `hero/typographic` (editorial) | `features/numbered-list`, `features/steps` albo `features/timeline` | `cta/two-buttons` |
| liczby i wyniki | `hero/stats` | `features/stats-counters`, `social-proof/ratings` | `cta/card` |
| produkt na ekranie | `hero/split` (wymaga `image` z `alt`) albo `hero/benefits` | `features/sticky-scroll`, `features/tabs`, `features/bento` | `cta/gradient` albo `pricing/tiers` |
| zdjęcia miejsca lub dzieł | `hero/fullscreen-image` | `features/image-cards`, `features/alternating` | `cta/banner` |
| wiedza eksperta | `hero/law-firm` (portrait) albo `hero/typographic` (left) | `features/practice-areas`, `faq/*` | `cta/consultation` |
| lokalna usługa | `hero/search` albo `hero/with-form` | `features/pricing-from`, `location/*` | `cta/phone` |

Zasady składania: jedno `h1` (`headingLevel: 1` tylko w hero), naprzemienne tło sekcji (pole `tone`: `default`, `muted`, `inverse`, `accent`; `inverse` najwyżej raz), jedno główne CTA
powtórzone z tą samą etykietą, zero sekcji bez treści klienta (sekcja z przykładowymi liczbami wymyślonymi przez model jest
gorsza niż brak sekcji). Przykładowe `props` każdej sekcji: `danaco-web-catalog pokaz ID --json`, pole `przyklad_props`.

## Rubryka oceny kandydata (0–2 punkty, próg 7 z 10)

| Kryterium | 0 | 1 | 2 |
|---|---|---|---|
| niesie rdzeń | nie wynika z karty | pasuje, ale równie dobrze do innej marki | test zamiany nazwy wykazuje różnicę |
| skala i hierarchia | trzy równorzędne punkty | jeden punkt, ale mały (poniżej 6 × treść na 1280 px) | jeden punkt ≥ 7 × treść na 1280 px |
| gotowość treści | wymaga zdjęć i liczb, których klient nie ma | wymaga uzupełnienia | działa z tym, co klient dał |
| koszt przeróbki | zmiana struktury sekcji | tokeny i treść | tylko treść |
| dostępność i ruch | wymaga skryptów, brak wariantu bez ruchu | skrypt z `prefers-reduced-motion` | działa bez JavaScriptu (kontrakt Kitu) |

Kandydat poniżej 7 punktów odpada, nawet jeśli wygląda efektownie na miniaturze.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-web-catalog` · danaco-id-0099 · plik `references/selection-for-concept.md`
