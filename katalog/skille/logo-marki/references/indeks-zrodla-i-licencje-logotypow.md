---
skill: logo-marki
danaco-id: danaco-id-0580
program: logo-marki
plik: references/indeks-zrodla-i-licencje-logotypow.md
temat: "Indeks logotypów marek, źródła lokalne i online, kolejność trafień, licencje, znaki towarowe oraz zbiory niekomercyjne"
---

# Indeks, źródła i licencje logotypów

## Kiedy czytać ten plik

Czytaj go, gdy trzeba wiedzieć, skąd pochodzi logo zwrócone przez `logo-marki`, jak działa tryb online (Wikimedia
Commons, logo.dev, Brandfetch), co znaczą znaczniki [NIEKOMERCYJNE] i [SA], jak wygląda skala indeksu albo czy
logo wolno użyć w danym materiale.

## Spis treści

1. Pliki indeksu
2. Źródła lokalne
3. Kolejność trafień
4. Tryb online
5. Skala
6. Znaczniki licencji i zbiory niekomercyjne
7. Znak towarowy a licencja rysunku
8. Zamienniki przed komercjalizacją

## 1. Pliki indeksu

Dane leżą w `/danaco-nexus/danaco-programs/zasoby/logotypy` (tylko do odczytu dla kont; zapis robi właściciel serwera).

| Plik | Zawartość |
|---|---|
| `logotypy/indeks.tsv` | 56 849 wpisów, z czego 35 344 komercyjnych; kolumny: marka, klucz, plik, źródło, licencja, wariant, kolor_hex, wytyczne, komercyjnie (`tak`, `SA`, `nie`) |
| `logotypy/indeks-wikidata.tsv` | elementy Wikidata z logo (właściwość P154, 147 262 elementy: firmy, instytucje, kluby, produkty): marka (nazwa PL lub EN), QID, adres pliku w Wikimedia Commons, strona WWW, domena; plik online, licencja per plik |
| `logotypy/simple-icons/data/simple-icons.json` | nazwa własna, kolor marki (hex), źródło, wytyczne marki, licencja per marka |
| `logotypy/manifest.json` | opis zbiorów |

Pliki SVG nie są kopiowane do indeksu. Kolumna `plik` zawiera odniesienie `iconify:<zestaw>:<nazwa>` (eksport
przez `logo-marki --svg`) albo ścieżkę pliku SVG (svgl, VectorLogoZone).

## 2. Źródła lokalne

Komercyjnie dozwolone są 12 896 unikatowe marki z 17 zestawów Iconify oraz z zasobu svgl:

- simple-icons (3461 marek),
- logos / gilbarbara (1935),
- thesvg i thesvg-color,
- selfhst (7203 wpisy),
- streamline-logos, cib, fa7-brands, bxl, nonicons,
- token, token-branded, cryptocurrency,
- devicon, devicon-plain, skill-icons,
- svgl (`web/ikony/svgl`): 1106 plików SVG logotypów marek i technologii w wariantach jasnym, ciemnym i wordmark.

Od 29.09.2026 w indeksie są też cbi, arcticons, brandico, entypo-social i VectorLogoZone, ale ze znacznikami z
sekcji 6, więc nie trafiają do wyników komercyjnych.

Zestawy Iconify leżą w `web/ikony/iconify`. Pełna lista zestawów ikon i ich licencji: `danaco-ikona zestawy
--kategoria logos`.

## 3. Kolejność trafień

Trafienia lokalne ustawiają się według jakości źródła, a wyniki komercyjne zawsze wyżej niż niekomercyjne:

1. Simple Icons: ma oficjalny kolor marki i odsyłacz do wytycznych,
2. gilbarbara (`logos:`): kolorowe, często z wariantem `-icon` i wordmarkiem,
3. svgl: warianty jasny i ciemny,
4. theSVG: kolor,
5. Devicon, selfh.st, Skill Icons i pozostałe.

Każdy eksport zapisuje obok pliku SVG plik z licencją, w którym są źródło, licencja i wytyczne marki.

## 4. Tryb online

Tryb online włączają `--online` i `--domena`. Bez klucza program wypisuje, gdzie go uzyskać, i działa dalej na
źródłach lokalnych oraz Wikidata.

| Źródło | Co daje | Klucz |
|---|---|---|
| Wikimedia Commons | plik z licencją (`LicenseShortName`) i uwagami (`trademarked`) | bez klucza |
| logo.dev | obrazy po domenie (`img.logo.dev/<domena>`) i wyszukiwarka nazw | `LOGO_DEV_TOKEN=pk_...`, `LOGO_DEV_SECRET=sk_...` |
| Brandfetch | wszystkie warianty logo, kolory i fonty marki (Brand API) | `BRANDFETCH_KLUCZ`; Search API i Logo CDN: `BRANDFETCH_CLIENT_ID` |

Uwagi do trybu online:

- Logo tekstowe z Commons mają zwykle licencję „Public domain (PD-textlogo)”: prawo autorskie ich nie chroni, ale
  znak towarowy nadal obowiązuje.
- Plików CC BY-SA używaj tylko wtedy, gdy akceptujesz warunek „na tych samych zasadach”; w materiałach klienta
  je omijaj.
- Plan darmowy logo.dev wymaga podpisu „Logos provided by Logo.dev”.
- Klucze trzymaj w zmiennych środowiskowych, nigdy w plikach projektu ani w dzienniku.
- W piaskownicy agenta sieci nie ma, więc tryb online wymaga konta z dostępem do sieci.

Pobranie pliku z Commons po adresie: `logo-marki --pobierz <URL> -o plik.svg --licencja "Public domain
(PD-textlogo)"`; licencję wpisujesz ręcznie według informacji ze strony pliku.

## 5. Skala

| Zbiór | Liczba |
|---|---|
| marki lokalnie, komercyjnie (wektor offline) | 12,9 tys. |
| wpisy lokalne razem | 28,7 tys. marek (56 849 wpisów) |
| Wikidata i Commons | około 147 tys. elementów z logo |
| logo.dev i Brandfetch | kilkadziesiąt milionów domen, online, z kluczem |

Nie istnieje legalny, wolny zbiór setek tysięcy logotypów do pobrania hurtowo: duża skala jest tylko online.

## 6. Znaczniki licencji i zbiory niekomercyjne

Decyzja właściciela z 29.09.2026: projekt nie jest komercyjny, więc na serwerze są też zasoby na licencjach
niekomercyjnych (NC), bez licencji i z warunkiem „na tych samych zasadach” (SA).

| Znacznik w wyniku | Kolumna `komercyjnie` | Zbiory | Znaczenie |
|---|---|---|---|
| brak | `tak` | Simple Icons, gilbarbara i pozostałe z sekcji 2 | użycie komercyjne dozwolone według licencji zbioru |
| [SA] | `SA` | arcticons, brandico, entypo-social (CC BY-SA) | komercyjnie z podpisem, a zmieniony plik na tej samej licencji |
| [NIEKOMERCYJNE] | `nie` | cbi (CC BY-NC-SA 4.0), VectorLogoZone (bez licencji) | tylko prace niekomercyjne i wewnętrzne |

VectorLogoZone (3844 SVG, 1769 marek) leży w `tylko-niekomercyjnie/logotypy/vectorlogozone`; zbiór `cbi` (1742
ikony marek) jest w `web/ikony/iconify`, ale tylko w indeksie logotypów. Opcja `--komercyjne` wyklucza oba
znaczniki.

## 7. Znak towarowy a licencja rysunku

Logo marki to znak towarowy niezależnie od licencji rysunku. Wolno go użyć do wskazania marki (integracja,
partner, metoda płatności, „dostępne w”) zgodnie z wytycznymi marki: kolor, pole ochronne, minimalny rozmiar,
bez przekształceń. Nie wolno:

- używać go jako wzoru lub części własnego logo,
- sugerować poparcia lub partnerstwa, którego nie ma,
- zmieniać kolorów tak, by wprowadzały w błąd,
- budować sekcji „zaufali nam” z marek, które klient nie obsługuje albo które się nie zgodziły.

Atrybucja wymagana jest przy licencjach CC BY 4.0 (Streamline Logos, selfh.st, Font Awesome Brands, UI Logos):
podaj autora, tytuł, licencję i odsyłacz.

## 8. Zamienniki przed komercjalizacją

Przed komercjalizacją każdy użyty plik NC trzeba zastąpić albo wykupić licencję. Zamiennik logo: Simple Icons,
gilbarbara/logos, svgl albo plik z oficjalnej strony marki (kolumna `wytyczne` w indeksie).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `logo-marki` · danaco-id-0580 · plik `references/indeks-zrodla-i-licencje-logotypow.md`
