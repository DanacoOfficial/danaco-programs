---
name: zasoby-stron-www
description: Mapa gotowych zasobów do stron, platform internetowych i aplikacji na serwerze Danaco – ilustracje, wzory i tła (generator tlo-svg), awatary (awatar), flagi, mapy Polski (województwa, powiaty, gminy z kodami TERYT) i świata, bloki UI (bloki-ui – 19 727 sekcji i komponentów), szablony e-mail (email-szablon, MJML), ramki urządzeń – wraz z doborem do typu strony, licencjami i atrybucją, przepisami i typowymi błędami. Sięgaj po ten skill zawsze, gdy budujesz albo poprawiasz stronę WWW, landing, sklep, SaaS, blog lub serwis instytucji i pada „ilustracja do hero”, „tło sekcji”, „fala między sekcjami”, „blob”, „mesh gradient”, „awatary użytkowników”, „flagi w przełączniku języka”, „mapa województw z danymi”, „mapa świata”, „sekcja cennika”, „gotowy blok FAQ/stopki/formularza”, „szablon newslettera”, „mail transakcyjny”, „reset hasła e-mail”, „mockup strony na laptopie”, „pusty stan”, „strona 404”, a także gdy trzeba sprawdzić, czy zasób wolno użyć komercyjnie i jak podpisać autora.
---

# Zasoby stron WWW – mapa, dobór, licencje, przepisy

Ten skill mówi, **co już leży na serwerze**, **czym to wyciągnąć** i **na jakich warunkach wolno to opublikować**.
Zasada nadrzędna: zanim narysujesz ilustrację, napiszesz sekcję cennika albo szablon maila od zera – sprawdź
tę mapę. Zanim cokolwiek opublikujesz – sprawdź kolumnę licencji i obowiązek podpisu.

Stan: 2026-09-29. Wszystkie ścieżki są bezwzględne i sprawdzone. Każda kolekcja ma `manifest.json`
(źródło, wersja lub commit, licencja, uznanie autorstwa, liczba plików, rozmiar, data, sekcja `pominiete`)
i `README.md`. Zbiorczy opis: `/danaco-nexus/danaco-programs/zasoby/web/README-zasoby-www.md`.

## 1. Mapa zasobów (stare i nowe)

### 1.1 Nowe kolekcje w `/danaco-nexus/danaco-programs/zasoby/web`

| Kolekcja | Co zawiera | Narzędzie |
|---|---|---|
| `ilustracje/ira-design` | IRA Design (MIT): 30 gotowych scen `svg/Examples`, 22 tła-plamy `svg/Backgrounds`, postacie i obiekty w wersji gradientowej `svg/Gradient/{Characters,Objects}` i konturowej `svg/Outline/{Characters,Objects}`; podgląd `podglad-przyklady.jpg` | – |
| `wzory/tlo-svg` | generator tła: fale, warstwy, szczyty, blob, bloby, siatka gradientowa, rozmyty gradient (CC0) | `tlo-svg` |
| `wzory/galeria-tla` | 32 gotowe tła SVG (CC0), `indeks.tsv` z poleceniem, którym powstało każde | – |
| `wzory/webgradients`, `wzory/coolhue` | 180 gradientów WebGradients (JSON + klasy CSS) i 60 gradientów CoolHue (JSON, CSS `.coolhue-N`, Photoshop .grd), MIT | palety `tlo-svg` |
| `awatary/generator` | generator awatarów: DiceBear 9.4.3 (31 stylów), Boring Avatars (6), Multiavatar | `awatar` |
| `flagi/flag-icons` | flag-icons 7.5.0 (MIT): `flags/4x3/*.svg`, `flags/1x1/*.svg`, `css/flag-icons.min.css`, `country.json` | – |
| `flagi/region-flags` | 326 flag w **oryginalnych proporcjach** (domena publiczna): `PL.svg`, `CH.svg`, `US-CA.svg`, `GB-SCT.svg`, `CA-QC.svg`; źródła `zrodla-commons.tsv` | – |
| `flagi/wojewodztwa` | 16 flag województw (domena publiczna): `02-dolnoslaskie.svg` … `32-zachodniopomorskie.svg`, `indeks.json` | – |
| `mapy/polska` | PRG GUGiK (stan 2026-09-17): kraj, 16 województw, 380 powiatów, 2479 gmin – `svg/`, `geojson/`, `topojson/`, `dane/*.csv`, przykład kartogramu | – |
| `mapy/swiat` | Natural Earth (world-atlas 2.0.2): `topojson/countries-{110m,50m,10m}.json`, `geojson/kraje-*.geojson` (ISO + nazwy PL), `svg/swiat-*.svg`, `svg/europa-*.svg` | – |
| `mapy/svg-maps` | 45 map krajów z podziałem na regiony (CC BY 4.0 lub Unlicense – `indeks.json`) | – |
| `mapy/svg-maps-sa` | Australia, Kanada (Lambert), Michigan – **CC BY-SA** (`"komercyjnie": "warunkowo"`; podpis w `indeks.json`, zmieniona mapa na tej samej licencji) | – |
| `bloki-ui` | `indeks.tsv` 19 727 bloków z 56 bibliotek, `chakra-ui/` (1438 przykładów, MIT), `originui-mit/` (640 komponentów Origin UI w wersji MIT) | `bloki-ui` |
| `szablony-email` | 288 szablonów: `mjml-danaco/` (10 własnych po polsku), `colorlib/` (28 MJML+HTML), `postmark/`, `cerberus/`, `foundation-emails/`, `react-email/`, `leemunroe/`, `mailgun/`, `sendwithus/`, `konsav/`, `mailchimp-blueprints/` (44 HTML, **CC BY-SA 3.0**); z `--niekomercyjne` także 47 z `tylko-niekomercyjnie` | `email-szablon` |
| `mockupy-urzadzen/ramki-svg` | 10 ramek SVG bez znaków towarowych (przeglądarka, okno, telefon, tablet, laptop, monitor) + `wstaw.mjs` | `node wstaw.mjs` |

### 1.2 Wcześniejsze zasoby, z których ten skill korzysta

| Potrzeba | Gdzie | Uwagi |
|---|---|---|
| Ilustracje ogólne (hero, usługi) | `/danaco-nexus/danaco-programs/zasoby/grafika/ilustracje/undraw/svg` (1412 SVG) | kolor akcentu zapisany jako `{{ $color }}` – patrz 6. Typowe błędy |
| Postacie składane | `grafika/ilustracje/{open-peeps,humaaans,css-peeps}` | oficjalnie CC0 |
| Styl odręczny | `grafika/ilustracje/open-doodles` (`svg/`, `svg-na-ciemnym/`), `mega-doodles` (CC BY-SA 4.0!) | |
| Kolorowe przedmioty | `grafika/ilustracje/illlustrations` (MIT), `lukasz-adam` (CC0), `transhumans` (CC0 PNG) | |
| Puste stany, błędy | `grafika/ilustracje/gitlab-illustrations` (MIT, 249 SVG, np. `empty-*`, `error-*`), `flowbite-illustrations` | logotyp GitLab w części plików to znak towarowy |
| Piktogramy | `grafika/ilustracje/carbon-pictograms` (Apache-2.0) | korporacyjne, liniowe |
| Kształty z gradientem | `grafika/ilustracje/coolshapes` (MIT) | akcenty w hero |
| 3D | `grafika/ilustracje/icons8-3d-kit` (wymaga linku do icons8.com!), `web/ikony/3dicons` (CC0) | |
| Awatary gotowe | `grafika/ilustracje/{dicebear,boring-avatars,bigheads,notion-avatar}` | galerie 24 SVG na styl |
| Wzory powtarzalne | `grafika/wzory/hero-patterns/svg` (CC BY 4.0 – podpis!), `pattern-monster/svg` (MIT), `css-pattern/wzory-css`, `pattern-css` | |
| Tła animowane | `grafika/wzory/tla-animowane/{vanta,tsparticles,tsparticles-slim,granim}` | tylko jako wyspy `client:visible` |
| Gradienty i palety | `grafika/gradienty/{uigradients,hypercolor,open-color,nice-color-palettes,tailwind-colors}` | |
| Ziarno, szum | `grafika/tekstury/szum-svg` (`uzycie.css`) | |
| Makiety urządzeń | `grafika/mockupy/{devices-css-picturepan,devices-css-marvel,html5-device-mockups,pommeplate}`, `web/mockupy-urzadzen/android-device-art` (67 urządzeń Pixel/Nexus/Wear/TV, Apache-2.0) | kształty urządzeń Apple i Google |
| Ikony | `web/ikony` – polecenie `danaco-ikona szukaj <fraza>` (Iconify, 238 zestawów, w tym `flag`, `circle-flags`, `flagpack`) | |
| Bloki i szablony | `web/kolekcja/bloki` (54 biblioteki), `web/kolekcja/szablony` (1032 szablony, `INDEKS.md`), `web/kit` (Danaco Web Kit, Astro) | |
| Biblioteki npm | `/danaco-nexus/danaco-programs/zasoby/web-biblioteki` (pnpm, offline): mjml, react-email, @dicebear/core 10, boring-avatars, maplibre-gl, leaflet, d3, shadcn, flowbite, daisyui | `pnpm add … --prefer-offline` |
| Kroje, logotypy, zdjęcia | osobne kolekcje (`zasoby/kroje`, `zasoby/logotypy`, `zasoby/zdjecia`; polecenia `kroje-szukaj`, `logo-marki`, `zdjecia-szukaj` po wdrożeniu pakietu) | inny zakres |

## 2. Polecenia

### 2.1 `tlo-svg` – tła w stylu Haikei, offline

```
tlo-svg <rodzaj> [opcje] [-o plik.svg|plik.png]
tlo-svg palety [fraza] [--zrodlo webgradients|uigradients|coolhue|nice] [--limit 30]
```

Rodzaje: `fale` (jedna fala przy krawędzi – przekładka, stopka), `warstwy` (kilka fal w odcieniach palety – hero),
`szczyty` (ostre wierzchołki), `blob` (jeden kształt, przezroczyste tło – plama za ilustracją), `bloby`
(scena kilku blobów), `siatka` (mesh gradient z miękkich plam radialnych), `rozmyte` (rozmyte koła – aurora).

Opcje wspólne: `--szer 1600 --wys 900`, `--kolory "#tło,#k1,#k2"` (pierwszy kolor = tło, jeśli nie ma `--tlo`),
`--paleta zrodlo:nazwa` (np. `webgradients:"Night Fade"`, `webgradients:001`, `uigradients:Kyoto`, `coolhue:12`,
`nice:37`), `--tlo "#fff"|brak`, `--ziarno tekst` (ten sam tekst = ten sam obraz), `--szum 0.06` (ziarno
0–0.3), `--proporcje rozciagnij|zachowaj`, `--png-szer 2560`, `--css` (reguła CSS z obrazem w data-URI).
Rodzajowe: fale/warstwy/szczyty `--pozycja dol|gora --wysokosc --amplituda --punkty --warstwy`;
blob `--punkty --losowosc --rozmiar`; bloby `--liczba --rozmycie`; siatka `--plamy`; rozmyte `--plamy --rozmycie`.

```
tlo-svg warstwy --paleta "webgradients:Night Fade" --tlo "#1e1b4b" -o public/tla/hero.svg
tlo-svg fale --kolory "#ffffff,#4f46e5" --wys 200 -o public/tla/przekladka.svg
tlo-svg siatka --kolory "#0b1020,#7c3aed,#06b6d4,#f472b6" --szum 0.07 -o og.png --png-szer 1200 --wys 630 --szer 1200
tlo-svg blob --kolory "#6366f1,#ec4899" --szer 800 --wys 800 --ziarno marka -o public/blob.svg
tlo-svg palety ocean
```

Fale i warstwy mają domyślnie `preserveAspectRatio="none"` – rozciągają się na szerokość sekcji przy stałej
wysokości. Pozostałe rodzaje mają `xMidYMid slice` (jak `background-size: cover`). Filtry (`--szum`,
`--rozmycie`) kosztują w przeglądarce – na dużych ekranach wyrenderuj PNG/WebP (`-o tlo.png`, potem `cwebp`).
Gotowe warianty: `/danaco-nexus/danaco-programs/zasoby/web/wzory/galeria-tla` (+ `indeks.tsv` z poleceniem każdego pliku).

### 2.2 `awatar` – awatary z tekstu

```
awatar <styl> <ziarno> [-o plik.svg|plik.png] [--rozmiar 128] [--tlo "#hex"|brak] [--promien 0-50]
       [--kolory "#a,#b,#c,#d,#e"] [--opcje '{"flip":true}']
awatar style [--licencja cc0|cc-by|mit|wlasna] [--json]
awatar licencja <styl>
awatar galeria <styl> <katalog> [--ziarna "Ada,Jan"] [--liczba 12] [--png]
```

Ziarnem jest dowolny tekst – identyfikator użytkownika, skrót e-maila, imię. Ten sam styl i ziarno dają zawsze
ten sam obraz (awatar nie „skacze” między odsłonami). Style i licencje (`awatar style`):

| Licencja | Style | Podpis |
|---|---|---|
| CC0 1.0 | glass, identicon, initials, lorelei(-neutral), notionists(-neutral), open-peeps, pixel-art(-neutral), rings, shapes, thumbs | nie |
| CC BY 4.0 | adventurer(-neutral), big-ears(-neutral), big-smile, croodles(-neutral), dylan, fun-emoji, micah, miniavs, personas, toon-head | **wymagany** – `awatar licencja <styl>` daje gotowy tekst |
| „Free for personal and commercial use” (Pablo Stanley) | avataaars(-neutral), bottts(-neutral) | nie, zalecany |
| MIT | icons (Bootstrap Icons), boring-marble, boring-beam, boring-pixel, boring-sunset, boring-ring, boring-bauhaus | nie (zachowaj licencję w kodzie) |
| Multiavatar License v1.0 | multiavatar | mile widziany „Avatars by Multiavatar.com”; nie wolno przepakować zestawu ani zrobić z niego konkurencyjnego generatora |

`awatar` używa DiceBear **9.4.3** z `/danaco-nexus/danaco-programs/zasoby/grafika/ilustracje/dicebear/node_modules`.
Półka npm ma DiceBear **10** (`@dicebear/core` 10.7 + `@dicebear/styles` 10.6, API `new Avatar(definicja, {seed})`),
który może rysować inaczej dla tego samego ziarna – w jednym projekcie trzymaj się jednej wersji.

### 2.3 `bloki-ui` – gotowe sekcje i komponenty

```
bloki-ui szukaj <kategoria|fraza> [--framework html|react|vue|svelte|astro|solid|qwik] [--biblioteka hyperui]
                [--licencja permisywna] [--ciemny] [--limit 40] [--sciezki]
bloki-ui kategorie [--framework react]
bloki-ui biblioteki
bloki-ui pokaz <id>          # kod bloku na stdout
bloki-ui kopiuj <id> <katalog>
bloki-ui indeksuj            # po dodaniu biblioteki do kolekcji
```

Kategorie (po polsku; przyjmuje też angielskie nazwy – pricing, footer, navbar, login, testimonials, features,
team, gallery, product, cart, contact): `hero, cennik, faq, stopka, nawigacja, formularz, logowanie, dashboard,
karta-produktu, koszyk, blog, kontakt, opinie, cta, funkcje, zespol, galeria, 404, statystyki, newsletter,
logotypy, o-firmie, wykres, tabela, kalendarz, okno-modalne, powiadomienie, baner, pusty-stan, tlo-efekty,
tekst-animowany, przycisk, karta, zakladki, akordeon, awatar, odznaka, postep-ladowanie, kroki-os-czasu,
karuzela, menu-rozwijane, mockup, typografia, czat-ai, uklad-strony, inne`. Gdy fraza nie jest kategorią,
szuka w id, nazwie i kategorii źródłowej (np. `bloki-ui szukaj bento`).

Wyniki są posortowane: najpierw licencje permisywne, potem biblioteki o neutralnym, dojrzałym stylu
(shadcn v4, Tailark, Launch UI, HyperUI, Flowbite, Meraki UI, Tailblocks, Preline, daisyUI, Mantine UI…),
na końcu niszowe (8-bit, neobrutalizm, efekty). Kolumny `indeks.tsv`: `biblioteka, kategoria, framework,
sciezka, licencja, licencja_rodzaj, id, kategoria_zrodlowa, nazwa, ciemny`. Rodzaje licencji: `permisywna`
(MIT, Apache, BSD), `copyleft` (kolekcja/bloki/originui – AGPL-3.0; bierz `originui-mit`), `ograniczona`
(animate-ui, react-bits – MIT + Commons Clause: nie wolno sprzedawać samego kodu), `wlasna` (Aceternity, Float UI
– wolno w produkcie końcowym, nie wolno rozpowszechniać źródeł jako zestawu), `mieszana` (Preline – MIT kodu
+ Preline Fair Use License szablonów).

Framework: `HTML+Tailwind` (HyperUI, Flowbite, Meraki UI, daisyUI – wymaga wtyczki daisyUI, Preline – wymaga
preline.js, Pines – Alpine.js, Tailblocks – Tailwind 3), `React` (shadcn/ui, Magic UI, Tailark, Mantine UI –
wymaga @mantine/core, Chakra – @chakra-ui/react, Park UI – Ark UI + Panda CSS), `Vue` (Nuxt UI, shadcn-vue,
Inspira UI, UI Thing), `Svelte`, `Astro`, `Solid`, `Qwik`.

### 2.4 `email-szablon` – szablony i kompilacja MJML

```
email-szablon lista [--zrodlo danaco|colorlib|postmark|cerberus|foundation|react-email|mailgun|sendwithus|konsav|leemunroe]
                    [--rodzaj newsletter|powitanie|reset-hasla|aktywacja|zamowienie|wysylka|faktura|koszyk|promocja|wydarzenie|powiadomienie|ankieta|subskrypcja|ogolny]
                    [--format mjml|html|inky|tsx]
email-szablon szukaj <fraza>
email-szablon rodzaje
email-szablon pokaz <id> [--tresc]
email-szablon kopiuj <id> <katalog>
email-szablon kompiluj <plik.mjml> [-o plik.html] [--dane dane.json] [--tekst] [--minifikuj]
email-szablon sprawdz <plik.mjml>
email-szablon podglad <plik.mjml|plik.html|id> -o podglad.png [--szer 640] [--dane dane.json]
```

MJML 5.4.1 pochodzi z półki npm (`web-biblioteki/inne/node_modules/mjml`, można nadpisać zmienną
`MJML_SCIEZKA`). `--dane` podstawia przed kompilacją `{{zmienne}}`, `{{{html}}}` (bez zamiany znaków) i sekcje
`{{#lista}}…{{/lista}}`, `{{^pusta}}…{{/pusta}}` – do podglądu i testów; w produkcji podstawia je system wysyłki
(Postmark, Mailgun, SendGrid, Handlebars, Liquid), więc kompiluj bez `--dane`. `--tekst` dopisuje wersję
tekstową `.txt` (część `text/plain` wiadomości). Po kompilacji polecenie ostrzega, gdy HTML przekracza 102 KB
(Gmail obcina dłuższe wiadomości).

Formaty: `mjml` (danaco, colorlib – `src/N.mjml` + gotowy `N/index.html`), `html (Mustachio)` (Postmark –
wersje z wpisanym CSS w `templates-inlined`, tekstowe `content.txt`), `inky` (Foundation – źródła
`templates/`, gotowe `skompilowane/`), `tsx` (React Email – wymaga projektu z `react-email`/`@react-email/components`),
`html` (Cerberus, Mailgun, Sendwithus, Konsav, Lee Munroe).

### 2.5 Ramki urządzeń – `wstaw.mjs`

```
node /danaco-nexus/danaco-programs/zasoby/web/mockupy-urzadzen/ramki-svg/wstaw.mjs <ramka> <zrzut.png> -o wynik.png [--szer 1600] [--dopasuj gora|srodek]
```

Ramki: `przegladarka-jasna`, `przegladarka-ciemna`, `okno-jasna`, `okno-ciemna`, `telefon-ciemny`,
`telefon-jasny`, `tablet-pionowy`, `tablet-poziomy`, `laptop`, `monitor`. Zrzut ekranu zrób `shot-scraper
https://strona -o zrzut.png --width 1440 --height 900` (telefon: `--width 390 --height 844`). Ramka ma
`<rect id="ekran">` – można też ręcznie wstawić `<image>` w to miejsce albo użyć ramki CSS z devices.css.

## 3. Dobór do typu strony

| | Landing (usługa, produkt, kampania) | Sklep | SaaS / aplikacja | Blog / media | Instytucja, samorząd, fundacja |
|---|---|---|---|---|---|
| Ilustracje | IRA Design sceny, unDraw w kolorze marki, Coolshapes jako akcent | zdjęcia produktów (nie ilustracje), Transhumans/Open Peeps w banerach | unDraw, GitLab (puste stany), IRA Outline, 3dicons | Open Doodles, Mega Doodles (CC BY-SA!), illlustrations | Carbon pictograms, Humaaans (spokojne), własne zdjęcia |
| Tło sekcji | `tlo-svg warstwy` / `siatka` z ziarnem, przekładki `fale` | spokojne: płaski kolor + `przekladka-fala-*` | `siatka-saas-ciemna`, `rozmyte-fiolet`, Hero Patterns z niskim kryciem | czyste tło, najwyżej `blob` za okładką | płaskie tło, delikatny wzór `pattern-monster` 3–5% krycia |
| Awatary | opinie: `notionists`, `lorelei` (CC0) | recenzje: `initials` (CC0, czytelne) | konta: `initials` albo `boring-beam`; zespół: `notionists` | autorzy: prawdziwe zdjęcia; komentarze: `thumbs`, `identicon` | unikaj stylów żartobliwych; `initials` |
| Bloki | `bloki-ui szukaj hero|funkcje|opinie|cennik|faq|cta --framework html` (HyperUI, Tailark, Flowbite) | `karta-produktu`, `koszyk`, `galeria`, `stopka` (HyperUI marketing-product-cards, marketing-carts), Preline e-commerce | `dashboard`, `logowanie`, `cennik`, `tabela`, `wykres` (shadcn v4, Tremor, Origin UI MIT) | `blog`, `newsletter`, `typografia` | `nawigacja` (mega menu), `stopka`, `kontakt`, `kroki-os-czasu`, WCAG – Flowbite/HyperUI |
| E-mail | `danaco/newsletter`, `danaco/potwierdzenie-zapisu`, Colorlib 25/26 | `danaco/potwierdzenie-zamowienia`, `wysylka`, `porzucony-koszyk`, `faktura` | `danaco/powitanie`, `reset-hasla`, `powiadomienie`, Postmark (trial-expiring, invoice) | `danaco/newsletter`, Colorlib 24 „Brief”, 28 „Pulse” | `danaco/newsletter`, `zaproszenie-wydarzenie` |
| Mapy / flagi | mapa zasięgu `mapy/polska` | wybór kraju dostawy: flag-icons + `country.json` | mapa klientów `mapy/swiat` | mapa z danymi (kartogram) | mapa województw/powiatów z TERYT, flagi województw |
| Mockupy | `laptop`, `telefon-ciemny` z `wstaw.mjs` | – | `przegladarka-ciemna`, `monitor` | – | – |

Reguły doboru: jeden styl ilustracji na witrynę (nie mieszaj unDraw z IRA i doodlami); kolor akcentu ilustracji
= kolor marki; na ciemnym motywie bierz warianty „na ciemnym” (Open Doodles) albo przekoloruj kreskę; tła mocne
(siatka, rozmyte) tylko w hero i CTA, reszta sekcji spokojna.

## 4. Licencje i uznanie autorstwa

Wszystko w nowych kolekcjach dopuszcza użycie komercyjne. Wyjątki od 29.09.2026 (decyzja właściciela: projekt niekomercyjny co najmniej rok): pozycje CC BY-SA z `"komercyjnie": "warunkowo"` w manifeście (`mapy/svg-maps-sa`, `szablony-email/mailchimp-blueprints`, `wzory/subtle-patterns`), a zasoby NC i bez licencji leżą osobno w `/danaco-nexus/danaco-programs/zasoby/tylko-niekomercyjnie` (skill `biblioteki-zasobow`, sekcja „Zasoby tylko niekomercyjne”; przed komercjalizacją `licencje-sprawdz` (zarchiwizowane 29.09.2026, przywrócenie przed komercjalizacją: bash /danaco-nexus/danaco-cache/konta/admin/archiwum/licencje-sprawdz-2026-09-29/PRZYWROC.sh)). Obowiązki:

| Zasób | Licencja | Co zrobić przy publikacji |
|---|---|---|
| tlo-svg, galeria-tla, ramki-svg, mjml-danaco, awatar (kod), indeks bloków | CC0 (własne) | nic |
| IRA Design, WebGradients, CoolHue, flag-icons, Cerberus, Colorlib, Postmark, Mailgun, Konsav, Foundation, React Email, Chakra, Origin UI MIT, Boring Avatars | MIT | podpis niewymagany; w repozytorium projektu zachowaj plik licencji, gdy kopiujesz kod |
| Sendwithus | Apache-2.0 | zachowaj LICENSE i NOTICE przy kodzie |
| Style DiceBear CC BY 4.0 | CC BY 4.0 | podpis w stopce/„O serwisie”/przy awatarach – `awatar licencja <styl>` |
| svg-maps (39 pakietów) | CC BY 4.0 | „Mapa: <autor>, svg-maps (github.com/VictorCazanave/svg-maps), CC BY 4.0” – tekst w `mapy/svg-maps/indeks.json` |
| Hero Patterns (grafika/wzory) | CC BY 4.0 (Steve Schoger) | „Hero Patterns by Steve Schoger (heropatterns.com), CC BY 4.0” |
| Twemoji (grafika/ilustracje) | CC BY 4.0 | „Twemoji, CC BY 4.0” |
| Mega Doodles (grafika/ilustracje) | CC BY-SA 4.0 | podpis + utwory zależne na tej samej licencji – do stron klientów raczej nie |
| svg-maps-sa, Mailchimp Email Blueprints, Subtle Patterns (web/wzory) | CC BY-SA 3.0/4.0 | podpis (gotowe teksty w manifest.json/indeks.json); zmieniony plik na tej samej licencji |
| Icons8 3D Kit (grafika/ilustracje) | licencja Icons8 | darmowo tylko z linkiem do icons8.com |
| region-flags, flagi województw | domena publiczna | nic; herbów nie używaj bez zgody samorządu |
| Mapy Polski (PRG) | dane bezpłatne do dowolnego wykorzystania | zalecane: „Granice: PRG, GUGiK (stan na 2026-09-17)” |
| Mapy świata (Natural Earth) | domena publiczna | nic (grzecznościowo „Made with Natural Earth”) |
| Multiavatar | licencja własna | patrz 2.2 |
| unDraw (grafika) | licencja unDraw | wolno w projektach komercyjnych bez podpisu; nie wolno rozpowszechniać ilustracji jako paczki ani budować z nich serwisu-konkurenta |
| Humaaans, Open Peeps, Open Doodles | CC0 (oficjalne strony) | nic (manifest grafiki podaje Humaaans jako CC BY 4.0 z lustra – podpis nie zaszkodzi) |

Wzór stopki z podpisami (jedna linijka, mała czcionka, strona „O serwisie” też wystarcza):

```html
<p class="text-xs text-slate-500">
  Awatary: „Adventurer” – Lisa Wischofsky, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>, przez DiceBear.
  Wzór tła: Hero Patterns – Steve Schoger, CC BY 4.0. Granice: PRG, GUGiK.
</p>
```

Znaki towarowe to osobna sprawa niż licencja: logotypy marek (także w szablonach „klonach” – dlatego Community z React Email
leży tylko w `tylko-niekomercyjnie/szablony-email/react-email-community`), kształty iPhone’a/MacBooka (PommePlate, html5-device-mockups) i ikony serwisów
społecznościowych wolno pokazywać zgodnie z wytycznymi marek, nie jako własny znak.

Pominięte przy kompletowaniu (szczegóły w `pominiete` manifestów): unDraw – dogranie (zakaz hurtowego pobierania),
Blush, ManyPixels, Reshot (wycofany), Storyset, Icons8 Ouch, Streamline (konto), SVG Backgrounds, Haikei (generator
online), UI Faces (tylko makiety), Tailwind Plus/UI, Flowbite Pro, Chakra UI Pro, Apple Design Resources (umowa AGREE),
Meta Devices (robots.txt Meta). Dołączone 29.09.2026: Mailchimp email-blueprints, 3 mapy svg-maps SA, Subtle Patterns,
Android device art (zwykłe katalogi) oraz mjmlio/email-templates, React Email Community, 6 map svg-maps NC/bez licencji,
VectorLogoZone (`zasoby/tylko-niekomercyjnie`).

## 5. Przepisy

### 5.1 Hero z ilustracją

1. Wybierz ilustrację jednego stylu: IRA (`ilustracje/ira-design/svg/Examples/bg6-1.svg` – biuro,
   `bg10-*` itd.; obejrzyj `podglad-przyklady.jpg`) albo unDraw w kolorze marki.
2. unDraw: zamień zmienną koloru na kolor marki i zapisz do projektu:
   `sed 's/{{ \$color }}/#4f46e5/g' /danaco-nexus/danaco-programs/zasoby/grafika/ilustracje/undraw/svg/web_developer.svg > public/ilustracje/hero.svg`
   (bez zamiany akcent renderuje się na czarno).
3. Tło: `tlo-svg blob --kolory "#e0e7ff,#fce7f3" --szer 800 --wys 800 --ziarno hero -o public/tla/blob-hero.svg`
   albo `tlo-svg siatka --kolory "#f8fafc,#c7d2fe,#fbcfe8,#bae6fd" --szum 0.04 -o public/tla/hero.svg`.
4. Blok: `bloki-ui szukaj hero --framework html --licencja permisywna --limit 10`, `bloki-ui pokaz <id>`;
   albo gotowy układ:

```html
<section class="relative overflow-hidden bg-white">
  <img src="/tla/hero.svg" alt="" aria-hidden="true" class="absolute inset-0 -z-10 h-full w-full object-cover">
  <div class="mx-auto grid max-w-7xl items-center gap-12 px-6 py-24 lg:grid-cols-2">
    <div>
      <h1 class="text-4xl font-bold tracking-tight text-slate-900 sm:text-5xl">Nagłówek z konkretną obietnicą</h1>
      <p class="mt-6 text-lg text-slate-600">Jedno zdanie, co klient zyska i w jakim czasie.</p>
      <div class="mt-8 flex gap-4">
        <a href="#kontakt" class="rounded-lg bg-indigo-600 px-5 py-3 font-semibold text-white hover:bg-indigo-500">Umów rozmowę</a>
        <a href="#oferta" class="rounded-lg px-5 py-3 font-semibold text-indigo-700 ring-1 ring-indigo-200">Zobacz ofertę</a>
      </div>
    </div>
    <div class="relative">
      <img src="/tla/blob-hero.svg" alt="" aria-hidden="true" class="absolute inset-0 m-auto w-[90%] -z-10">
      <img src="/ilustracje/hero.svg" alt="Zespół planuje projekt przy biurku" width="640" height="480" class="w-full" fetchpriority="high">
    </div>
  </div>
</section>
```

Ilustracja dekoracyjna dostaje `alt=""`, merytoryczna – krótki opis. Hero nie powinno ładować `loading="lazy"`
(LCP); ustaw `width`/`height`, żeby uniknąć przesunięć (CLS).

### 5.2 Pusty stan (empty state)

1. Ilustracja: `ls /danaco-nexus/danaco-programs/zasoby/grafika/ilustracje/gitlab-illustrations | grep -i -E 'empty|search|no-'`
   (SVG na licencji MIT, styl SaaS) albo `grafika/ilustracje/flowbite-illustrations`; w aplikacjach
   Tailwind – `bloki-ui szukaj pusty-stan --framework react` (shadcn v4 „empty”, HyperUI application-empty-states).
2. Treść: co się tu pojawi + jeden przycisk akcji + ewentualnie link do pomocy. Bez „Brak danych”.

```html
<div class="mx-auto max-w-md py-16 text-center">
  <img src="/ilustracje/pusty-projekty.svg" alt="" aria-hidden="true" class="mx-auto h-40">
  <h2 class="mt-6 text-lg font-semibold text-slate-900">Nie masz jeszcze projektów</h2>
  <p class="mt-2 text-sm text-slate-600">Projekt zbiera zadania, pliki i terminy w jednym miejscu.</p>
  <a href="/projekty/nowy" class="mt-6 inline-flex rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white">Utwórz pierwszy projekt</a>
</div>
```

Pusty stan wyników wyszukiwania ma inną treść („Nic nie znaleźliśmy dla „…” – sprawdź pisownię”) niż pusty
stan nowego konta. Ilustracja nie może być jedynym nośnikiem informacji.

### 5.3 Awatary w komentarzach

Statycznie (strona generowana, lista znanych osób):

```
awatar galeria notionists public/awatary --ziarna "u-1042,u-1043,u-1044"
```

Dynamicznie w aplikacji Node/React (DiceBear 10 z półki, offline): `pnpm add @dicebear/core @dicebear/styles --prefer-offline`

```js
import { Avatar } from '@dicebear/core';
import notionists from '@dicebear/styles/notionists.json' with { type: 'json' };
export const awatarUri = (uzytkownik) =>
  new Avatar(notionists, { seed: uzytkownik.id, size: 64 }).toDataUri();
```

```html
<img src="{{awatarUri}}" alt="" width="40" height="40" class="rounded-full" loading="lazy">
<span class="font-medium">Anna Kowalska</span>
```

Zasady: ziarnem jest stały identyfikator (nie nazwa wyświetlana, która się zmienia; nie surowy e-mail w HTML –
użyj skrótu); prawdziwe zdjęcie użytkownika ma pierwszeństwo, awatar jest zapasem; `alt=""`, bo obok stoi
nazwa; styl CC0 (`notionists`, `lorelei`, `thumbs`, `initials`) zwalnia z podpisu; `initials` ma polskie
znaki, ale dla czytelności podawaj ziarno „Anna Kowalska”, nie e-mail; w kontekście formalnym (bank,
administracja) – `initials` albo `identicon`, nie postacie z kreskówek.

### 5.4 Flagi w przełączniku języka

Wzór: `/danaco-nexus/danaco-programs/zasoby/web/flagi/przyklady/przelacznik-jezyka.html` (przetestowany).

1. Skopiuj do projektu `flag-icons/css/flag-icons.min.css` i `flag-icons/flags/` (ścieżki w CSS są względne:
   `../flags/4x3/pl.svg`) albo `pnpm add flag-icons` (pakietu nie ma na półce npm serwera – potrzebna sieć) i zaimportuj CSS.
2. Znacznik: `<span class="fi fi-pl" aria-hidden="true"></span> Polski`; kwadrat: `fi fi-pl fis`.
3. Nazwa języka zawsze w tym języku (endonim: English, Deutsch, Українська, Čeština) i z atrybutami
   `lang`/`hreflang`; flaga jest ozdobnikiem.
4. Język ≠ kraj: angielski ma flagę GB albo US albo żadnej, ukraiński to kod języka `uk`, ale flaga `ua`;
   przy wyborze kraju (dostawa, waluta) pokazuj flagę i nazwę kraju z `flag-icons/country.json`.
5. Dostępność: przycisk z `aria-expanded`, zamykanie klawiszem Esc, fokus na pierwszej pozycji.

Flagi w prawdziwych proporcjach (Szwajcaria kwadrat, Nepal): `flagi/region-flags/svg/CH.svg`; regiony:
`US-CA.svg`, `GB-SCT.svg`; województwa: `flagi/wojewodztwa/12-malopolskie.svg`.

### 5.5 Mapa województw z danymi (kartogram)

Wzór: `/danaco-nexus/danaco-programs/zasoby/web/mapy/polska/przyklady/kartogram-wojewodztw.html` (przetestowany).

Pliki: `mapy/polska/svg/wojewodztwa-{mala,srednia,duza}.svg` – każda ścieżka ma `id="woj-12"`,
`class="woj"`, `data-teryt="12"`, `data-nazwa="małopolskie"` i `<title>`; analogicznie powiaty
(`pow-1261`, `data-woj`) i gminy (`gm-1261011`, `data-typ`, `data-powiat`, `data-woj`).
`powiaty-z-wojewodztwami-*.svg` ma dodatkowo grupę `#granice-wojewodztw`. Tabele do łączenia:
`mapy/polska/dane/{wojewodztwa,powiaty,gminy}.csv` (teryt, nazwa, powierzchnia km², typ gminy).

```html
<div id="mapa"></div>
<script type="module">
  const dane = { '14': 5512794, '24': 4346745 };          // TERYT województwa -> wartość (Twoje dane)
  const svg = await (await fetch('/mapy/wojewodztwa-mala.svg')).text();
  const mapa = document.getElementById('mapa');
  mapa.innerHTML = svg.replace(/^<\?xml[^>]*>\s*/, '');
  const kolory = ['#dbeafe', '#93c5fd', '#3b82f6', '#1e3a8a'];
  const max = Math.max(...Object.values(dane));
  for (const el of mapa.querySelectorAll('.woj')) {
    const v = dane[el.dataset.teryt];
    el.style.fill = v == null ? '#e5e7eb' : kolory[Math.min(3, Math.floor(v / max * 4))];
    el.querySelector('title').textContent = `${el.dataset.nazwa}: ${v?.toLocaleString('pl-PL') ?? 'brak danych'}`;
  }
</script>
```

Zasady: kody TERYT są tekstem z wiodącym zerem (`'02'`, `'0201'`, `'0201011'`) – nie zamieniaj na liczby;
kartogram pokazuje wskaźniki względne (na 1000 mieszkańców, %), nie liczby bezwzględne (duże województwo
zawsze będzie „ciemne”); paleta sekwencyjna jasny→ciemny, 4–6 klas, legenda z zakresami; pod mapą tabela
z tymi samymi danymi (dostępność, SEO); `srednia` do ekranów, `mala` do miniatur i telefonów, `duza` do druku.
Mapa interaktywna na kafelkach: MapLibre GL z półki + `mapy/polska/geojson/wojewodztwa-srednia.geojson`
(współrzędne ETRS89 ≈ WGS84, orientacja RFC 7946, właściwości `teryt`, `nazwa`, `pow_km2`). d3: wyłącznie
`topojson/polska-srednia.topo.json` (obiekty `kraj`, `wojewodztwa`, `powiaty`, `gminy`; `topojson.feature(...)`)
+ `d3.geoMercator().fitSize(...)` albo odwzorowanie PUWG 1992 jak w SVG – GeoJSON wymagałby odwrócenia pierścieni. Świat: `mapy/swiat/svg/swiat-110m.svg` (`id="kraj-PL"`, `data-iso2`, `data-nazwa`),
Europa: `svg/europa-50m.svg`; kody i polskie nazwy: `mapy/swiat/dane/kody-krajow.csv`.

### 5.6 Sekcja cennika z bloku

```
bloki-ui szukaj cennik --framework html --licencja permisywna --limit 20
bloki-ui pokaz hyperui/marketing-pricing/2 > src/sekcje/cennik.html
```

(React: `bloki-ui szukaj cennik --framework react` – Tailark, Launch UI, shadcn v4, Spectrum UI.)
Dostosowanie do Polski i do klienta:

- Ceny w złotych z odstępem i przecinkiem: `1 290 zł`, `49,99 zł`; formatowanie w JS
  `new Intl.NumberFormat('pl-PL', { style: 'currency', currency: 'PLN' })`.
- B2C pokazuje ceny **brutto** (obowiązek), B2B – netto z dopiskiem „+ 23% VAT”; okres „/ mies.” albo
  „/ rok”; przy przełączniku miesięcznie/rocznie pokaż realną oszczędność („2 miesiące gratis”).
- Wyróżniony plan jeden, z etykietą („Najczęściej wybierany”), nie trzy naraz.
- Lista cech: te same wiersze we wszystkich planach, w tej samej kolejności; różnice pogrubione.
- Przycisk w każdym planie z czasownikiem („Wybieram Standard”), plan firmowy – „Porozmawiajmy”.
- Promocja z przekreśloną ceną wymaga podania najniższej ceny z 30 dni przed obniżką (dyrektywa Omnibus).
- Kolory bloku zamień na tokeny marki (`bg-indigo-600` → `bg-primary`), sprawdź kontrast 4.5:1.
- Pod cennikiem sekcja FAQ z pytaniami o płatność i rezygnację: `bloki-ui szukaj faq --framework html`.

### 5.7 Newsletter w MJML

```
email-szablon kopiuj danaco/newsletter ./emails
# edycja ./emails/newsletter.mjml: teksty, #4f46e5 -> kolor marki, logo, adres firmy
email-szablon sprawdz ./emails/newsletter.mjml
email-szablon podglad ./emails/newsletter.mjml --dane /danaco-nexus/danaco-programs/zasoby/web/szablony-email/mjml-danaco/dane-przykladowe.json -o podglad.png
email-szablon kompiluj ./emails/newsletter.mjml -o dist/newsletter.html --tekst
```

Szablony własne (`email-szablon lista --zrodlo danaco`): newsletter, powitanie, potwierdzenie-zamowienia,
wysylka, reset-hasla, faktura, porzucony-koszyk, zaproszenie-wydarzenie, potwierdzenie-zapisu, powiadomienie.
Mają stopkę z danymi firmy (nazwa, adres, NIP), powodem otrzymania wiadomości i linkiem wypisu.
Inne style newslettera w MJML: `colorlib/24` (Brief, redakcyjny), `colorlib/28` (Pulse, ciemny),
`colorlib/7` (Winter).

Zasady wysyłki: zapis na newsletter tylko z podwójnym potwierdzeniem (`danaco/potwierdzenie-zapisu`,
klauzula RODO) i odnotowaną zgodą; w każdej wiadomości marketingowej link wypisu działający jednym kliknięciem
plus nagłówki `List-Unsubscribe` i `List-Unsubscribe-Post: List-Unsubscribe=One-Click` (wymóg Gmaila i Yahoo);
domena nadawcy z SPF, DKIM i DMARC; obrazy na publicznym HTTPS (absolutne adresy, nie ścieżki lokalne) z `alt`;
całość < 102 KB; szerokość 600 px; tekst ważny także bez obrazów (Outlook blokuje je domyślnie); wersja
tekstowa (`--tekst`); tryb ciemny – szablony mają `@media (prefers-color-scheme: dark)` dla karty.
Wysyłka programowa: nodemailer z półki (`web-biblioteki/inne`) albo API dostawcy.

### 5.8 Przekładka falą i mockup w ofercie

```
tlo-svg fale --kolory "#ffffff,#0f172a" --wys 160 -o public/tla/fala-do-stopki.svg
```

```html
<div aria-hidden="true" class="h-20 w-full bg-[url('/tla/fala-do-stopki.svg')] bg-[length:100%_100%]"></div>
<footer class="bg-slate-900 text-slate-200">…</footer>
```

Kolor fali (drugi kolor) = kolor następnej sekcji, tło (pierwszy) = kolor poprzedniej; przy odwróconej kolejności
użyj `--pozycja gora`. Mockup: `shot-scraper https://klient.pl -o zrzut.png --width 1440 --height 900`, potem
`node …/ramki-svg/wstaw.mjs laptop zrzut.png -o oferta-laptop.png --szer 1600`.

## 6. Typowe błędy

1. **unDraw z serwera renderuje czarne plamy** – 1377 z 1412 plików ma `fill="{{ $color }}"` (zmienna szablonu
   Blade z lustra). Zawsze zamień: `sed 's/{{ \$color }}/#kolor/g'`.
2. **Mieszanie stylów ilustracji** (unDraw + IRA + doodle na jednej stronie) – strona wygląda jak kolaż.
3. **Podpis CC BY pominięty** – adventurer, micah, personas, big-smile, croodles, toon-head, svg-maps, Hero Patterns,
   Twemoji wymagają podpisu. Sprawdź `awatar licencja <styl>` i `indeks.json` map.
4. **Origin UI z `kolekcja/bloki/originui`** – to AGPL-3.0; w projektach komercyjnych bierz `bloki-ui/originui-mit`.
5. **Blok z licencją Commons Clause/Aceternity sprzedawany jako szablon** – w produkcie końcowym wolno, jako
   zestaw komponentów na sprzedaż – nie. Filtr: `--licencja permisywna`.
6. **Blok daisyUI/Preline/Pines bez zależności** – daisyUI wymaga wtyczki `@plugin "daisyui"`, Preline – `preline.js`,
   Pines – Alpine.js, Tailblocks – klas Tailwind 3; Mantine UI – `@mantine/core` i CSS modules.
7. **Kody TERYT jako liczby** – `'02'` staje się `2` i nic się nie łączy. Trzymaj jako tekst.
8. **Kartogram z liczbami bezwzględnymi** – pokazuje powierzchnię/ludność zamiast zjawiska. Licz wskaźniki.
9. **Mapa szczegółowa w telefonie** – `gminy-duza.svg` (7,7 MB) zamuli stronę; do ekranów `srednia`/`mala`,
   gminy najlepiej jako TopoJSON i rysowanie w przeglądarce.
10. **GeoJSON w d3 rysuje „cały świat” zamiast kraju** – pliki `geojson/*.geojson` mają pierścienie wg RFC 7946
    (zewnętrzny przeciwnie do wskazówek zegara) – dobre dla MapLibre, Leaflet, OpenLayers i QGIS, ale d3-geo liczy
    wtedy dopełnienie kuli. Do d3 bierz TopoJSON (`topojson.feature(topo, topo.objects.wojewodztwa)` daje właściwą
    orientację) albo odwróć pierścienie (`@turf/rewind` z `reverse: true`).
11. **Flaga zamiast nazwy języka** – flagi oznaczają państwa; zawsze nazwa języka w tym języku.
12. **Herb województwa „z Wikipedii”** – herby są chronione uchwałami samorządów; bierz flagi (domena publiczna).
13. **Tło SVG z filtrem na pełny ekran** – `--szum` i `--rozmycie` obciążają GPU przy przewijaniu; wyrenderuj PNG/WebP.
14. **Fala rozciągnięta w pionie** – przekładkę osadzaj z stałą wysokością (`h-20`, `bg-[length:100%_100%]`),
    nie `object-cover`.
15. **E-mail z lokalnymi ścieżkami obrazów** – po wysyłce obrazków nie ma. Absolutne `https://`.
16. **MJML skompilowany z `--dane` i wysłany** – zmienne odbiorcy zostały „na sztywno”. Do ESP kompiluj bez `--dane`.
17. **HTML maila > 102 KB** – Gmail pokazuje „[Wiadomość skrócona]” i chowa stopkę z wypisem.
18. **Brak wersji tekstowej i `List-Unsubscribe`** – spam i odrzucenia u Gmaila/Yahoo.
19. **Szablony „klony marek”** (Apple, Nike, Airbnb z React Email Community) – znaki towarowe; są tylko w `tylko-niekomercyjnie` jako wzór układu (`email-szablon lista --niekomercyjne`), w projekcie usuń logo i nazwy marek.
20. **Awatar z e-maila w HTML** – ziarno trafia do atrybutów SVG/URL; używaj identyfikatora albo skrótu.
21. **DiceBear 9 w `awatar`, 10 w aplikacji** – inne rysunki dla tego samego ziarna; jedna wersja na projekt.
22. **Mockup iPhone’a jako grafika reklamowa klienta** – kształt i nazwy urządzeń Apple są chronione; do ofert
    wystarczą ramki ogólne z `mockupy-urzadzen/ramki-svg`.
23. **Kopiowanie całej kolekcji do projektu** – bierz pojedyncze pliki; paczki (np. unDraw) nie wolno
    rozpowszechniać w całości.
24. **`danaco-zasoby szukaj` nie działa** (brak skryptu `danaco_zasoby.py` na 2026-09-29) – szukaj bezpośrednio:
    `bloki-ui`, `email-szablon`, `danaco-ikona`, `jq` po `manifest.json`.

## 7. Ściąga

```
tlo-svg pomoc | tlo-svg palety <fraza> | tlo-svg <rodzaj> ... -o plik.svg|png
awatar style | awatar licencja <styl> | awatar <styl> <ziarno> -o plik.svg | awatar galeria <styl> <katalog>
bloki-ui szukaj <kategoria> --framework html|react|vue --licencja permisywna | bloki-ui pokaz <id> | bloki-ui kopiuj <id> <kat>
email-szablon lista --rodzaj <r> | email-szablon kopiuj <id> <kat> | email-szablon kompiluj x.mjml -o x.html --tekst | email-szablon podglad x.mjml -o x.png
node /danaco-nexus/danaco-programs/zasoby/web/mockupy-urzadzen/ramki-svg/wstaw.mjs <ramka> zrzut.png -o wynik.png
danaco-ikona szukaj <fraza> | danaco-ikona svg flag:pl-4x3
jq -r '.pozycje[] | "\(.id)\t\(.licencja)"' /danaco-nexus/danaco-programs/zasoby/web/*/manifest.json
jq -r '.pozycje[] | "\(.id)\t\(.licencja)"' /danaco-nexus/danaco-programs/zasoby/grafika/manifest.json
```

Mapy: `/danaco-nexus/danaco-programs/zasoby/web/mapy/{polska,swiat,svg-maps}`; flagi: `/danaco-nexus/danaco-programs/zasoby/web/flagi`;
ilustracje: `/danaco-nexus/danaco-programs/zasoby/grafika/ilustracje` + `/danaco-nexus/danaco-programs/zasoby/web/ilustracje`;
bloki: `/danaco-nexus/danaco-programs/zasoby/web/bloki-ui/indeks.tsv`; szablony: `/danaco-nexus/danaco-programs/zasoby/web/szablony-email/indeks.json`.
Odświeżenie map po nowym PRG: `/danaco-nexus/danaco-programs/zasoby/web/mapy/jak-zbudowano/README.md`.
