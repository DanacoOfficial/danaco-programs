---
name: pixabay
description: "Wyszukuje i pobiera z Pixabay współczesne zdjęcia stockowe, ilustracje, wektory i filmy MP4 z autorem, adresem strony i tagami (klient API Danaco, klucz serwera w /etc/danaco/klucze/pixabay działa). Używaj zawsze, gdy zadanie potrzebuje zdjęcia z ludźmi, biznesem albo produktem, ilustracji lub wektora do makiety, filmu stockowego do montażu albo zasobu do użytku komercyjnego bez podpisu autora, także gdy użytkownik nie wymienia Pixabay. Frazy polskie działają domyślnie, angielskie wymagają --jezyk en. Pobrany obraz ma najwyżej 1280 px. Krajobraz offline: zdjecia-szukaj; licencja CC z podpisem lub oryginał do druku: szukaj-zdjec; dzieła dawne: muzea-cc0 i europeana; audio i NASA: stock-szukaj."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, wymaga sieci (pixabay.com); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0591
  program: pixabay
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "klient API Danaco (Pixabay API v1)"
---

# pixabay — zdjęcia, ilustracje, wektory i filmy z Pixabay

`pixabay` to cienki klient API Pixabay (`/danaco-nexus/danaco-programs/grafika/pixabay/program/pixabay.py`).
Podkomenda `szukaj` przeszukuje zdjęcia, ilustracje i wektory, `filmy` — filmy. Z `--pobierz` zapisuje plik
i obok `pixabay-<id>.json` z autorem, adresem strony, tagami i nazwą licencji. Odpowiedź przychodzi
w około 0,6 s.

## Który program do czego

Siedem programów dziedziny grafika szuka gotowych zasobów. Wybierz według potrzeby, nie według nawyku:

| Potrzeba | Pierwszy wybór | Dlaczego ten |
|---|---|---|
| zdjęcie na stronę (hero, tło, wpis): krajobraz, miasto, jedzenie; bez sieci, natychmiast | `zdjecia-szukaj` | lokalny indeks 25 000 zdjęć Unsplash Lite, plik 1920 px bez sieci, `.licencja.txt` obok |
| zdjęcie z licencją CC i gotowym podpisem, temat polski (miejsca), oryginał do druku | `szukaj-zdjec` | Openverse i Wikimedia Commons, pole `uznanie`, `--duze` |
| **współczesne zdjęcie stockowe z ludźmi i biznesem, ilustracja, wektor, film** | **`pixabay`** | jedyne źródło wektorów i filmów MP4; licencja bez obowiązku podpisu |
| dźwięk i efekt CC, materiał NASA, muzyka Jamendo | `stock-szukaj` | jedyny z audio i NASA; zwraca JSON z adresami, nie pobiera |
| dzieło sztuki, ornament, plakat, grafika dawna z muzeów amerykańskich | `muzea-cc0` | Met, AIC, Smithsonian; wyłącznie domena publiczna |
| dzieło z europejskich zbiorów: Rijksmuseum, polskie biblioteki cyfrowe, archiwalne widokówki | `europeana` | filtry kraju i instytucji; zbiory europejskie o różnych warunkach użycia |
| pozycja archive.org: film archiwalny, nagranie, skan książki | `ia` | pobiera pliki źródłowe pozycji z metadanymi licencji |

Pixabay nie nadaje się do druku wielkoformatowego (pobranie 1280 px) ani do logo i znaku towarowego
(zakaz licencji). Nowej grafiki z opisu nie szukaj — wygeneruj ją (`sd-cpp`, `comfyui`).

## Klucz

Program czyta klucz w kolejności: zmienna `PIXABAY_API_KEY`, plik wskazany przez `PIXABAY_API_KEY_FILE`,
plik `/etc/danaco/klucze/pixabay`. Na serwerze działa trzecia droga — niczego nie ustawiaj. Wartości klucza
nie wypisuj; stan oceniaj po odpowiedzi programu (`Invalid or missing API key` = zły klucz, komunikat
`Brak klucza API` = brak pliku i zmiennych).

## Opcje

```
pixabay szukaj FRAZA [--typ photo|illustration|vector] [--min-szer PIKSELE] [-n LICZBA] [--jezyk pl|en|…] [--pobierz KATALOG]
pixabay filmy FRAZA [-n LICZBA] [--jezyk …] [--pobierz KATALOG]
```

| Opcja | Znaczenie i uwagi |
|---|---|
| `--typ` | `photo` (domyślnie), `illustration`, `vector`; tylko w `szukaj` |
| `--min-szer N` | minimalna szerokość **oryginału**, nie pobieranego pliku |
| `-n N` | liczba wyników (domyślnie 10, najwyżej 200) |
| `--jezyk` | język frazy i tagów, domyślnie `pl` |
| `--pobierz KATALOG` | zapis pliku i `pixabay-<id>.json`; katalog powstaje sam |

Wynik `szukaj` (TSV): identyfikator, wymiary oryginału, autor, tagi, adres strony. Wynik `filmy`:
identyfikator, wymiary pobieranego wariantu, czas trwania, tagi (adres strony jest dopiero w `.json`).
Brak trafień to puste wyjście z kodem 0.

## Przepisy

Przepisy pytają API Pixabay (sieć, klucz serwera). Pobierają tylko małe pliki.

### 1. Fraza angielska wymaga --jezyk en

Domyślne `--jezyk pl` szuka angielskich słów w polskich tagach i zwraca przypadkowe trafienia
(„red apple” dało gitarę w kolorze „candy apple red”). Polską frazę podawaj bez opcji.

```bash przepis
pixabay szukaj "red apple" --jezyk en -n 3 > en.tsv
pixabay szukaj "czerwone jabłko" -n 3 > pl.tsv
awk -F'\t' 'END { print "wyników: " NR }' en.tsv
grep -ci 'jabł' pl.tsv | awk '{ print ($1 > 0) ? "polskie tagi: tak" : "polskie tagi: nie" }'
# oczekiwane: wyników: 3
# oczekiwane: polskie tagi: tak
```

### 2. Pobranie: plik ma 1280 px mimo dużego oryginału

API wydaje `largeImageURL` — najwyżej 1280 px na dłuższym boku. `--min-szer` filtruje oryginały, ale
nie powiększa pobrania. Do druku i tła 4K pobierz oryginał ze strony (adres w wyniku, wymaga konta
w serwisie) albo użyj `szukaj-zdjec --duze` lub `muzea-cc0`.

```bash przepis
pixabay szukaj "mountain lake" --jezyk en --min-szer 4000 -n 1 --pobierz px > wynik.tsv
cut -f2 wynik.tsv | sed 's/^/oryginał: /'
file px/*.jpg | grep -o '1280x[0-9]*\|[0-9]*x1280' | sed 's/^/pobrano: /'
grep -o '"licencja": "[^"]*"' px/*.json
# oczekiwane: pobrano:
# oczekiwane: "licencja": "Pixabay Content License"
```

### 3. Wektory i ilustracje

```bash przepis
pixabay szukaj "tree" --typ vector --jezyk en -n 3 | cut -f5 | grep -c '/vectors/' | sed 's/^/wektorów: /'
pixabay szukaj "tree" --typ illustration --jezyk en -n 3 | awk -F'\t' 'END { print "ilustracji: " NR }'
# oczekiwane: wektorów: 3
# oczekiwane: ilustracji: 3
```

`--typ illustration` zwraca też część wektorów (adres `/vectors/`), więc rodzaj sprawdzaj po adresie strony.
Wektor z Pixabay przychodzi jako podgląd rastrowy 1280 px; plik SVG/AI jest tylko na stronie zasobu.
Do obróbki wektorowej pobierz go ręcznie albo zwektoryzuj raster (`potrace`, `vtracer`).

### 4. Filmy: przegląd przed pobraniem

```bash przepis
pixabay filmy "ocean waves" --jezyk en -n 2 > filmy.tsv
awk -F'\t' '$3 ~ /^[0-9]+s$/ { n++ } END { print "filmów: " n }' filmy.tsv
# oczekiwane: filmów: 2
```

`--pobierz` w `filmy` ściąga wariant `large` (1920×1080 do 3840×2160): 30-sekundowy film miał 70 MB.
Najpierw przejrzyj wyniki, potem pobierz jeden film z `-n 1` i sprawdź go `ffprobe`.

### 5. Zły klucz kończy się kodem 1

```bash przepis
kod=0
PIXABAY_API_KEY=niepoprawny pixabay szukaj test -n 3 2> blad.txt || kod=$?
head -1 blad.txt; echo "kod: $kod"
# oczekiwane: Invalid or missing API key
# oczekiwane: kod: 1
```

### Wzorce bez uruchomienia

```bash przepis-bez-uruchomienia
# powód: film ma kilkadziesiąt MB; ilustracja pełnego cyklu pobrania do katalogu projektu
pixabay filmy "ocean waves" --jezyk en -n 1 --pobierz "$PROJEKT/materialy/filmy"
ffprobe -v error -show_entries stream=width,height,duration -of csv=p=0 "$PROJEKT"/materialy/filmy/pixabay-*.mp4
```

## Licencja Pixabay Content License

- Wolno: modyfikacja zdjęć i filmów oraz publikacja w projektach klientów, bez obowiązku podpisu (podpis zalecany).
- Nie wolno: sprzedawać ani rozdawać pliku niezmienionego (np. jako tapety, nadruk bez przeróbki),
  używać jako znaku towarowego lub części logo, sugerować poparcia przez osoby lub marki na zdjęciu.
- Osoby, logotypy i budynki na zdjęciu mogą mieć własne prawa — do reklamy wybieraj kadry bez nich.
- Plik `.json` obok obrazu to ślad pochodzenia; zachowaj go w dokumentacji projektu.
- Regulamin API zabrania stałego linkowania obrazów z serwerów Pixabay — publikuj własną kopię.

## Pułapki

- Fraza angielska bez `--jezyk en` — trafienia przypadkowe (przepis 1).
- `--min-szer` nie zmienia rozmiaru pobrania; sprawdzaj plik (`file`, `magick identify`).
- Wynik `filmy` nie ma adresu strony w TSV — jest w `.json` po `--pobierz`.
- `-n 1` i `-n 2` wysyłają do API `per_page=3` (minimum API), ale wypisują żądaną liczbę.
- Filtr bezpieczeństwa (`safesearch`) jest zawsze włączony — część trafień serwisu nie pojawi się w API.
- Pobieraj do katalogu projektu albo `$TMPDIR`; katalog domowy jest zamknięty do zapisu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pixabay` · danaco-id-0591 · plik `SKILL.md`
