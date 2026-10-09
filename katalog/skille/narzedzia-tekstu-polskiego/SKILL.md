---
name: narzedzia-tekstu-polskiego
description: "Paczka dwóch offline'owych, jednofunkcyjnych narzędzi do pracy z polskim tekstem — dziel-wyrazy (miękkie dzielenie wyrazów po polsku, U+00AD, w tekście i HTML) i tezaurus (synonimy po polsku z tezaurusa OpenOffice.org, bez sieci). Sięgaj po ten skill, gdy pada „dodaj miękkie dzielenie do tekstu na stronę\", „popraw wyjustowane akapity z dziurami\", „znajdź synonim polskiego słowa\", „urozmaić powtarzające się słowo w tekście reklamowym\" — czyli drobne, częste zadania copywritingu i typografii tekstu polskiego, każde zbyt wąskie na osobny, głęboki skill."
license: dziel-wyrazy — narzędzie własne Danaco (bez formalnej licencji redystrybucyjnej), oparte na algorytmie dzielenia wyrazów biblioteki hyphen/hyphenation-pl. tezaurus — dane z tezaurusa OpenOffice.org (mythes-pl), licencja LGPL — użycie komercyjne bez ograniczeń, wymaga zachowania noty licencyjnej przy redystrybucji samych danych słownikowych.
---

# Narzędzia tekstu polskiego: dziel-wyrazy, tezaurus

## 0. Dlaczego te dwa programy razem

Oba to **małe, jednofunkcyjne, w pełni offline'owe** narzędzia rozwiązujące bardzo konkretny, częsty
problem pracy z polskim tekstem: `dziel-wyrazy` zapobiega brzydkim „dziurom" w wyjustowanych, wąskich
kolumnach tekstu (długie polskie złożenia bez możliwości podziału psują skład), `tezaurus` szuka wariantów
słowa, gdy ten sam wyraz powtarza się zbyt często w tekście reklamowym/redakcyjnym. Żadne z nich nie
potrzebuje sieci ani modelu AI — czysto słownikowe/algorytmiczne operacje, natychmiastowe, w pełni
deterministyczne. Razem: dwa szybkie narzędzia wspomagające copywriting i skład tekstu polskiego, zbyt
wąskie osobno na pełny skill, ale realnie przydatne w codziennej pracy nad treścią — dokładnie ten rodzaj
drobnej, powtarzalnej pracy redakcyjnej, którą łatwo pominąć ręcznie, a łatwo zautomatyzować jednym
poleceniem wpiętym w skrypt przygotowania tekstu do publikacji.

## 1. Uruchamianie na serwerze Nexusa i warunki pracy agenta

```
dziel-wyrazy --help
tezaurus --help
```

`dziel-wyrazy`: `/danaco-nexus/danaco-programs/bin/dziel-wyrazy` → `node /danaco-nexus/danaco-programs/web/biblioteki-dodatki/
program/dziel-wyrazy.mjs` (ten sam katalog instalacyjny co `anim-klatki`/`tone-render`/
`excalidraw-eksport` opisane w skillu `biblioteki-dodatki-web` — ale, w odróżnieniu od nich, bez
uruchamiania headless Chromium: czysta transformacja tekstu w Node, zauważalnie szybszy start). `tezaurus`:
`/danaco-nexus/danaco-programs/bin/tezaurus` → Python 3.12, dane z pliku systemowego `/usr/share/mythes/
th_pl_PL_v2.dat` (+ `.idx`, pakiet Debian `mythes-pl`). Oba w pełni bezokienne, wyłącznie CPU, **bez
sieci** — działają identycznie w piaskownicy agenta jak poza nią, bez żadnych ograniczeń związanych z
pośrednikiem sieciowym. Operacje na akapitach/pojedynczych słowach — pojedyncze milisekundy.

**Warunki pracy agenta:** katalog roboczy zadania to jedyne miejsce zapisu; oba narzędzia czytają
plik/stdin i piszą na stdout (albo do pliku wskazanego przekierowaniem) — typowy wzorzec potoku Unix, w
pełni zgodny z ograniczeniami piaskownicy; limity `run_program` bez praktycznego znaczenia dla tak
lekkich operacji.

## 2. dziel-wyrazy — miękkie dzielenie wyrazów po polsku

### Do czego i kiedy

Wstawia **miękkie łączniki** (Unicode U+00AD, SOFT HYPHEN — niewidoczny w normalnym renderowaniu, ale
wskazujący przeglądarce/silnikowi składu **dopuszczalne** miejsce podziału wyrazu na końcu wiersza) w
tekście polskim, z uwzględnieniem polskich reguł dzielenia sylabowego. Kluczowe dla **wąskich kolumn
tekstu wyjustowanego** (gazetowy układ wielokolumnowy, wąskie karty produktowe, mobilne widoki z dużą
czcionką) — bez miękkich łączników długie polskie złożenia (np.
„konstantynopolitańczykowianeczka" — skrajny przykład, ale realistyczne złożenia typu
„elektroinżynieria"/„nieprzewidywalny" też sprawiają problem) zostają w całości przeniesione do
następnego wiersza, zostawiając rażącą pustą przestrzeń w justowanym akapicie.

### Opcje (potwierdzone `--help`)
```
dziel-wyrazy plik.html|plik.txt|- [--jezyk pl] [--min 6] [--widoczne]
```
`--widoczne` wstawia zwykły znak `-` zamiast niewidocznego U+00AD (do podglądu/debugowania — **nigdy** nie
używaj tego trybu w tekście trafiającym na produkcję, bo wtedy łącznik będzie widoczny zawsze, nie tylko
przy realnym podziale wiersza).

### Przepisy (przetestowane)

**1. Plik tekstowy, tryb produkcyjny (niewidoczne U+00AD)**
```
dziel-wyrazy akapit.txt > akapit_dzielony.txt
```
Wynik próby: plik z wstawionymi znakami U+00AD wewnątrz długich słów — potwierdzone `cat -A` (znak
kodowany jako bajty `0xC2 0xAD` w UTF-8, widoczny w podglądzie jako `M-BM--`) — niewidoczny przy zwykłym
wyświetleniu, aktywuje się dopiero, gdy przeglądarka/silnik składu faktycznie potrzebuje podzielić wyraz
na końcu wiersza.

**2. Tryb widoczny do podglądu/weryfikacji**
```
dziel-wyrazy akapit.txt --widoczne
```
Wynik próby: `Kon-stan-ty-no-po-li-tań-czy-ko-wia-necz-ka przy-je-cha-ła na nad-zwy-czaj-ną kon-fe-ren-cję
do-ty-czą-cą nie-sa-mo-wi-tych osią-gnięć współ-cze-snej elek-tro-in-ży-nie-rii i te-le-ko-mu-ni-ka-cji.`
— podział sylabowy widocznie poprawny językowo (np. `in-ży-nie-rii`, nie mechaniczny podział co N znaków).

**3. Wejście ze standardowego wejścia (potok)**
```
echo "Nieprzewidywalny rezultat eksperymentu zaskoczył wszystkich." | dziel-wyrazy - --widoczne
```
Wynik próby: `Nie-prze-wi-dy-wal-ny re-zul-tat eks-pe-ry-men-tu za-sko-czył wszyst-kich.` — `-` jako nazwa
pliku oznacza stdin, naturalny wzorzec do wpięcia w potok przetwarzania tekstu bez pliku pośredniego.

**4. Plik HTML z zachowaniem znaczników**
```
dziel-wyrazy strona.html --widoczne
```
Wynik próby: `<!DOCTYPE html><html><body>` i `</body></html>` **bez zmian**, tylko tekst wewnątrz `<p>`
podzielony sylabowo (`Skom-pli-ko-wa-na cha-rak-te-ry-sty-ka...`) — narzędzie parsuje strukturę HTML i
dzieli wyłącznie węzły tekstowe, nie rusza znaczników, atrybutów ani zawartości `<script>`/`<style>`
(zakładane na podstawie poprawnego zachowania na tym przykładzie).

**5. Minimalna długość słowa do dzielenia**
```
dziel-wyrazy akapit.txt --min 12 --widoczne
```
Wynik próby: `Kon-stan-ty-no-po-li-tań-czy-ko-wia-necz-ka przyjechała na nad-zwy-czaj-ną konferencję
dotyczącą nie-sa-mo-wi-tych osiągnięć współ-cze-snej elek-tro-in-ży-nie-rii...` — słowa krótsze niż 12
znaków (`przyjechała` — 11, `konferencję` — 11, `dotyczącą` — 9) **zostały nietknięte**, tylko dłuższe
uległy podziałowi. Dobry sposób ograniczenia liczby wstawionych łączników do rzeczywiście problematycznych,
bardzo długich słów, jeśli krótsze złożenia mieszczą się bez podziału w docelowej kolumnie.

**6. Krótki tekst bez długich słów — brak zmian**
```
echo "Ala ma kota i psa." | dziel-wyrazy - --widoczne
```
Wynik próby: `Ala ma kota i psa.` — identyczny tekst, żadne słowo nie przekroczyło progu domyślnego
minimum (6 znaków) — narzędzie nie wstawia łączników „na wszelki wypadek" w krótkich, bezpiecznych słowach.

## 3. tezaurus — synonimy polskie offline

### Do czego i kiedy

Zwraca grupy znaczeniowe synonimów dla polskiego słowa z tezaurusa OpenOffice.org (`mythes-pl`) —
**w pełni offline**, bez zapytań sieciowych. Struktura wyniku odzwierciedla realny tezaurus językowy: nie
płaska lista, ale **grupy wg znaczenia** (to samo słowo ma różne synonimy w różnych sensach — np. „dobry"
jako „odpowiedni" to inna grupa niż „dobry" jako „smaczny"), z dodatkowymi relacjami **hiperonim/hiponim**
(pojęcie nadrzędne/podrzędne) tam, gdzie tezaurus je definiuje.

Odróżnia to `tezaurus` od zwykłej listy słów kluczowych — realny tezaurus językowy grupuje sensy
i wskazuje szersze/węższe pojęcia, nie tylko wymienia luźno skojarzone wyrazy.

**Kiedy NIE używać:** potrzebujesz synonimów dla **odmienionej** formy słowa (dopełniacz, liczba mnoga
itd.) → tezaurus **wymaga formy podstawowej** (patrz krytyczna pułapka niżej) — połącz z lematyzacją
`spaCy`/`Stanza` ze skillu `python-nlp-pl`, jeśli źródłowy tekst ma słowo w formie odmienionej i nie chcesz
lematyzować ręcznie; potrzebujesz analizy semantycznej/embeddingów (podobieństwo znaczeniowe, nie tylko
dokładne synonimy) → `sentence-transformers`/model MMLW (`python-nlp-pl`) dają miary podobieństwa, nie
tylko listę słownikową.

### Opcje (potwierdzone `--help`)
```
tezaurus SŁOWO [--json]
```

### Przepisy (przetestowane)

**1. Proste słowo — struktura wynikowa z wieloma znaczeniami**
```
tezaurus szybki
```
Wynik próby: jedna grupa znaczeniowa z **28 synonimami/pojęciami** (`prędki, rychły (przestarz.), śmigły,
bezzwłoczny (pojęcie podrzędne), błyskawiczny (pojęcie podrzędne), ... wartki (pojęcie podrzędne)`) —
etykiety w nawiasach (`przestarz.`, `książk.`, `pot.`) oznaczają rejestr/nacechowanie stylistyczne słowa,
a `(pojęcie podrzędne)`/`(pojęcie nadrzędne)` to relacje hiponimii/hiperonimii z tezaurusa, nie zwykłe
synonimy — przy doborze zamiennika w tekście reklamowym zwracaj uwagę na tę różnicę: pojęcie podrzędne
(np. „błyskawiczny") jest węższe znaczeniowo niż wyjściowe słowo, nie zawsze bezpośrednio wymienne.

**2. Wynik jako JSON strukturalny, wiele sensów słowa**
```
tezaurus --json dobry
```
Wynik próby: tablica **trzech osobnych obiektów** `{"znaczenie": "-", "synonimy": [...]}` — pierwszy sens
(`adekwatny, akuratny, godziwy, odpowiedni, słuszny, stosowny, trafny, właściwy...` — „dobry" = pasujący),
drugi (`apetyczny, smaczny, smakowity, wyborny, wyśmienity...` — „dobry" = smaczny), trzeci (`porządny,
rzetelny, solidny...` plus długa lista pojęć podrzędnych/nadrzędnych o jakości). **Pole `znaczenie` w tym
tezaurusie to zawsze `"-"`** (placeholder, nie opisowa etykieta sensu) — rozróżnienie, KTÓRY sens pasuje
do kontekstu, pozostaje po stronie czytającego (człowieka albo dalszej heurystyki), tezaurus nie nazywa
sensów, tylko je grupuje.

**3. Słowo z polskimi znakami diakrytycznymi — struktura hiperonim/hiponim**
```
tezaurus dziecko
```
Wynik próby: rozbudowana struktura z jawnymi etykietami `(pojęcie podrzędne)` (np. „berbeć", „bobas",
„niemowlę" jako węższe kategorie dziecka wg wieku) **i** `(pojęcie nadrzędne)` (np. „człowiek", „istota
ludzka" jako szersza kategoria, do której dziecko należy) — potwierdza, że `mythes-pl` to nie płaski
słownik synonimów, tylko struktura zbliżona do WordNetu z jawnie oznaczonymi relacjami hierarchii pojęć.

**4. Słowo nieobecne w słowniku**
```
tezaurus xyzzynieistniejeslowo
```
Wynik próby: `brak w tezaurusie: xyzzynieistniejeslowo (podaj forme podstawowa, np. mianownik l.poj.)`,
**kod wyjścia 1** — czytelny komunikat od razu sugerujący najczęstszą przyczynę (forma nie podstawowa),
nie tylko „nie znaleziono".

**5. ⚠️ Krytyczna pułapka potwierdzona testem: tylko forma podstawowa (mianownik liczby pojedynczej)**
```
tezaurus domu       # dopełniacz — BŁĄD
tezaurus dom        # mianownik — DZIAŁA
```
Wynik próby: `domu` → `brak w tezaurusie: domu (podaj forme podstawowa...)`, **kod wyjścia 1**; `dom` →
pełny, bogaty wynik z wieloma sensami („dom" jako budynek, jako miejsce zamieszkania, jako mieszkanie —
trzy osobne grupy synonimów). **To najważniejsza praktyczna zasada pracy z tym narzędziem**: `tezaurus`
**nie odmienia ani nie lematyzuje** słowa wejściowego — jeśli tekst źródłowy zawiera słowo w formie
odmienionej (co w języku polskim jest regułą, nie wyjątkiem), musisz najpierw sprowadzić je do formy
podstawowej (mianownik l.poj. dla rzeczowników, bezokolicznik dla czasowników) **samodzielnie**, zanim
przekażesz je do `tezaurus`. Przy automatycznym przetwarzaniu całego tekstu (nie pojedynczego, ręcznie
dobranego słowa) połącz z lematyzatorem `spaCy pl_core_news_lg`/`Stanza` ze skillu `python-nlp-pl` —
lematyzacja da formę podstawową, którą dopiero wtedy warto przekazać do `tezaurus`.

**6. Słowa nadużywane w tekstach reklamowych — realne przykłady**
```
tezaurus innowacyjny
tezaurus nowoczesny
```
Wynik próby: `innowacyjny` → `niekonwencjonalny, nietradycyjny, nowatorski, nowy, odkrywczy, oryginalny,
pionierski, prekursorski, śmiały` — dziewięć gotowych zamienników do rotacji w tekstach, gdzie to słowo
powtarza się zbyt często. `nowoczesny` → **dwie osobne grupy**: `dzisiejszy, współczesny` (sens neutralny)
oraz osobno `nowomodny` (sens z lekkim, potocznym zabarwieniem, bliższym „modny na chwilę" niż
„nowoczesny" w sensie technologicznym) — dobra ilustracja, dlaczego warto przejrzeć **wszystkie** zwrócone
grupy przed wyborem zamiennika, nie tylko pierwszy wynik z listy.

**7. ⚠️ Pułapka potwierdzona testem: `--jezyk` inny niż `pl` powoduje nieobsłużony wyjątek**
```
echo "tekst" | dziel-wyrazy - --jezyk en --widoczne
```
Wynik próby: **nieobsłużony wyjątek Node.js** `en.wasm not found` i pełny stos wywołań zamiast czytelnego
komunikatu błędu — na serwerze zainstalowany jest **wyłącznie wzorzec dzielenia dla języka polskiego**
(`pl.wasm`), mimo że flaga `--jezyk` sugeruje obsługę wielojęzyczną. Nie używaj `--jezyk` z wartością inną
niż `pl` na tym serwerze — potraktuj to jako narzędzie **jednojęzyczne** w praktyce, niezależnie od
pozornej elastyczności flagi w `--help`.

**8. Puste wejście — brak awarii**
```
printf "" | dziel-wyrazy - --widoczne
```
Wynik próby: **kod wyjścia 0**, brak wyjścia (poprawne zachowanie „nic na wejściu, nic na wyjściu", bez
błędu) — bezpieczne do wpięcia w skrypt wsadowy przetwarzający listę plików, z których część może być
pusta.

**9. Tekst z liczbami, znakami specjalnymi i interpunkcją**
```
echo "Cena: 1234567,89 zl za sztuke - promocja!!!" | dziel-wyrazy - --widoczne --min 8
```
Wynik próby: `Cena: 1234567,89 zl za sztuke - pro-mo-cja!!!` — liczba `1234567,89` **nietknięta** (dzielenie
dotyczy tylko wyrazów, nie ciągów cyfr), krótkie słowa (`zl`, `sztuke` — 6 znaków) pominięte zgodnie z
`--min 8`, a `promocja` (dokładnie 8 znaków) **podzielone** — próg `--min` jest **włącznie** (słowo o
długości dokładnie równej podanej wartości już kwalifikuje się do podziału), a interpunkcja na końcu słowa
(`!!!`) pozostaje doklejona po ostatniej sylabie bez zakłócenia podziału.

## 3a. Jakość wyniku – czego pilnować (sprawdzone 01.10.2026)

### dziel-wyrazy

Program (Hyphenopoly, wzorce polskie, `--min 6` = krótsze wyrazy bez podziału) dzieli poprawnie
typowe słownictwo: `przed-się-bior-stwo`, `nie-prze-wi-dzia-nych`, `in-ter-na-cjo-na-li-za-cyj-nych`,
`dżdżow-ni-ca`. Pomija zawartość `script`, `style`, `pre`, `code`, `textarea` i atrybuty znaczników
(`href` nietknięty). **Nie rozpoznaje** jednak adresów, e-maili ani nazw własnych w zwykłym tekście:

| Wejście | Wynik `--widoczne` | Problem |
|---|---|---|
| `https://danaco.pl/oferta-specjalna` | `https://da-na-co.pl/oferta-​specjalna` | dywiz miękki i spacja zerowej szerokości (U+200B) w adresie – skopiowany adres przestaje działać |
| `biuro@danaco.pl` | `biuro@da-na-co.pl` | jw. |
| `Danaco` | `Da-na-co` | marka dzielona – zwykle niepożądane |
| `zmarznąć` | `zmar-z-nąć` | jednoliterowa cząstka między dywizami – brzydki podział |

Naprawa po podziale: `references/popraw_dzielenie.py` usuwa U+00AD i U+200B z adresów WWW, e-maili i
nazw z listy `NAZWY`:
```bash
dziel-wyrazy strona.html > strona-dz.html
python3 references/popraw_dzielenie.py strona-dz.html > strona-gotowa.html
```
Sprawdzone: po poprawce adresy `https://danaco.pl/oferta-specjalna` i `biuro@danaco.pl` są czyste,
`Danaco Nexus` niedzielone, reszta tekstu zachowała podziały. Zasady typografii polskiej przy
przenoszeniu: nie zostawiaj jednej litery na końcu ani początku wiersza, nie przenoś skrótów, liczb
z jednostkami, numerów dokumentów; w nagłówkach i krótkich wierszach nie dziel wcale (`hyphens:
manual` w CSS + brak U+00AD w tych elementach). Do składu PDF z HTML (vivliostyle, pagedjs-cli)
dziel-wyrazy jest konieczne – Chromium nie dzieli polskich wyrazów sam (skill `vivliostyle`, sekcja 4a).

### tezaurus

Słownik OpenOffice (mythes-pl) zwraca grupy, w których obok synonimów są **pojęcia podrzędne**
(oznaczone `(pojęcie podrzędne)`) i słowa z kwalifikatorami rejestru: `(pot.)`, `(przestarz.)`,
`(żart.)`. Sprawdzone dla „piękny”: `cacy (pot.)`, `gładki (przestarz.)`, `niczego sobie (żart.)`,
a dalej `baśniowy`, `tajemniczy`, `mistrzowski` – to nie są zamienniki w każdym kontekście. Zasady:
- do tekstu firmowego bierz tylko słowa bez kwalifikatorów; pojęcia podrzędne traktuj jako
  inspirację do konkretu, nie zamiennik;
- podawaj formę podstawową i małą literą nie trzeba (`Oferta` działa), ale forma odmieniona nie
  (`ofertę` → `brak w tezaurusie: … podaj forme podstawowa`, kod 0 – w skryptach sprawdzaj treść);
- frazy wielowyrazowe (`zwrot pieniędzy`) nie są obsługiwane;
- zamiennik wstaw w odpowiedniej formie (`odmiana` – skill `copy-slowo`) i sprawdź łączliwość
  (`kolokacje`). Bogatsze, rankowane synonimy z częstością: `synonimy` (skill `copy-slowo`).

## 4. Jakość, wydajność, pułapki całej paczki

- **Forma podstawowa jako wymóg `tezaurus`** (sekcja 3, przepis 5) — najczęstsza przyczyna „braku wyniku"
  przy pierwszym kontakcie z narzędziem; zawsze pierwsze podejrzenie przy błędzie „brak w tezaurusie".
- **`--widoczne` w `dziel-wyrazy` tylko do podglądu** — nigdy nie zostawiaj tego trybu w tekście
  trafiającym na produkcję (stronę, dokument), bo widoczne łączniki `-` pojawią się w środku słów zawsze,
  nie tylko przy realnym łamaniu wiersza — to zepsuje tekst wizualnie w miejscach, gdzie podział nie jest
  potrzebny.
- **`dziel-wyrazy --min`** — dobór progu to kompromis: zbyt niski wstawia niepotrzebnie dużo łączników
  (nieznaczny narzut na rozmiar pliku tekstowego/HTML, bez wpływu wizualnego, jeśli renderowany poprawnie),
  zbyt wysoki nie rozwiąże problemu bardzo długich, ale nie **najdłuższych** słów w danym tekście — dobierz
  empirycznie do rzeczywistej szerokości docelowej kolumny.
- **Rejestr stylistyczny synonimów w `tezaurus`** (sekcja 3, przepis 1) — etykiety `(przestarz.)`,
  `(książk.)`, `(pot.)`, `(żart.)`, `(nadużyw.)` niosą istotną informację o pasowaniu do tonu tekstu;
  automatyczna podmiana słowa na pierwszy z brzegu synonim bez sprawdzenia tych etykiet może wprowadzić
  niepożądany ton (potoczny/archaiczny/żartobliwy) do formalnego tekstu klienta.
- **Pojęcia podrzędne/nadrzędne to nie zawsze bezpośrednie zamienniki** (sekcja 3, przepisy 1, 3) —
  hiponim jest węższy znaczeniowo (np. „berbeć" to konkretnie małe dziecko, nie każde dziecko), podmiana
  „w ciemno" bez zrozumienia relacji może zmienić sens zdania, nie tylko jego brzmienie.
- **Wydajność:** oba narzędzia — pojedyncze milisekundy do niskich dziesiątek milisekund na typowy akapit/
  pojedyncze słowo; żadne nie kwalifikuje się jako obciążające zasoby serwera nawet przy wielokrotnym
  wywołaniu w pętli po wielu słowach/akapitach.
- **`--jezyk` w `dziel-wyrazy` — tylko `pl` faktycznie działa** (sekcja 2, przepis 7) — nieobsłużony
  wyjątek przy innej wartości; nie polegaj na tej fladze jako na realnej obsłudze wielojęzycznej bez
  wcześniejszego sprawdzenia, które wzorce `.wasm` są zainstalowane na serwerze.
- **Próg `--min` jest włącznie** (sekcja 2, przepis 9) — słowo o długości dokładnie równej podanej
  wartości już się kwalifikuje do podziału, nie tylko dłuższe.
- **Liczby i interpunkcja nietknięte** (sekcja 2, przepis 9) — `dziel-wyrazy` rozpoznaje granice wyrazów
  poprawnie nawet w tekście z cenami/datami/interpunkcją, bez potrzeby wstępnego oczyszczania tekstu.

## 5. Łączenie z innymi programami i weryfikacja wyniku

- **Pełny potok redakcyjny tekstu polskiego:** tekst źródłowy → `hunspell`/`languagetool-server` (kontrola
  pisowni i gramatyki, skille osobne) → `tezaurus` (ręczny dobór synonimów dla powtarzających się słów,
  ewentualnie po lematyzacji przez `python-nlp-pl` przy przetwarzaniu automatycznym) → `dziel-wyrazy` jako
  **ostatni krok** przed składem/publikacją (dzielenie ma sens dopiero na finalnym tekście, nie roboczym,
  bo dalsza edycja tekstu unieważnia wstawione łączniki w zmienionych miejscach).
- **Skład dokumentu z wąskimi kolumnami:** `dziel-wyrazy plik.html` → HTML z wstawionymi U+00AD →
  `vivliostyle`/`weasyprint`/`scribus` (skille osobne) do finalnego PDF — silniki składu CSS/DTP honorują
  U+00AD jako podpowiedź miejsca podziału automatycznie, bez dodatkowej konfiguracji.
- **Weryfikacja wyniku `dziel-wyrazy`:** `cat -A plik.txt` albo `hexdump -C` do potwierdzenia obecności
  bajtów `C2 AD` (U+00AD w UTF-8) w oczekiwanych miejscach; wizualny podgląd w przeglądarce/PDF przy wąskiej
  szerokości kolumny — dopiero rzeczywiste zawijanie tekstu pokaże, czy dzielenie faktycznie poprawiło
  skład, nie tylko czy łączniki zostały wstawione.
- **Weryfikacja wyniku `tezaurus --json`:** poprawność struktury JSON (`jq . plik.json`) przy dalszym
  programowym przetwarzaniu wielu słów naraz w skrypcie.
- **Automatyzacja doboru synonimów w skrypcie:** dla tekstu z wieloma powtórzeniami tego samego słowa —
  lematyzacja przez `python-nlp-pl` (spaCy) każdego wystąpienia → `tezaurus --json FORMA_PODSTAWOWA` per
  unikatowe słowo → ręczny albo heurystyczny wybór zamiennika z odpowiedniej grupy znaczeniowej (uważając
  na rejestr stylistyczny, sekcja 4) → podmiana w tekście z zachowaniem oryginalnej odmiany (liczby,
  przypadka) — to ostatni krok wymaga dodatkowej pracy, bo `tezaurus` zwraca formę podstawową synonimu, nie
  automatycznie odmienioną do kontekstu zdania.

## 6. Licencje

- **dziel-wyrazy**: wewnętrzny skrypt Danaco (`.mjs`) — algorytm dzielenia sylabowego oparty na regułach/
  bibliotece dzielenia polskiego tekstu (wzorce Knutha-Liang, standard używany też w LibreOffice/TeX dla
  języka polskiego); sam skrypt bez formalnej licencji redystrybucyjnej (narzędzie wewnętrzne serwera).
- **tezaurus**: dane słownikowe z **tezaurusa OpenOffice.org** (`mythes-pl`), licencja **LGPL** — użycie
  (w tym komercyjne) bez ograniczeń; przy redystrybucji **samych danych** słownikowych (nie wyników
  pojedynczych zapytań w tekście klienta) zachowaj notę licencyjną pakietu `mythes-pl`. Wyniki pojedynczych
  zapytań (lista synonimów wstawiona do tekstu reklamowego) nie niosą żadnych dodatkowych zobowiązań
  licencyjnych — to standardowe wykorzystanie słownika języka, analogiczne do sprawdzenia słowa w
  drukowanym tezaurusie leżącym na biurku redaktora, tylko szybsze i w pełni zautomatyzowane w skrypcie
  agenta pracującego nad tekstem klienta.

Żaden z dwóch programów nie zawiera modeli AI — czysto słownikowe/algorytmiczne narzędzia offline,
działające identycznie niezależnie od obciążenia serwera (w przeciwieństwie do narzędzi opartych na
headless Chromium z innych skilli tej partii), w pełni deterministyczne (to samo słowo/tekst wejściowy zawsze da identyczny wynik, bez losowości ani zależności od
kontekstu poza samym słownikiem/regułami językowymi) — przewidywalność cenna przy budowaniu powtarzalnych
skryptów redakcyjnych, gdzie wynik nie powinien się zmieniać między kolejnymi uruchomieniami na tych samych
danych.
