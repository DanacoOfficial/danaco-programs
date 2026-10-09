---
name: analiza-tresci-i-stron-www
description: "Trzy narzędzia analizy gotowej strony i tekstu — wykrywanie zepsutych odnośników rekurencyjnie w katalogu lub pod adresem (`linkinator`), drugi, niezależny od axe audyt dostępności WCAG 2.2 regułami IBM Equal Access (`achecker`), i statystyczna ekstrakcja fraz kluczowych z tekstu bez modelu, także po polsku (`yake`). Sięgaj po ten skill przy: „sprawdź, czy są zepsute linki przed publikacją\", „drugi, niezależny audyt dostępności obok axe/pa11y\", „szybkie słowa kluczowe z tekstu klienta do meta opisu\"."
license: linkinator, achecker, yake — wszystkie licencje wolne (odpowiednio Apache-2.0, Apache-2.0, MIT), bez ograniczeń komercyjnych.
---

# Analiza treści i stron WWW: linkinator, achecker, yake

## 1. Do czego służy ta paczka i kiedy sięgać

Trzy niezależne narzędzia analizy **gotowej** strony/tekstu (nie budowy ani optymalizacji) — każde
inną metodą i w innym zakresie:

| Narzędzie | Funkcja | Zakres |
|---|---|---|
| `linkinator` | Wykrywa zepsute odnośniki (404, błędy DNS/połączenia) rekurencyjnie | Katalog zbudowanej strony albo pojedynczy URL |
| `achecker` | Audyt dostępności WCAG 2.2 regułami IBM Equal Access | Plik HTML, katalog, URL |
| `yake` | Statystyczna ekstrakcja fraz kluczowych z tekstu (bez modelu ML) | Pojedynczy tekst/plik |

**Kiedy NIE używać i czym zastąpić:**
- Jedyny, kompleksowy audyt dostępności (nie „drugie zdanie") → `pa11y` (głębszy, dwa silniki
  htmlcs+axe naraz) jako podstawowy wybór; `achecker` jako **dodatkowa**, niezależna reguła (IBM
  Equal Access to inny zestaw reguł niż axe-core/HTML_CodeSniffer używane przez `pa11y`) — różne
  silniki łapią różne problemy, oba razem dają pełniejszy obraz niż jeden.
- Audyt wielu podstron naraz z jednego polecenia → `pa11y-ci` (patrz uzupełnienie do skilla `pa11y`)
  albo pętla powłoki wywołująca `achecker`/`pa11y` per URL z listy.
- Ogólna wydajność/SEO/Core Web Vitals (nie tylko linki/dostępność/słowa kluczowe) →
  `lighthouse`/`sitespeed.io`/`unlighthouse-ci`.
- Poważna analiza SEO fraz kluczowych po polsku z lematyzacją i osadzeniami semantycznymi (nie szybki
  szkic) → dedykowane środowisko lematyzacji polskiej/KeyBERT z modelem MMLW (poza zakresem tego
  skilla) — `yake` to metoda **czysto statystyczna** (częstość, pozycja, wielkość liter), bez
  rozumienia znaczenia słów.
- Sprawdzenie samej poprawności HTML (nie linków/dostępności) → `vnu` (Nu Html Checker, osobny skill).

**Zamienniki na serwerze:** `pa11y` (głębszy audyt WCAG pojedynczej strony), `lighthouse` (szerszy,
płytszy audyt ogólny), `lychee` (alternatywny sprawdzacz linków, inny silnik niż `linkinator`),
`vnu` (walidacja poprawności HTML).

## 2. Uruchamianie na serwerze Nexusa

```
linkinator --version   # 8.1.0
achecker --version     # w tej wersji brak dedykowanej flagi wersji — drukuje pełne Usage (patrz sekcja 4)
yake --version         # brak flagi --version (CLI oparte na Click sugeruje "--verbose") — patrz sekcja 5
```

Wszystkie trzy w `PATH` przez `/danaco-nexus/danaco-programs/bin/<nazwa>`. `linkinator` i `achecker` to pakiety
Node (dziedzina `kod/node`, `achecker` fizycznie w projekcie `web/kontrola-stron`), `yake` to
narzędzie Python (prawdopodobnie własne środowisko/wheel, wywoływane jako samodzielny skrypt).
Wszystkie trzy pracują lokalnie na plikach/katalogu roboczym; `linkinator`/`achecker` **mogą**
dodatkowo sprawdzać zewnętrzne adresy URL (sieć bezpośrednia) — do audytu **lokalnego** katalogu
strony (kontrola przed publikacją) sieć nie jest potrzebna.

## 3. linkinator — wykrywanie zepsutych odnośników

### Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `linkinator ŚCIEŻKA_LUB_URL` | Skan pojedynczej strony/pliku — sprawdza tylko linki **bezpośrednio** na niej, bez rekurencji. |
| `--recurse` | Śledzi znalezione wewnętrzne linki i skanuje je też — pełny obchód całej strony zbudowanej lokalnie. |
| `--format text\|csv\|json` | Format wyjścia (domyślnie czytelny tekst z drzewem). |
| `--skip WZORZEC` | Pomija adresy pasujące do wzorca (regex/podciąg) — do wykluczenia zewnętrznych domen niedostępnych w piaskownicy albo celowo pomijanych (np. `mailto:`, serwisy społecznościowe blokujące boty). |
| (kod wyjścia) | `0` gdy wszystkie linki OK, `1` gdy wykryto choć jeden zepsuty — gotowa bramka CI. |

### Przepisy przetestowane

Strona testowa: `site/index.html` (obraz bez alt, link do `o-nas.html`, link do nieistniejącego
`zepsuty.html`, link do celowo nieistniejącej zewnętrznej domeny) + `site/o-nas.html` (poprawna,
linkuje z powrotem do `index.html`).

**1. Skan rekurencyjny całego katalogu.**
```bash
linkinator site --recurse
```
Wynik próby: **29 ms**, wykryto **4 zepsute linki** na 8 sprawdzonych (licząc każde wystąpienie z
osobnym rodzicem — `zepsuty.html` i zewnętrzna domena pojawiają się po **dwa razy**, bo są linkowane
zarówno z `site` jak i z `site/index.html` w trakcie rekurencji). Status `[0]` dla zewnętrznej domeny
= błąd **DNS/połączenia** (nie HTTP), odróżnij od `[404]` = serwer odpowiedział, ale zasobu nie ma.

**2. Format CSV do dalszego przetwarzania/raportu.**
```bash
linkinator site --recurse --format csv
```
Wynik: nagłówek `url,status,state,parent,failureDetails` + wiersz na każdy sprawdzony link — gotowe
do wczytania przez `csvw2sqlite`/arkusz kalkulacyjny do raportu dla klienta.

**3. Format JSON ze szczegółami (`displayText` = tekst kotwicy linku).**
```bash
linkinator site --recurse --format json
```
Wynik: obiekt `{"links": [...], "passed": false}` — pole `passed` to gotowa bramka boolowska bez
potrzeby liczenia wpisów `state: "BROKEN"` ręcznie; `displayText` (tam gdzie dostępne) pokazuje tekst
widoczny użytkownikowi na zepsutym linku — przydatne przy komunikowaniu problemu klientowi
(„odnośnik «Zewnętrzny zepsuty» prowadzi donikąd", nie tylko goły URL).

**4. Skan pojedynczego pliku bez rekurencji — zakres ograniczony do jego własnych linków.**
```bash
linkinator site/o-nas.html
```
Wynik: sprawdza **tylko** link do `index.html` widoczny w tym jednym pliku (kod wyjścia `0` — brak
problemów), nie schodzi dalej do linków wewnątrz `index.html`. Różnica względem `--recurse` (przepis
1) jest zasadnicza — bez tej flagi masz kontrolę **jednej** strony, z flagą **całej** struktury
osiągalnej z punktu startowego.

**5. Pomijanie wzorca (np. zewnętrznych domen niedostępnych w piaskownicy albo celowo wykluczonych z kontroli).**
```bash
linkinator site --recurse --skip "wzorzec-domeny"
```
Wynik próby: liczba zepsutych linków spadła z 4 do 2 (zniknęły oba wystąpienia dopasowanej domeny
zewnętrznej) — przydatne, gdy audyt ma celowo pominąć zewnętrzne serwisy (np. media społecznościowe
odrzucające żądania botów, dając fałszywe 403/429 niebędące realnym problemem strony klienta).

**6. Kod wyjścia jako bramka CI (sprawdzony bez maskowania przez potok).**
```bash
linkinator site --recurse >/dev/null 2>&1; echo $?    # 1 — są zepsute linki
linkinator site/o-nas.html >/dev/null 2>&1; echo $?    # 0 — strona bez problemów
```
Jak w innych narzędziach Node z tej rodziny skilli — **nigdy** nie sprawdzaj kodu wyjścia przez
potok (`| head`/`| tail`), zawsze bezpośrednio po wywołaniu bez pośrednika.

**7. Skan pod prawdziwym adresem URL (nie katalogiem lokalnym) — serwer testowy tymczasowy.**
```bash
python3 -m http.server 8899 --directory site &
linkinator http://127.0.0.1:8899/index.html --recurse
```
Wynik próby: **77 ms**, identyczny zestaw wyników co skan katalogu (przepis 1), tym razem z pełnymi
adresami `http://127.0.0.1:...` zamiast ścieżek plikowych. Przydatne, gdy strona wymaga faktycznego
serwera do poprawnego działania (routing po stronie serwera, ścieżki bezwzględne od `/`) — uruchom
lekki serwer statyczny tymczasowo na porcie lokalnym (`127.0.0.1`, nigdy port serwisowy produkcji),
zeskanuj, zatrzymaj serwer. Ten sam wzorzec „serwer tymczasowy na czas kontroli" jak w innych
skillach dotyczących lokalnych podglądów (`histoire`/`ladle` w skillu
`narzedzia-systemu-projektowego-web`).

## 4. achecker — audyt dostępności WCAG (IBM Equal Access)

### Opcje istotne w praktyce

**Kluczowe odkrycie potwierdzone testem: flagi konfiguracyjne NIE działają jako argumenty wiersza
poleceń w tej instalacji** — mimo że `--help` je wymienia i sugeruje, że „specifying the flags here
will override" ustawienia z pliku, każda próba przekazania `--outputFormat`/`--outputFolder` (ze
spacją **i** ze znakiem `=`) skutkowała tym, że `achecker` **po cichu ignorował** żądany skan i
zamiast tego wypisywał ponownie tekst pomocy, bez żadnego komunikatu błędu tłumaczącego dlaczego.
**Jedyny potwierdzony działający sposób konfiguracji**: plik `.achecker.yml` w katalogu roboczym:

```yaml
outputFormat:
  - json
outputFolder: raport-json
```

Z takim plikiem obecnym w katalogu, samo `achecker plik.html` (bez żadnych dodatkowych flag)
poprawnie wygenerowało **dwa** pliki: `raport-json/<pełna-ścieżka-bezwzględna-wejścia>.json`
(pojedynczy raport strony — zwróć uwagę, że ścieżka wyjściowa **odtwarza całą bezwzględną ścieżkę
wejścia** jako podkatalogi, nie tylko nazwę pliku) oraz `raport-json/summary_<znacznik-czasu>.json`
(podsumowanie zbiorcze). **Do jakiejkolwiek konfiguracji wykraczającej poza domyślny raport tekstowy
na stdout, zawsze najpierw zapisz `.achecker.yml`, nie próbuj flag CLI.**

| Pole `.achecker.yml` | Działanie |
|---|---|
| `outputFormat: [json, csv, xlsx, html]` | Formaty raportu do zapisania na dysk (można kilka naraz). |
| `outputFolder` | Katalog docelowy raportów. |
| `failLevels: [violation, potentialviolation, ...]` | Które poziomy liczą się jako niepowodzenie (kod wyjścia). |
| `reportLevels` | Które poziomy trafiają do raportu (domyślnie prawdopodobnie szerzej niż `failLevels`). |
| `policies` | Lista polityk/zestawów reguł (`achecker archives` wypisuje dostępne identyfikatory). |

### Przepisy przetestowane

**1. Audyt domyślny (stdout) na stronie z celowymi naruszeniami.**
```bash
achecker site/index.html
```
Wynik próby: **0,99 s**. Wykryte, konkretne problemy na testowej stronie (obraz bez `alt`, brak
`lang` na `<html>`, `<input>` bez powiązanej etykiety, treść poza landmarkiem ARIA, potencjalny brak
przycisku submit, **policzony kontrast tekstu 1,36:1** oznaczony jako niespełniający WCAG AA dla
tekstu 16px/400 — narzędzie **faktycznie oblicza** rzeczywisty współczynnik kontrastu z podanych
kolorów, nie tylko sygnalizuje „sprawdź ręcznie"). Podsumowanie `0 of 1 passed.` na końcu. Każdy wpis
ma `XPath` (dokładna lokalizacja w drzewie DOM) i link `Help` do pełnego wyjaśnienia reguły — gotowe
do wklejenia do raportu dla klienta bez dalszej obróbki.

**2. Kontrola na stronie bez celowych naruszeń wizualnych (o-nas.html) — inne, mniej oczywiste problemy.**
```bash
achecker site/o-nas.html
```
Wynik: mimo braku oczywistych błędów (obraz, formularz, kontrast) narzędzie i tak znalazło **dwa**
problemy strukturalne: brak sposobu na ominięcie powtarzalnych bloków (skip-link/landmark „main") i
nagłówek `<h1>` poza jakimkolwiek landmarkiem ARIA. **Wniosek praktyczny**: nawet prosta,
„czysta wizualnie" strona regularnie potyka się o wymogi struktury semantycznej (landmarki
`<main>`/`<nav>`/`<header>`) — dobra przypominajka, żeby szkielet HTML **każdej** strony marki
zawierał podstawowe landmarki ARIA/HTML5 od samego początku, nie dopiero jako poprawka po audycie.

**3. Raport JSON zapisany na dysk (poprawna metoda przez `.achecker.yml`, nie flagi CLI).**
```bash
cat > .achecker.yml << 'EOF'
outputFormat:
  - json
outputFolder: raport-json
EOF
mkdir -p raport-json
achecker site/index.html
```
Wynik: potwierdzone powstanie `raport-json/summary_2026-09-28T13-21-21.163Z.json` i pełnej ścieżki
JSON per plik — do dalszego przetwarzania programowego (np. zliczenia `violation` vs
`potentialviolation` w skrypcie agenta) zamiast parsowania tekstu ze stdout.

**4. Lista dostępnych zestawów reguł (archiwów/polityk) przed wyborem konkretnego standardu.**
```bash
achecker archives
```
Wynik próby: pełna lista wdrożeń reguł IBM Equal Access z datami, każde z pięcioma politykami do
wyboru: `IBM_Accessibility` (najnowszy standard IBM 7.3), `IBM_Accessibility_next` (wersja
rozwojowa), `WCAG_2_2`, `WCAG_2_1`, `WCAG_2_0` (poziomy A+AA każdego). Domyślnie `achecker` używa
najnowszego wdrożenia (`latest`) z najszerszym zestawem `IBM_Accessibility` — dla audytu **ściśle**
pod kątem zgodności z konkretną wersją WCAG (np. wymóg formalny „WCAG 2.1 AA" w umowie z klientem,
nie najnowszy/najszerszy standard IBM) ustaw w `.achecker.yml`: `policies: [WCAG_2_1]`, żeby
raport nie zawierał dodatkowych reguł IBM wykraczających poza formalny wymóg kontraktowy.

## 5. yake — ekstrakcja fraz kluczowych

### Opcje istotne w praktyce

```
yake [-ti TEKST | -i PLIK] -l JĘZYK -n ROZMIAR_NGRAMU -t LICZBA_FRAZ [opcje deduplikacji/lematyzacji]
```

| Opcja | Działanie |
|---|---|
| `-ti, --text_input TEKST` | Tekst wprost w cudzysłowie (do krótkich fragmentów/testów). |
| `-i, --input_file PLIK` | Tekst z pliku (do dłuższych treści — artykułów, opisów produktów). |
| `-l, --language KOD` | Język (`pl`, `en`, ...) — steruje listą słów stopu używaną do odrzucania nieistotnych fraz. |
| `-n, --ngram_size N` | Maksymalny rozmiar frazy w słowach (2–3 to typowy, użyteczny zakres dla meta opisów). |
| `-t, --top N` | Liczba zwracanych fraz (posortowanych wg score YAKE — niżej = lepiej w wewnętrznej skali, ale CLI od razu zwraca gotową posortowaną listę). |
| `-df, --dedup_func leve\|jaro\|seqm` | Metoda wykrywania podobnych/zduplikowanych fraz do odfiltrowania. |
| `-dl, --dedup_lim FLOAT` | Próg podobieństwa dla deduplikacji — niżej = bardziej agresywne odrzucanie podobnych fraz. |
| `-ws, --window_size N` | Rozmiar okna kontekstowego przy liczeniu koincydencji słów. |
| `--lemmatize/--no-lemmatize`, `--lemmatizer spacy\|nltk` | Lematyzacja przed ekstrakcją (redukcja odmian do formy podstawowej) — **do przetestowania osobno dla polskiego**, jakość lematyzatora dla PL bywa ograniczona w ogólnych bibliotekach nietrenowanych specjalnie pod polską fleksję. |

**Brak flag `--version` i formatu wyjścia strukturalnego** — potwierdzone testem: `--json`/`-f json`
**nie istnieją** w tej wersji CLI. Jedyny format wyjścia to czytelna tabela tekstowa (nagłówek
`keyword`, separator kresek, jedna fraza na wiersz) — do użycia programowego **pomiń pierwsze dwie
linie** (nagłówek + separator) i czytaj resztę jako listę fraz, jedna na wiersz.

### Przepisy przetestowane

**1. Frazy z krótkiego tekstu wprost, dwuwyrazowe, 8 najlepszych.**
```bash
yake -ti 'Pełna księgowość dla spółek. Prowadzimy pełną księgowość, kadry i płace dla małych i średnich firm w całej Polsce.' -l pl -n 2 -t 8
```
Wynik próby: `Pelna ksiegowosc`, `calej Polsce`, `spolek`, `Prowadzimy pelna`, `Pelna`, `ksiegowosc`,
`Polsce`, `Prowadzimy` — mieszanka dwuwyrazowych fraz i pojedynczych słów w jednej posortowanej
liście (YAKE nie ogranicza się do zwracania tylko najdłuższych n-gramów; krótsze podfrazy/pojedyncze
słowa też konkurują o miejsce w rankingu, jeśli statystycznie wypadają dobrze).

**2. Frazy z pliku, trigramy, więcej wyników.**
```bash
yake -i tekst.txt -l pl -n 3 -t 10
```
Wynik: `Agencja Danaco projektuje`, `Danaco projektuje strony`, `projektuje strony internetowe`,
`Agencja Danaco`, `systemy dla firm`... — sensowny szkic fraz kluczowych z akapitu opisowego o
firmie, gotowy jako **punkt startowy** do meta opisu/tagów, nie do bezpośredniej publikacji bez
przeglądu redaktora (zgodnie z zastrzeżeniem rejestru — do poważnej pracy SEO potrzebna
lematyzacja/embeddingi).

**3. Ten sam tekst z błędnie dobranym językiem (`en` zamiast `pl`) — wpływ na wynik.**
```bash
yake -i tekst.txt -l en -n 2 -t 8
```
Wynik: wciąż sensowne frazy rzeczownikowe (`Agencja Danaco`, `strony internetowe`), ale **inny**
ranking niż przy `-l pl` — lista angielskich słów stopu nie rozpoznaje polskich spójników/przyimków
(„dla", „i", „w") jako nieistotnych tak samo trafnie jak polska lista, co przy dłuższych/bardziej
złożonych zdaniach może przepuszczać więcej „szumu" do wyników. **Zawsze ustawiaj `-l pl` jawnie dla
treści polskich** — nie polegaj na domyślnym języku narzędzia.

**4. Próg deduplikacji `-dl` — kiedy faktycznie zmienia wynik.**
```bash
yake -i tekst.txt -l pl -n 2 -t 15 -dl 0.9    # domyślny, mniej agresywny
yake -i tekst.txt -l pl -n 2 -t 15 -dl 0.3    # agresywna deduplikacja podobieństw
```
Wynik próby: na tym konkretnym tekście (jeden akapit, mało powtórzeń) **obie wartości dały identyczną
listę 15 fraz** — na materiale bez bliskich duplikatów semantycznych próg deduplikacji nie ma czego
odfiltrować. Efekt progu jest widoczny dopiero na tekstach z **powtarzającymi się/nakładającymi się
frazami** — dokładnie jak w przepisie 1 tej sekcji, gdzie krótki tekst z powtórzonym „pełną
księgowość" wygenerował blisko powiązane kandydatury (`Pelna ksiegowosc`, `Prowadzimy pelna`,
`Pelna` osobno) — na takim materiale niższe `-dl` (bardziej agresywne, np. 0,3–0,5) realnie
zredukowałoby listę do mniejszej liczby, mniej powtarzalnych fraz. **Wniosek**: nie dostrajaj `-dl`
„na wszelki wypadek" dla każdego tekstu — sprawdź najpierw wynik domyślny; dostrajaj tylko, gdy
lista faktycznie zawiera oczywiste, bliskie duplikaty tej samej frazy bazowej.

## 5a. Interpretacja wyników i pułapki (sprawdzone 02.10.2026)

Lokalny sklep testowy na `127.0.0.1:17010/sklep/` (3 strony listy, 25 produktów, strona p7
usunięta — 404, `robots.txt` blokuje p2).

**linkinator — zakres rekurencji zależy od adresu startowego:**

| Start | Sprawdzonych linków | Wynik |
|---|---|---|
| `…/sklep/strona1.html --recurse` | 12 | nie wszedł na strona2/3 — rekurencja tylko pod ścieżką startową |
| `…/sklep/ --recurse` | 29 | wszystkie strony i produkty; `BROKEN: p7.html 404`, kod wyjścia 1 |

Startuj od katalogu lub korzenia serwisu (z końcowym `/`). linkinator **nie respektuje
robots.txt** (p2 sprawdzony jako OK) — na cudzych serwisach ogranicz zakres `--skip` i tempo
`--concurrency`. Zewnętrzne serwisy często odpowiadają 403/429 botom — to nie zawsze zepsuty link;
oceniaj ręcznie lub pomiń wzorcem i opisz w raporcie. Do raportu dla klienta: `--format JSON`
→ lista `BROKEN` z `parent` (na której stronie poprawić link).

**achecker — poziomy i kod wyjścia:**

| Strona | Wynik |
|---|---|
| zła (obraz bez `alt`, brak landmarków) | `violation`: `img_alt_valid` („The image has neither an accessible name…”), `aria_content_in_landmark`, `skip_main_exists`; `0 of 1 passed` |
| formularz z etykietami `<label for>` | tylko `potentialviolation` („Verify there is a way to bypass blocks…”) — **kod wyjścia i tak 1** |

Kod wyjścia achecker nie odróżnia naruszeń od ostrzeżeń do ręcznej weryfikacji — w bramce CI
licz w raporcie JSON pozycje z poziomem `violation` (a `potentialviolation`/`recommendation`
przekaż do przeglądu). Priorytet napraw: najpierw brak tekstu alternatywnego, etykiet pól,
kontrastu i nazw przycisków (blokują użytkowników czytników ekranu i klawiatury), potem
struktura (landmarki, nagłówki, link „przejdź do treści”). Automat znajduje część problemów
WCAG — obsługi klawiaturą, sensu tekstu alternatywnego i kolejności czytania nie oceni.

**yake — polski tekst bez lematyzacji:**

```bash
yake -ti "Oferujemy kubki ceramiczne z nadrukiem. Kubek ceramiczny z logo firmy to dobry prezent. Kubków ceramicznych mamy ponad sto wzorów…" -l pl -n 2 -t 6
# Oferujemy kubki | Oferujemy | nadrukiem | kubki ceramiczne | ceramiczne | dobry prezent
```

Formy „kubki / Kubek / Kubków” liczone są jako różne słowa, a czasownik „Oferujemy” trafia na
szczyt; `--lemmatize` nie zmienił wyniku (brak polskiego modelu lematyzacji). Wynik yake dla
polskiego traktuj jako surową listę kandydatów do ręcznego wyboru, nie gotowe słowa kluczowe
SEO; do analizy frekwencji fraz w wielu tekstach lepiej policzyć n-gramy po normalizacji
(`duckdb`/`python-dane`) albo użyć modelu językowego.

## 6. Jakość studyjna, wydajność, limity, pułapki — zbiorczo

- **Wydajność**: wszystkie trzy narzędzia to operacje rzędu **dziesiątek milisekund do ~1 sekundy**
  dla typowych stron/tekstów testowych — bez potrzeby `nice`/`timeout`; dla `linkinator`/`achecker`
  na **prawdziwej, wielostronicowej** witrynie z `--recurse` czas rośnie z liczbą podstron i
  zewnętrznych linków (zwłaszcza gdy zewnętrzne domeny odpowiadają wolno albo w ogóle — timeout per
  link się sumuje), warto rozważyć limit czasu całego zadania z odpowiednim zapasem.
- **Największa pułapka tej paczki**: konfiguracja `achecker` przez flagi CLI **wygląda** jak powinna
  działać (opisana w `--help`), ale **nie działa** w praktyce — zawsze używaj `.achecker.yml` do
  czegokolwiek poza domyślnym raportem tekstowym na stdout (sekcja 4).
  - **Nigdy nie sprawdzaj kodu wyjścia `linkinator` przez potok** (`| head`) — maskuje prawdziwy wynik,
    ten sam wzorzec błędu co w `svglint` (skill `generatory-i-kontrola-ikon-svg`) — to powtarzający
  się, ogólny wzorzec pułapki w narzędziach Node na tym serwerze, wart zapamiętania raz na zawsze.
- **`yake` nie ma trybu JSON** — parsuj tabelę tekstową (pomiń dwie pierwsze linie), jeśli potrzebny
  wynik programowy.
- **Poziom studyjny**: dla realnego audytu dostępności strony klienta zawsze uruchamiaj **oba**,
  `achecker` i `pa11y` (inny silnik reguł) — różnice w wykrytych problemach między nimi są
  normalne i oczekiwane (różne zestawy reguł, różne interpretacje niektórych wymogów WCAG), nie
  oznaczają błędu żadnego z narzędzi; zestaw sumaryczny obu daje pełniejszy obraz niż poleganie na
  jednym. Dla `linkinator` na stronie produkcyjnej klienta zawsze rozważ `--skip` dla znanych,
  celowo niedostępnych z serwera zasobów (social media z ochroną antybotową), żeby nie zaśmiecać
  raportu fałszywymi alarmami.

## 7. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch kontroli przed publikacją strony**: build strony (`vite`/statyczny eksport) → `vnu`
(poprawność HTML) → `linkinator dist --recurse` (zepsute linki) → `pa11y`/`achecker` (dostępność,
oba niezależnie) → `lighthouse`/`sitespeed.io` (wydajność/SEO ogólne) → dopiero wtedy publikacja.

**Łańcuch treści do meta opisu**: tekst źródłowy klienta → `yake -l pl -n 2 -t 10` (szkic fraz) →
przegląd redaktora/copywritera → finalny meta opis/tagi wpisane ręcznie (yake to szkic, nie
gotowy tekst do publikacji bez przeglądu).

**Weryfikacja wyniku**:
- `linkinator DIR --recurse >/dev/null 2>&1; echo $?` — bramka 0/1 bez maskowania przez potok.
- `achecker plik.html` — sprawdź linię `N of M passed.` na końcu wyjścia jako szybką bramkę tekstową,
  albo parsuj JSON z `.achecker.yml` (`policies`/`failLevels` dostosowane do progu akceptacji klienta).
- `yake` — brak automatycznej bramki (to narzędzie eksploracyjne/szkicowe, nie kontrola jakości z
  kodem wyjścia); wynik zawsze przechodzi przez przegląd człowieka przed publikacją.

## 8. Licencja

`linkinator` — **Apache License 2.0**. `achecker` (IBM Equal Access) — **Apache License 2.0**.
`yake` — **MIT (Creative Commons/MIT, w zależności od dystrybucji pakietu)**, projekt akademicki
(INESC TEC), wolny do użytku komercyjnego. Brak modeli AI (yake jest metodą czysto statystyczną, bez
sieci neuronowej), brak wymaganych kluczy API. `achecker`/`linkinator` mogą łączyć się z sięcią przy
audycie zewnętrznych URL — w piaskownicy tylko przez pośrednika na portach 80/443.
