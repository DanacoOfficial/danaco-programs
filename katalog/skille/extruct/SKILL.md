---
name: extruct
description: "Wyciąga dane strukturalne ze strony WWW do JSON: JSON-LD (schema.org), microdata, Open Graph, RDFa, microformats i Dublin Core, z adresu URL albo skryptem paczki z lokalnego pliku HTML. Używaj zawsze, gdy zadanie brzmi: sprawdź schema.org na stronie, jakie dane produktu, organizacji lub FAQ widzi Google, czy strona ma poprawne og:title i og:image, audyt danych strukturalnych SEO, porównaj dane strukturalne konkurencji, sprawdź JSON-LD po zmianie szablonu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1078
  program: extruct
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "0.18.0"
---

# extruct — dane strukturalne strony

extruct pobiera stronę spod adresu URL i wypisuje JSON z kluczami `json-ld`, `microdata`,
`opengraph`, `rdfa`, `microformat`, `dublincore` oraz `status` i `url` odpowiedzi. Widzi wyłącznie
HTML zwrócony przez serwer, bez wykonywania JavaScriptu — dokładnie to, co dostaje robot, który nie
renderuje strony. Biblioteka działa w środowisku `python-web`
(`/danaco-nexus/danaco-programs/web/python-web/srodowisko`), stąd też skrypt paczki do plików lokalnych.

## Kiedy extruct, a kiedy inny program

- **extruct** — pełne dane strukturalne jednej lub kilku stron: typ, pola, zagnieżdżenia `offers`,
  `aggregateRating`, znaczniki Open Graph.
- **advertools** — crawl całej witryny do tabeli; kolumny `jsonld_*` dają przegląd, które strony mają
  dane strukturalne, ale spłaszczają zagnieżdżenia. Najpierw advertools, potem extruct na wybranych stronach.
- **vnu**, **html-validate** — poprawność samego HTML; extruct nie sprawdza składni dokumentu.
- **copy-serp** — jak title i opis wyglądają w wyniku wyszukiwania (piksele).
- **chrome**, **shot-scraper** — strona budowana JavaScriptem: najpierw zapisz wyrenderowany DOM do pliku,
  potem skrypt paczki `extruct-plik.py` na tym pliku.
- extruct nie ocenia zgodności z wymaganiami Google (pola obowiązkowe dla wyników rozszerzonych);
  to porównujesz sam z listą pól typu (sekcja „Co sprawdzać”).

## Zasady pracy

1. **Adres URL podawaj przed `--syntaxes`.** Opcja przyjmuje wiele wartości i połyka wszystko, co
   stoi za nią: `extruct --syntaxes json-ld https://…` kończy się błędem `invalid choice` (kod 2).
2. **Pliku nie podasz CLI** (`MissingSchema: No scheme supplied`). Plik lokalny przetwórz skryptem
   `$SKILL_DIR/scripts/extruct-plik.py plik.html` albo wystaw katalog `python3 -m http.server` na 127.0.0.1.
3. **Sprawdzaj pole `status`.** Strona 404 daje kod wyjścia 0 i JSON z `"status": "404 File not found"`
   i pustymi listami — bez kontroli statusu brak danych wygląda jak strona bez schema.org.
4. **Zawężaj składnie** (`--syntaxes json-ld opengraph`): pełny wynik zawiera puste listy i dubluje
   Open Graph w `rdfa`, co utrudnia porównania.
5. **`--uniform` przyjmuje dowolny tekst i każdy niepusty jest prawdą** — `--uniform False` też włącza
   tryb jednolity. Pomiń opcję, gdy go nie chcesz.

## Przepisy

Lokalna strona z JSON-LD, microdata i Open Graph wystawiona na 127.0.0.1 (serwer zamykany po przepisie):

```bash przepis
cat > produkt.html <<'HTML'
<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><title>Ekspres</title>
<meta property="og:title" content="Ekspres ciśnieniowy Kawa 3000"><meta property="og:type" content="product">
<script type="application/ld+json">{"@context":"https://schema.org","@type":"Product","name":"Ekspres Kawa 3000","offers":{"@type":"Offer","price":"1299.00","priceCurrency":"PLN"}}</script>
</head><body><div itemscope itemtype="https://schema.org/Organization"><span itemprop="name">Kawa i Spółka</span></div></body></html>
HTML
python3 -m http.server 18741 --bind 127.0.0.1 >/dev/null 2>&1 & S=$!; trap 'kill $S' EXIT; sleep 1
extruct http://127.0.0.1:18741/produkt.html --syntaxes json-ld microdata > dane.json
jq -r '."json-ld"[0] | "\(.["@type"]) \(.offers.price) \(.offers.priceCurrency)"' dane.json
jq -r '.microdata[0].type' dane.json
# oczekiwane: Product 1299.00 PLN
# oczekiwane: https://schema.org/Organization
```

Tryb jednolity: każda składnia jako lista słowników z `@type`, wygodny do porównań stron:

```bash przepis
printf '<html><head><meta property="og:title" content="Oferta"><meta property="og:type" content="website"></head><body></body></html>\n' > og.html
python3 -m http.server 18742 --bind 127.0.0.1 >/dev/null 2>&1 & S=$!; trap 'kill $S' EXIT; sleep 1
extruct http://127.0.0.1:18742/og.html --syntaxes opengraph --uniform True | jq -c '.opengraph[0]'
# oczekiwane: "og:title":"Oferta"
```

Strona nieistniejąca: kod 0, a o błędzie mówi tylko `status`:

```bash przepis
python3 -m http.server 18743 --bind 127.0.0.1 >/dev/null 2>&1 & S=$!; trap 'kill $S 2>/dev/null || true' EXIT; sleep 1
extruct http://127.0.0.1:18743/nie-ma.html --syntaxes json-ld | jq -r '.status'
# oczekiwane: 404 File not found
```

Plik lokalny bez serwera i ścisła kontrola składni JSON-LD (błąd daje kod 1 zamiast cichego pominięcia):

```bash przepis
printf '<html><head><script type="application/ld+json">{"@type":"FAQPage" "name":"x"}</script></head></html>\n' > zly.html
"$SKILL_DIR/scripts/extruct-plik.py" zly.html --skladnie json-ld
if "$SKILL_DIR/scripts/extruct-plik.py" zly.html --skladnie json-ld --scisle 2>blad.txt; then echo "kod 0"; else echo "kod $?"; fi
cat blad.txt
# oczekiwane: {}
# oczekiwane: kod 1
# oczekiwane: błąd danych strukturalnych: Expecting ','
```

Kolejność argumentów: `--syntaxes` przed adresem połyka adres jako nazwę składni:

```bash przepis
if extruct --syntaxes json-ld http://127.0.0.1:1/x 2>blad.txt; then echo "kod 0"; else echo "kod $?"; fi
grep -o 'invalid choice' blad.txt
# oczekiwane: kod 2
# oczekiwane: invalid choice
```

Strona publiczna (ruch do cudzego serwera, używaj z umiarem):

```bash
extruct https://www.example.pl/produkt --syntaxes json-ld opengraph | jq '."json-ld"[] | {"@type", name}'
```

## Co sprawdzać w wyniku

| Typ | Pola, bez których wynik rozszerzony zwykle nie powstaje |
|---|---|
| `Product` | `name`, `offers.price`, `offers.priceCurrency`, `offers.availability`; cena zgodna z widoczną na stronie |
| `Organization` / `LocalBusiness` | `name`, `url`, `logo`; dla lokalnej firmy `address`, `telephone`, `openingHours` |
| `Article` / `BlogPosting` | `headline`, `datePublished`, `author.name`, `image` |
| `FAQPage` | `mainEntity[]` z `Question.name` i `acceptedAnswer.text`; treść widoczna na stronie |
| `BreadcrumbList` | `itemListElement[]` z `position`, `name`, `item` |
| Open Graph | `og:title`, `og:description`, `og:image` (adres bezwzględny), `og:url`, `og:type` |

Wymagania wyszukiwarek się zmieniają — listę pól traktuj jako kontrolę wstępną.

## Pułapki

- Do 10.10.2026 nakładka `bin/extruct` wypisywała JSON na stderr i kończyła się kodem 1 nawet przy
  sukcesie (skrypt pakietu robił `sys.exit(main())` z tekstem). Naprawione: JSON na stdout, kod 0.
- Parser JSON-LD jest pobłażliwy: przecinek po ostatnim polu (`{"name": "x",}`) przechodzi bez błędu
  nawet w trybie ścisłym, a Google takiego bloku nie przyjmie. Uszkodzony blok w trybie domyślnym
  znika z wyniku bez komunikatu na stdout (klucz `json-ld` pusty albo nieobecny).
- Treść dodawana przez JavaScript (np. JSON-LD wstrzykiwany przez menedżer tagów) jest niewidoczna;
  wyrenderuj stronę (`chrome --headless --dump-dom URL > dom.html`) i użyj skryptu paczki.
- Względne `@id` i adresy w RDFa rozwijane są względem adresu strony; dla pliku lokalnego podaj
  `--adres https://domena.pl/sciezka` w skrypcie paczki.
- `dublincore` zawsze zwraca jeden pusty obiekt, gdy brak danych — nie traktuj go jako znaleziska.

## Weryfikacja wyniku

`status` = `200 OK` → oczekiwany `@type` obecny → pola z tabeli wypełnione i zgodne z treścią
strony → `extruct-plik.py --scisle` bez błędu dla każdego szablonu (strona produktu, wpis, kontakt).

## Pliki paczki

- `scripts/extruct-plik.py` — dane strukturalne z pliku HTML lub stdin (`-`) bez serwera; opcje
  `--skladnie`, `--jednolity`, `--adres`, `--scisle`. Użyj dla zbudowanej witryny w `public/`
  albo DOM zapisanego z przeglądarki.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `extruct` · danaco-id-1078 · plik `SKILL.md`
