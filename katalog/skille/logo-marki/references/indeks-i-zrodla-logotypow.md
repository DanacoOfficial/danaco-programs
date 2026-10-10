---
skill: logo-marki
danaco-id: danaco-id-0580
program: logo-marki
plik: references/indeks-i-zrodla-logotypow.md
temat: "Indeks logotypów marek, źródła lokalne i online, kolejność trafień, tryb online i znaki towarowe"
---

# Indeks i źródła logotypów

## Kiedy czytać ten plik

Czytaj go, gdy trzeba wiedzieć, skąd pochodzi logo zwrócone przez `logo-marki`, jak działa tryb online (Wikimedia
Commons, logo.dev, Brandfetch), jak wygląda skala indeksu albo jak używać logo cudzej marki.

## Spis treści

1. Pliki indeksu
2. Źródła lokalne
3. Kolejność trafień
4. Tryb online
5. Skala
6. Znak towarowy

## 1. Pliki indeksu

Dane leżą w `/danaco-nexus/danaco-programs/zasoby/logotypy` (tylko do odczytu dla kont; zapis robi właściciel serwera).

| Plik | Zawartość |
|---|---|
| `logotypy/indeks.tsv` | 56 849 wpisów; kolumny m.in.: marka, klucz, plik, źródło, wariant, kolor_hex, wytyczne |
| `logotypy/indeks-wikidata.tsv` | elementy Wikidata z logo (właściwość P154, 147 262 elementy: firmy, instytucje, kluby, produkty): marka (nazwa PL lub EN), QID, adres pliku w Wikimedia Commons, strona WWW, domena; plik online |
| `logotypy/simple-icons/data/simple-icons.json` | nazwa własna, kolor marki (hex), źródło, wytyczne marki |
| `logotypy/manifest.json` | opis zbiorów |

Pliki SVG nie są kopiowane do indeksu. Kolumna `plik` zawiera odniesienie `iconify:<zestaw>:<nazwa>` (eksport
przez `logo-marki --svg`) albo ścieżkę pliku SVG (svgl, VectorLogoZone).

## 2. Źródła lokalne

Główne źródła to 17 zestawów Iconify (12 896 unikatowych marek) oraz zasób svgl:

- simple-icons (3461 marek),
- logos / gilbarbara (1935),
- thesvg i thesvg-color,
- selfhst (7203 wpisy),
- streamline-logos, cib, fa7-brands, bxl, nonicons,
- token, token-branded, cryptocurrency,
- devicon, devicon-plain, skill-icons,
- svgl (`web/ikony/svgl`): 1106 plików SVG logotypów marek i technologii w wariantach jasnym, ciemnym i wordmark.

Od 29.09.2026 w indeksie są też cbi, arcticons, brandico, entypo-social i VectorLogoZone
(3844 SVG, 1769 marek).

Zestawy Iconify leżą w `web/ikony/iconify`. Pełna lista zestawów: `danaco-ikona zestawy
--kategoria logos`.

## 3. Kolejność trafień

Trafienia lokalne ustawiają się według jakości źródła:

1. Simple Icons: ma oficjalny kolor marki i odsyłacz do wytycznych,
2. gilbarbara (`logos:`): kolorowe, często z wariantem `-icon` i wordmarkiem,
3. svgl: warianty jasny i ciemny,
4. theSVG: kolor,
5. Devicon, selfh.st, Skill Icons i pozostałe.

Kolumna `wytyczne` wskazuje oficjalne wytyczne marki (kolor, pole ochronne, minimalny rozmiar).

## 4. Tryb online

Tryb online włączają `--online` i `--domena`. Bez klucza program wypisuje, gdzie go uzyskać, i działa dalej na
źródłach lokalnych oraz Wikidata.

| Źródło | Co daje | Klucz |
|---|---|---|
| Wikimedia Commons | plik z metadanymi strony pliku | bez klucza |
| logo.dev | obrazy po domenie (`img.logo.dev/<domena>`) i wyszukiwarka nazw | `LOGO_DEV_TOKEN=pk_...`, `LOGO_DEV_SECRET=sk_...` |
| Brandfetch | wszystkie warianty logo, kolory i fonty marki (Brand API) | `BRANDFETCH_KLUCZ`; Search API i Logo CDN: `BRANDFETCH_CLIENT_ID` |

Uwagi do trybu online:

- Klucze trzymaj w zmiennych środowiskowych, nigdy w plikach projektu ani w dzienniku.
- W piaskownicy agenta sieci nie ma, więc tryb online wymaga konta z dostępem do sieci.

Pobranie pliku z Commons po adresie: `logo-marki --pobierz <URL> -o plik.svg`.

## 5. Skala

| Zbiór | Liczba |
|---|---|
| marki z zestawów Iconify (wektor offline) | 12,9 tys. |
| wpisy lokalne razem | 28,7 tys. marek (56 849 wpisów) |
| Wikidata i Commons | około 147 tys. elementów z logo |
| logo.dev i Brandfetch | kilkadziesiąt milionów domen, online, z kluczem |

Duża skala (setki tysięcy marek) jest dostępna tylko online.

## 6. Znak towarowy

Logo marki to znak towarowy. Wolno go użyć do wskazania marki (integracja,
partner, metoda płatności, „dostępne w”) zgodnie z wytycznymi marki: kolor, pole ochronne, minimalny rozmiar,
bez przekształceń. Nie wolno:

- używać go jako wzoru lub części własnego logo,
- sugerować poparcia lub partnerstwa, którego nie ma,
- zmieniać kolorów tak, by wprowadzały w błąd,
- budować sekcji „zaufali nam” z marek, które klient nie obsługuje albo które się nie zgodziły.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `logo-marki` · danaco-id-0580 · plik `references/indeks-i-zrodla-logotypow.md`
