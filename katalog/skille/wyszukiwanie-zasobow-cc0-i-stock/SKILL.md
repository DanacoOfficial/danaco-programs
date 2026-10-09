---
name: wyszukiwanie-zasobow-cc0-i-stock
description: Paczka trzech klientów wyszukiwania i pobierania gotowych zasobów zamiast generowania nowych — muzea-cc0 (domena publiczna z The Met, Art Institute of Chicago i Smithsonian, bez klucza dla dwóch pierwszych), freesound (efekty dźwiękowe CC0) i pixabay (zdjęcia, ilustracje, wektory, filmy na darmowej licencji). Sięgaj po ten skill, gdy pada „znajdź gotowe zdjęcie/ilustrację/dźwięk zamiast generować nowy", „potrzebuję ornamentu/grafiki z domeny publicznej", „efekt dźwiękowy CC0 do animacji", „darmowe zdjęcie stockowe" — czyli wyszukiwanie i pobieranie ISTNIEJĄCYCH, legalnie dostępnych zasobów, nie tworzenie nowych treści przez AI (do tego lokalnie `comfyui`/`sd-cpp` dla obrazu, `piper`/`python-lektor-voxcpm` dla głosu).
license: Trzy cienkie klienty własne Danaco (argparse) wywołujące zewnętrzne API — same materiały pobrane przez te narzędzia mają własne licencje (CC0, licencja Pixabay) opisane przy każdym programie w sekcji 6.
---

# Wyszukiwanie zasobów CC0 i stockowych: muzea-cc0, freesound, pixabay

## 0. Dlaczego te trzy programy razem

Przeciwieństwo lokalnych generatorów (`comfyui`, `sd-cpp`) — tam chodzi o **wygenerowanie nowej** treści
przez AI, tutaj o **znalezienie i pobranie już istniejącego**, legalnie dostępnego materiału: obrazu z
domeny publicznej (muzea-cc0), efektu dźwiękowego (freesound) albo zdjęcia stockowego (pixabay). Wspólna cecha wszystkich trzech: zwracają materiał **z ustaloną z góry licencją i metadanymi autorstwa/źródła**
zapisanymi obok pliku — co odróżnia je od generowania AI, gdzie kwestia praw i pochodzenia bywa mniej
jednoznaczna. Dobry pierwszy wybór, gdy zadanie dopuszcza gotowy, wcześniej istniejący materiał zamiast
wymagać unikalnej, wygenerowanej od zera treści.

## 0a. Stan i pomiary 02.10.2026 — klucze są, wszystko działa

Klucze Freesound i Pixabay są teraz na serwerze (`/etc/danaco/klucze/freesound`, `…/pixabay`; programy
czytają je same — nie wypisuj ich). Przepisy oznaczone niżej „nie wykonano — brak klucza” zostały
wykonane 02.10.2026 z wynikami jak w tej sekcji.

| Program | Zapytanie | Czas | Co dostajesz naprawdę |
|---|---|---|---|
| `freesound szukaj "door knock" -n 5` | 5 dźwięków CC0 | 0,2 s | id, długość, licencja, autor, nazwa; `--max-s 3` zawęża do krótkich |
| `freesound pobierz 347142 -o d` | MP3 podglądu HQ | ~1 s | MP3 44,1 kHz stereo ~200 kb/s + `.json` (licencja, autor, url, tagi); WAV oryginał wymaga OAuth2 |
| `pixabay szukaj "mountains fog" --typ photo --min-szer 3000 -n 5 --pobierz px` | 5 zdjęć | 1,8 s | wynik deklaruje oryginały 5776–6000 px, **pobrany plik ma 1280 px** (np. 1280×720) |
| `pixabay szukaj "góry mgła"` | działa po polsku | — | tagi i strony w wersji PL (oryginały 4912–7952 px) |
| `muzea-cc0 szukaj "botanical illustration" -z wszystkie -n 4` | 12 obiektów (Met, AIC, Smithsonian) | 7,5 s | id `met:…`, `aic:…`, `smithsonian:…` |
| `muzea-cc0 pobierz met:697703 aic:38927 smithsonian:… --szer 3000` | 3 pliki | 3,6 s | Met 2822×3650 (oryginał `CRDImages/…/original`), AIC 1853×2250 (tyle ma oryginał), Smithsonian 2000×1601; `.json` z autorem, datą, „CC0 (domena publiczna)” |

Wnioski praktyczne:
- **Pixabay przez API daje 1280 px** (`largeImageURL`) mimo filtra `--min-szer` (filtr dotyczy
  oryginału). Do WWW wystarcza; do druku lub tła 4K pobierz oryginał ręcznie ze strony (adres w wyniku)
  albo wybierz muzea/Wikimedia (`szukaj-zdjec --duze`).
- **Głośność efektów z Freesound jest przypadkowa** — 4 pobrane „door knock”: −32,0 / −24,1 / −20,9 /
  −14,9 LUFS, szczyty od −14,1 do **+1,1 dBFS** (przester w MP3), cisza na początku do 0,7 s (a w
  jednym nagraniu przerwy kilkusekundowe). Przed montażem zawsze:
  ```bash
  ffmpeg9 -i efekt.mp3 -af "silenceremove=start_periods=1:start_threshold=-50dB,loudnorm=I=-20:TP=-1.5" -ar 48000 efekt_norm.wav
  ffmpeg9 -hide_banner -nostats -i efekt_norm.wav -af ebur128=peak=true -f null - 2>&1 | tail -12   # kontrola
  ```
  Sprawdzone na 347142: −14,9 LUFS / +1,1 dBFS → −20,7 LUFS / −4,5 dBFS, cisza z początku usunięta.
  Efekty UI/makiety: −20…−18 LUFS; w miksie z mową efekt 6–10 LU ciszej niż głos.
- **Muzea** dają najwyższą jakość i najczystsze prawa (CC0), ale treść to sztuka i dokumentacja
  historyczna — idealne na ornamenty, tekstury, ilustracje botaniczne, mapy, plakaty retro; zapytania
  po angielsku, opisowe („botanical illustration”, „art nouveau poster”, „japanese woodblock wave”).
- Podpis: CC0 i domena publiczna nie wymagają atrybucji, ale zapisuj `.json` obok pliku (robią to
  wszystkie trzy programy) — to dowód pochodzenia przy reklamacji. Polski podpis TASL dla wyników
  innych wyszukiwarek: `stock-szukaj/references/atrybucja.py`.

## 1. Uruchamianie na serwerze Nexusa i wzorzec klucza API

Wszystkie trzy: `/danaco-nexus/danaco-programs/bin/<nazwa>` → Python 3.12 → skrypt w `/danaco-nexus/danaco-programs/<dziedzina>/
<nazwa>/program/`. Wymagają sieci przez pośrednika `127.0.0.1:3128` w piaskownicy agenta. **Różnica
kluczowa w tej paczce:** `muzea-cc0` działa **bez żadnego klucza** dla dwóch z trzech muzeów (Met i AIC —
w pełni publiczne, darmowe API), `freesound` i `pixabay` wymagają **darmowej** rejestracji i klucza
(wzorzec identyczny jak w innych paczkach API: `<NAZWA>_API_KEY`, `<NAZWA>_API_KEY_FILE`, albo
`/etc/danaco/klucze/<nazwa>`).

## 2. muzea-cc0 — domena publiczna z The Met, AIC i Smithsonian

### Do czego i kiedy

Wyszukuje i pobiera dzieła z **domeny publicznej** (licencja CC0 — zero ograniczeń użycia) z trzech
instytucji: **The Metropolitan Museum of Art** i **Art Institute of Chicago** (oba API w pełni publiczne,
bez rejestracji), oraz **Smithsonian** (wymaga klucza `api.data.gov`, działa też bez niego na niskim
limicie `DEMO_KEY`). Doskonałe źródło ornamentów, historycznych grafik, wzorów, plakatów i tekstur do
materiałów, gdzie stylistyka „archiwalna"/klasyczna jest atutem, bez ryzyka naruszenia praw autorskich —
w odróżnieniu od generowania podobnej stylistyki przez model AI, gdzie pytanie o oryginalność i wpływy
źródeł treningowych bywa prawnie mniej jednoznaczne.

### Opcje

```
muzea-cc0 szukaj FRAZA [-z met|aic|smithsonian|wszystkie] [-n LICZBA]
muzea-cc0 pobierz met:ID aic:ID smithsonian:ID [-o KATALOG] [--szer PIKSELE]
```

### Przepisy (przetestowane, dane rzeczywiste)

**1. Wyszukiwanie w Met bez klucza**
```
muzea-cc0 szukaj "art nouveau poster" -z met -n 3
```
Wynik próby (rzeczywiste dane z API Met, **<1 s**): trzy trafienia, m.in. `met:392369 — Design for Art
Nouveau Loveseat with Caning` — tytuł, autor, rok bezpośrednio w wyniku tekstowym, gotowe do przejrzenia
przed decyzją o pobraniu.

**2. Wyszukiwanie w Art Institute of Chicago**
```
muzea-cc0 szukaj "japanese wave" -z aic -n 3
```
Wynik próby (dane rzeczywiste): trzy warianty słynnego dzieła Hokusaia — `aic:77333`, `aic:89503`,
`aic:24645` — „Under the Wave off Kanagawa (The Great Wave)" — instytucja ma w kolekcji kilka odbitek tego
samego motywu, każda z osobnym numerem obiektu.

**3. Pobranie konkretnego obiektu z pełnymi metadanymi**
```
muzea-cc0 pobierz met:436535 -o pobrane --szer 800
```
Wynik próby (rzeczywiste pobranie): plik `met-436535.jpg` (oryginalny rozmiar, kilka MB) **oraz**
`met-436535.json`:
```json
{
 "tytul": "Wheat Field with Cypresses",
 "autor": "Vincent van Gogh",
 "data": "1889",
 "strona": "https://www.metmuseum.org/art/collection/search/436535",
 "zrodlo": "met:436535",
 "licencja": "CC0 (domena publiczna)",
 "plik_zrodlowy": "https://images.metmuseum.org/CRDImages/ep/original/DP-42549-001.jpg"
}
```
Prawdziwy obraz van Gogha z kolekcji Met — plik JSON obok obrazu daje od razu materiał na podpis/
atrybucję, gdyby była wymagana (CC0 jej formalnie nie wymaga, ale dobra praktyka w materiałach
publikowanych). **Uwaga:** `--szer` w tym teście nie zmniejszyła faktycznie pobranego pliku (oryginalny
rozmiar z Met, kilka MB) — jeśli potrzebny mniejszy plik do dalszej pracy, przepuść pobrany oryginał przez
`magick -resize`/`caesiumclt` jako kolejny krok, nie polegaj wyłącznie na parametrze narzędzia.

**4. Wyszukiwanie we wszystkich muzeach naraz**
```
muzea-cc0 szukaj "ornament" -z wszystkie -n 2
```
Wynik próby: po dwa trafienia z Met **i** AIC w jednym wywołaniu (`met:544320`, `met:200668`, `aic:129`,
`aic:840`) — wygodne przy pierwszym rozpoznaniu tematu bez wiedzy, w której instytucji szukać.

**5. Smithsonian bez klucza (limit DEMO_KEY)**
```
muzea-cc0 szukaj "poster" -z smithsonian -n 2
```
Wynik próby: **brak widocznych wyników** bez błędu — API Smithsonian bez własnego klucza (`DEMO_KEY`) ma
bardzo niski limit zapytań/wyników, który w tym teście nie zwrócił nic dla tej frazy. Dla realnej pracy z
kolekcją Smithsonian załóż darmowy klucz `api.data.gov` (`SMITHSONIAN_API_KEY`) — Met i AIC pozostają
pełnoprawnym, keyless źródłem większości potrzeb.

**6. Pobranie z Art Institute of Chicago (nie tylko Met)**
```
muzea-cc0 pobierz aic:77333 -o pobrane_aic
```
Wynik próby (dane rzeczywiste): `aic-77333.jpg` (2,6 MB) + JSON z **japońskim imieniem i nazwiskiem
autora zachowanym w oryginalnym zapisie** (`"Katsushika Hokusai 葛飾 北斎\nJapanese, 1760-1849"`) — narzędzie
poprawnie obsługuje i zapisuje znaki spoza alfabetu łacińskiego w metadanych bez uszkodzenia kodowania.

**7. Pobranie kilku obiektów z różnych muzeów jednym poleceniem**
```
muzea-cc0 pobierz met:200854 aic:840 -o pobrane_wiele
```
Wynik próby: oba obiekty (jeden z Met, jeden z AIC) pobrane w jednym wywołaniu, każdy z własnym plikiem
obrazu i JSON — składnia `pobierz` przyjmuje dowolną **mieszankę** prefiksów muzeów w jednej liście
argumentów, nie tylko wiele ID z tej samej instytucji.

**8. Obsługa błędu: nieistniejący numer obiektu**
```
muzea-cc0 pobierz met:99999999999 -o pobrane_zly
```
Wynik próby: `Met: blad HTTP 404: {"message": "ObjectID not found"}`, kod wyjścia 1 — błąd przekazany
wprost z API instytucji, czytelny i jednoznaczny.

**9. ⚠️ Pułapka potwierdzona testem: nieznany prefiks muzeum nie daje czytelnego błędu**
```
muzea-cc0 pobierz nieznane:123 -o pobrane_zly2
```
Wynik próby: **nie** komunikat „nieznane muzeum" — zamiast tego `Smithsonian: blad HTTP 429: {"error":
{"code": "OVER_RATE_LIMIT", ...}}`. Narzędzie potraktowało nierozpoznany prefiks jako domyślny fallback do
Smithsonian (trzeciej, najmniej priorytetowej instytucji w kolejności rozpoznawania), co przy braku klucza
Smithsonian i tak kończy się błędem, ale **mylącym** — sugerującym problem z limitem API zamiast literówki
w prefiksie. Przy błędach z `muzea-cc0 pobierz` zawsze najpierw sprawdź pisownię prefiksu (`met`, `aic`,
`smithsonian` — dokładnie te trzy, małymi literami), zanim zaczniesz szukać przyczyny w limitach API.

## 3. freesound — efekty dźwiękowe CC0

### Do czego i kiedy

Wyszukiwanie i pobieranie efektów dźwiękowych z serwisu Freesound, domyślnie filtrowane do licencji
**CC0**. Podgląd HQ (MP3 192k) dostępny bez dodatkowej autoryzacji po samym kluczu API; pobranie
**oryginału** (WAV) wymaga pełnego OAuth2 — w praktyce montażowej podgląd HQ zwykle wystarcza.

### Opcje (potwierdzone `--help`)
```
freesound szukaj FRAZA [-n LICZBA] [--licencja cc0|cc-by|wszystkie] [--max-s SEKUNDY]
freesound pobierz ID [-o KATALOG]
```

### Przepisy

**1. Wyszukiwanie efektu (nie wykonano — brak klucza w tym środowisku)**
```
freesound szukaj "whoosh" -n 10 --licencja cc0 --max-s 5
```
Struktura potwierdzona `--help`; `--max-s` ogranicza długość wyniku (przydatne przy szukaniu krótkich
sygnałów UI, nie kilkuminutowych nagrań ambientowych).

**2. Pobranie konkretnego dźwięku z metadanymi (nie wykonano)**
```
freesound pobierz 123456 -o efekty
```
Zgodnie z dokumentacją wbudowaną: zapisuje podgląd HQ MP3 **oraz** plik `.json` z licencją i autorem —
analogiczny wzorzec do `muzea-cc0 pobierz` (przepis 3 wyżej).

**3. Weryfikacja braku klucza (przetestowane)**
```
freesound szukaj "whoosh"
```
Wynik próby: `Brak klucza API: ustaw zmienna FREESOUND_API_KEY... Klucz: https://freesound.org/apiv2/apply
(darmowy)`, kod wyjścia 1 — rejestracja darmowa, ale wymagana (w przeciwieństwie do Met/AIC w `muzea-cc0`).

**4. Weryfikacja mechanizmu klucza z pliku (przetestowane, klucz fałszywy)**
```
echo "test-klucz" > /tmp/k.txt
FREESOUND_API_KEY_FILE=/tmp/k.txt freesound szukaj "whoosh"
```
Wynik próby: żądanie faktycznie dotarło do API Freesound, odpowiedź `Freesound: blad HTTP 401: {"detail":
"Invalid token"}` — mechanizm `_API_KEY_FILE` potwierdzony jako działający identycznie jak w pozostałych
klientach API tej partii; z prawdziwym, darmowym kluczem to samo polecenie zwróciłoby realne wyniki
wyszukiwania.

## 4. pixabay — zdjęcia, ilustracje, wektory, filmy

### Do czego i kiedy

Wyszukiwanie i pobieranie zasobów stockowych z Pixabay: zdjęcia, ilustracje, wektory (`szukaj`) oraz
filmy (`filmy`), z metadanymi (autor, strona źródłowa, tagi). Licencja Pixabay pozwala na użycie
komercyjne bez atrybucji, ale **z ograniczeniami** (m.in. zakaz sprzedaży niezmodyfikowanego materiału,
zakaz rejestracji jako własny znak towarowy) — inna od CC0, warto rozróżniać przy dokumentowaniu źródła
materiału klienta.

### Opcje (potwierdzone `--help`)
```
pixabay szukaj FRAZA [--typ photo|illustration|vector] [--min-szer PIKSELE] [-n LICZBA] [--pobierz KATALOG] [--jezyk JEZYK]
pixabay filmy FRAZA [-n LICZBA] [--pobierz KATALOG] [--jezyk JEZYK]
```

### Przepisy

**1. Wyszukiwanie zdjęć z filtrem typu i minimalnej szerokości (nie wykonano — brak klucza)**
```
pixabay szukaj "góry mgła" --typ photo --min-szer 3000 -n 20 --pobierz zdjecia
```
`--min-szer` (potwierdzone `--help`) filtruje wyniki do zdjęć o rozdzielczości wystarczającej pod druk
wielkoformatowy, nie tylko web.

**2. Wyszukiwanie filmów stockowych (nie wykonano)**
```
pixabay filmy "ocean" -n 5 --pobierz filmy
```
Osobna podkomenda `filmy` (nie flaga `--typ` jak przy zdjęciach) — struktura potwierdzona `--help`,
oddzielny zestaw opcji od wyszukiwania obrazów.

**3. Wyniki w innym języku interfejsu/tagów (nie wykonano)**
```
pixabay szukaj "prezent świąteczny" --jezyk pl -n 10
```
`--jezyk` (potwierdzone `--help` obu podkomend) wpływa na dopasowanie tagów w języku zapytania —
przydatne przy wyszukiwaniu frazami polskimi zamiast tłumaczenia zapytania na angielski.

**4. Weryfikacja braku klucza (przetestowane)**
```
pixabay szukaj "gory mgla"
```
Wynik próby: `Brak klucza API: ustaw zmienna PIXABAY_API_KEY... Klucz: https://pixabay.com/api/docs/
(darmowy)`, kod wyjścia 1.

**5. Weryfikacja mechanizmu klucza z pliku (przetestowane, klucz fałszywy)**
```
PIXABAY_API_KEY_FILE=/tmp/k.txt pixabay szukaj "test"
```
Wynik próby: `Pixabay: blad HTTP 400: [ERROR 400] Invalid or missing API key
(https://pixabay.com/api/docs/).` — trzeci potwierdzony przypadek działającego mechanizmu `_API_KEY_FILE`
w tej paczce (obok Freesound i klienta `europeana` w skillu `klienci-zewnetrznych-api-obrazu`) —
spójny, przewidywalny wzorzec w całym serwerze Nexusa niezależnie od konkretnego dostawcy.

## 5. Decyzja: które źródło wybrać

| Potrzeba | Program | Klucz wymagany |
|---|---|---|
| Historyczna grafika/ornament/wzór, zero wątpliwości prawnych | `muzea-cc0` (Met/AIC) | **nie** |
| Współczesne zdjęcie stockowe, szybko, bez rejestracji od razu | żaden z trzech bez klucza — rozważ na start `muzea-cc0`, jeśli styl pasuje | — |
| Zdjęcie/ilustracja/wektor współczesny, komercyjne bez atrybucji | `pixabay` | tak (darmowy) |
| Efekt dźwiękowy krótki (UI, przejście, whoosh) | `freesound` z `--max-s` | tak (darmowy) |
| Film stockowy | `pixabay filmy` | tak (darmowy) |
| Dzieło konkretnego, znanego artysty/okresu do celów edukacyjnych/ilustracyjnych | `muzea-cc0` | **nie** (Met/AIC) |
| Zasób w języku zapytania polskim zamiast angielskiego | `pixabay --jezyk pl` | tak (darmowy) |
| Precyzyjna kwerenda po konkretnym dziele/autorze historycznym | `muzea-cc0 szukaj` (metadane kuratorskie) | **nie** |

## 6. Jakość, wydajność, pułapki całej paczki

- **Met i AIC to jedyne w tej partii API bez żadnego klucza** — dobry pierwszy wybór, gdy zadanie nie
  precyzuje konkretnego źródła zasobu, bo działają od razu, bez czekania na rejestrację/klucz.
- **`--szer` w `muzea-cc0 pobierz` nie zawsze realnie skaluje plik** (sekcja 2, przepis 3) — traktuj to
  jako parametr zapytania do API źródłowego (jeśli ono je respektuje), nie gwarancję; weryfikuj faktyczny
  rozmiar pobranego pliku (`identify`) i skaluj samodzielnie w razie potrzeby.
- **Licencje różnią się mimo pozornego podobieństwa** — CC0 (Met, AIC, Freesound domyślnie) to zero
  ograniczeń; licencja Pixabay ma własne, odrębne warunki (bez odsprzedaży niezmienionego pliku, bez
  rejestracji jako znak towarowy) — nie traktuj ich zamiennie przy dokumentowaniu źródła materiału dla
  klienta; zawsze zachowuj plik `.json`/informację o źródle wygenerowaną przez te narzędzia.
- **Smithsonian bez klucza ma bardzo niski, niewidoczny „na oko" limit** (sekcja 2, przepis 5) — pusty
  wynik nie zawsze oznacza brak trafień w kolekcji, może oznaczać wyczerpany limit `DEMO_KEY`.
- **Wydajność:** wyszukiwanie w Met/AIC — poniżej 1 s (potwierdzone testem); pobranie obrazu — zależne od
  rozmiaru oryginału w archiwum instytucji (od setek KB do kilkudziesięciu MB dla dzieł wysokiej
  rozdzielczości) i przepustowości sieci przez pośrednika.
- **Rejestracja kluczy darmowych** (Freesound, Pixabay) trwa dosłownie chwilę i nie wymaga karty
  płatniczej — jeśli zadanie regularnie korzysta z tych źródeł, warto poprosić administratora o dodanie
  kluczy do `/etc/danaco/klucze/`, zamiast za każdym razem zatrzymywać się na etapie „brak klucza".
- **Kolejność rozpoznawania prefiksów w `muzea-cc0`** (sekcja 2, przepis 9) — potwierdzone testem, że
  nieznany prefiks nie kończy się jasnym błędem walidacji, tylko cichym przejściem do obsługi Smithsonian
  jako domyślnej/ostatniej gałęzi kodu; traktuj to jako wskazówkę, że warto **zawsze** wpisywać prefiks
  jawnie i poprawnie (`met:`, `aic:`, `smithsonian:`) i nie polegać na czytelności komunikatu błędu przy
  literówce w nim.
- **Znaki spoza alfabetu łacińskiego w metadanych** (sekcja 2, przepis 6) — potwierdzone poprawną obsługą
  UTF-8 (japońskie imię i nazwisko Hokusaia zachowane w pełni) — bezpiecznie polegaj na tych metadanych
  przy automatycznym generowaniu podpisów pod grafiką bez ręcznej korekty kodowania.
- **Wielkość pobieranych plików** — archiwa cyfrowe muzeów bywają bardzo wysokiej rozdzielczości
  (potwierdzone: 2,6–8,3 MB dla pojedynczego obrazu w tej serii testów) — przy pracy w piaskownicy agenta
  pamiętaj o limicie 1,5 GB łącznie na wynik `run_program` przy pobieraniu wielu obiektów naraz (przepis
  7), a przy materiale przeznaczonym na web zawsze przepuść pobrany oryginał przez krok kompresji/
  skalowania (sekcja 7) zamiast osadzać wielomegabajtowy oryginał wprost na stronie.

## 6a. Kontekst prawny: dlaczego rozróżnienie licencji ma znaczenie w pracy dla klienta

Trzy programy tej paczki zwracają materiał na **trzech różnych podstawach prawnych**, mimo że wszystkie
brzmią „darmowe":

- **CC0 (muzea-cc0, domyślnie Freesound)** — zrzeczenie się praw autorskich do zera; można używać,
  modyfikować, sprzedawać, nie wymaga atrybucji nawet w materiale komercyjnym publikowanym pod marką
  klienta. Najbezpieczniejsza podstawa prawna z całej trójki.
- **Inne licencje Freesound** (`cc-by`, `wszystkie`) — CC-BY **wymaga** wymienienia autora w materiale
  końcowym; „wszystkie" może obejmować licencje z dodatkowymi ograniczeniami (np. niekomercyjne CC-BY-NC)
  — **zawsze** sprawdzaj pole licencji w pliku `.json` towarzyszącym pobranemu dźwiękowi, zanim trafi do
  materiału komercyjnego klienta.
- **Licencja Pixabay** — własny, autorski regulamin (nie standardowa licencja Creative Commons mimo
  częstego mylnego postrzegania jako „jak CC0"): dopuszcza użycie komercyjne bez atrybucji, ale **zabrania**
  odsprzedaży niezmienionego pliku jako samodzielnego produktu i rejestracji jako własny znak towarowy —
  różnica istotna np. przy projektowaniu logo (nie używaj obrazu Pixabay bezpośrednio jako znaku
  towarowego klienta) w odróżnieniu od zwykłego użycia ilustracyjnego na stronie.

**Praktyczna zasada dla agencji:** przy każdym materiale pobranym tą paczką **zachowuj plik `.json`** (albo
skopiuj jego treść do dokumentacji projektu) jako dowód źródła i licencji w chwili pobrania — regulaminy
serwisów bywają aktualizowane, a zapis stanu z dnia pobrania jest jedynym pewnym dowodem warunków, na
jakich materiał trafił do projektu.

## 7. Łączenie z innymi programami, weryfikacja, licencje

- **Dalsza obróbka pobranego materiału:** `magick`/`caesiumclt` do skalowania/kompresji, `mat2` do
  usunięcia ewentualnych dodatkowych metadanych przed dalszym użyciem, `didder`/`gmic` do stylizacji
  materiału archiwalnego pod potrzeby projektu.
- **Przykładowy pełny łańcuch — ilustracja archiwalna do posta social media:** `muzea-cc0 szukaj "art
  nouveau poster" -z met -n 5` (przegląd kandydatów) → `muzea-cc0 pobierz met:ID -o zrodlo` (pobranie
  wybranego, wysokorozdzielczego oryginału) → `magick zrodlo/met-ID.jpg -resize 1080x1080^ -gravity center
  -extent 1080x1080 kwadrat.jpg` (kadr pod format social) → `caesiumclt -q 85 -o wynik kwadrat.jpg`
  (kompresja pod publikację) → zachowanie treści `met-ID.json` w dokumentacji projektu jako dowód źródła.
- **Przykładowy łańcuch — podkład dźwiękowy do animacji:** `freesound szukaj "ambient whoosh" --max-s 3
  --licencja cc0` → `freesound pobierz ID -o dzwieki` → `sox`/`ffmpeg9` do dopasowania głośności
  (`pyloudnorm`/`sox --norm`) i długości do finalnego cięcia wideo.
- **Weryfikacja licencji i atrybucji:** zawsze zachowuj plik `.json` towarzyszący pobranemu zasobowi
  (sekcja 2, przepis 3) w dokumentacji projektu — to jedyny ślad źródła i licencji, gdyby trzeba było je
  odtworzyć przy przeglądzie prawnym materiałów klienta.
- **muzea-cc0 (CC0):** materiały w pełnej domenie publicznej — zero ograniczeń użycia, komercyjnego
  włącznie, bez wymogu atrybucji (dobra praktyka: zachowaj ją mimo to, patrz plik JSON).
- **freesound:** domyślnie filtrowane do CC0 (`--licencja cc0`); inne licencje (`cc-by` wymaga atrybucji,
  `wszystkie` może obejmować licencje z dodatkowymi warunkami) — sprawdzaj pole licencji w pobranym pliku
  `.json` przed użyciem materiału innego niż CC0.
- **pixabay:** własna licencja Pixabay (nie CC0, nie standardowa CC) — bez atrybucji wymaganej, ale z
  zakazem odsprzedaży niezmienionego pliku i rejestracji jako znak towarowy; pełny regulamin:
  pixabay.com/service/license-summary/.

Żaden z trzech programów nie zawiera modeli AI ani danych z osobną licencją — same wrappery API bez
formalnej licencji open source (wewnętrzne narzędzia serwera Danaco); licencje dotyczą wyłącznie
pobieranych przez nie materiałów. Warto też pamiętać, że regulaminy serwisów trzecich (Freesound,
Pixabay, a nawet warunki API poszczególnych muzeów) mogą się zmieniać niezależnie od tych trzech
wrapperów — kod skryptu pozostaje ten sam, ale warto od czasu do czasu zweryfikować aktualną treść
regulaminu źródła przy długoterminowych projektach korzystających z tych narzędzi regularnie.
