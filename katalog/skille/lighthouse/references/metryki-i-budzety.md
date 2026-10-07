# Core Web Vitals, budżety wydajności i agentic-browsing — pogłębienie

## Core Web Vitals — co dokładnie mierzą i co na nie wpływa

**LCP (Largest Contentful Paint)** — czas do wyrenderowania największego widocznego elementu
(zwykle duży obraz nagłówkowy albo blok tekstu). Co pogarsza: wolny serwer/TTFB, nieoptymalizowane
obrazy (waga, brak `loading="eager"`/priorytetu dla obrazu LCP), blokujące renderowanie skrypty/style
ładowane przed głównym contentem, czcionki webowe blokujące render tekstu. Dla stron Danaco: obrazy
przez `svgo`/`oxipng`/`cwebp` zoptymalizowane, krytyczny CSS inline lub szybko dostarczony.

**CLS (Cumulative Layout Shift)** — suma nieoczekiwanych przesunięć layoutu podczas ładowania. Co
pogarsza: obrazy/reklamy/iframy bez zarezerwowanego miejsca (brak `width`/`height` albo `aspect-
ratio` w CSS), czcionki webowe zamieniające się z fontu systemowego na docelowy z inną szerokością
znaków (użyj `font-display: optional` albo dopasuj metryki fontu zastępczego), treść wstrzykiwana
dynamicznie nad już widoczną zawartością.

**INP (Interaction to Next Paint)** — czas odpowiedzi strony na interakcję użytkownika (kliknięcie,
wpisanie tekstu) do następnego odrysowania ekranu — zastąpił starszy FID jako oficjalna metryka
Core Web Vitals. Co pogarsza: długie zadania JavaScript blokujące główny wątek (ciężkie obliczenia
synchroniczne, zbyt duże komponenty renderujące się na raz), zbyt duże listenery zdarzeń wykonujące
kosztowną pracę przy każdym kliknięciu. Rozwiązanie: dzielenie długich zadań (`requestIdleCallback`,
`scheduler.yield`), code splitting przez `vite` (mniej JS do sparsowania na starcie), memoizacja
kosztownych obliczeń w komponentach.

## Wzorzec pliku budżetów wydajności (`--budget-path`)

```json
[
  {
    "path": "/*",
    "resourceSizes": [
      { "resourceType": "script", "budget": 300 },
      { "resourceType": "image", "budget": 500 },
      { "resourceType": "stylesheet", "budget": 100 },
      { "resourceType": "total", "budget": 1000 }
    ],
    "resourceCounts": [
      { "resourceType": "third-party", "budget": 10 }
    ]
  }
]
```

Wartości w KB. Lighthouse zgłasza dodatkowe ostrzeżenia, gdy realna strona przekracza budżety —
przydatne jako twarda, mierzalna granica w bramce jakości Danaco (np. „JS na żadnej stronie
produktowej nie może przekroczyć 300 KB"), zamiast polegać wyłącznie na subiektywnej ocenie wyniku
`performance`.

```bash
lighthouse http://127.0.0.1:8899/ --budget-path=budzet.json --output=json \
  --output-path=raport.json --chrome-flags="--headless --no-sandbox"
```

## Kategoria `agentic-browsing` — co dokładnie sprawdza

Zaobserwowane w logu audytu na tym serwerze (lista „Auditing: ..." podczas przebiegu) audyty
wchodzące w skład tej kategorii obejmują m.in.:
- **`llms.txt follows recommendations`** — obecność i poprawność pliku `llms.txt` w katalogu głównym
  domeny (analogiczny do `robots.txt`, ale opisujący stronę dla modeli językowych/agentów —
  rekomendowana treść, kluczowe strony, ograniczenia).
- **`WebMCP tools registered`** — czy strona rejestruje narzędzia zgodne z Model Context Protocol dla
  agentów przeglądających stronę programowo (nowy standard pozwalający stronie deklarować własne
  „narzędzia" wywoływalne przez agenta, analogicznie do API, ale odkrywalne bezpośrednio ze strony).
- **`WebMCP form coverage`** — czy formularze na stronie są pokryte przez zarejestrowane narzędzia
  WebMCP (agent może je wypełnić/wysłać programowo, nie tylko przez symulację kliknięć).
- **`WebMCP schemas are valid`** — poprawność schematów opisujących te narzędzia.
- **`Accessibility tree is well-formed`** — dobrze sformowane drzewo dostępności ma podwójną wartość:
  dla czytników ekranu (ludzie) i dla agentów AI nawigujących stronę przez API dostępności zamiast
  parsowania surowego DOM/pikseli.

**Znaczenie dla projektów Danaco:** przy rosnącym ruchu od agentów AI (w tym własnych agentów Danaco
odwiedzających strony klientów albo obsługujących zadania w imieniu użytkowników), strony przyjazne
agentom mogą zyskiwać przewagę analogiczną do dawnego SEO. To wciąż nowa, rozwijająca się kategoria —
traktuj wynik jako wskazówkę kierunkową, nie twardy wymóg na równi z `performance`/`accessibility`,
ale warto śledzić jej rozwój i rosnące znaczenie w kolejnych wersjach Lighthouse.

## Porównywanie wyników w czasie — unikanie fałszywych wniosków

Ponieważ wyniki wydajnościowe mają naturalną wariancję (obciążenie serwera w danej chwili, cache
sieciowy, stan procesów w tle), jednorazowe porównanie „przed: 0,72, po: 0,78" po jednej zmianie może
być artefaktem szumu, nie realnej poprawy. Praktyczny wzorzec:

```bash
for i in 1 2 3; do
  lighthouse http://127.0.0.1:8899/ --output=json --output-path="raport-$i.json" \
    --chrome-flags="--headless --no-sandbox" --quiet --only-categories=performance
done
python3 -c "
import json
wyniki = [json.load(open(f'raport-{i}.json'))['categories']['performance']['score'] for i in [1,2,3]]
print('mediana:', sorted(wyniki)[1], 'zakres:', min(wyniki), '-', max(wyniki))
"
```

Trzy przebiegi i mediana (albo przynajmniej sprawdzenie rozrzutu) dają dużo bardziej wiarygodny obraz
niż pojedynczy pomiar — szczególnie ważne na współdzielonym serwerze produkcyjnym, gdzie inne procesy
mogą chwilowo wpływać na dostępny CPU podczas pomiaru.

## Odczyt szczegółowych metryk czasowych z raportu

Poza samym wynikiem punktowym (0–1) kategorii `performance`, raport JSON zawiera surowe wartości
metryk w milisekundach/jednostkach, przydatne do precyzyjnego śledzenia konkretnej metryki w czasie
zamiast zagregowanego wyniku:

```python
import json
d = json.load(open("raport.json"))
for metryka in ["largest-contentful-paint", "cumulative-layout-shift", "interactive",
                "total-blocking-time", "speed-index"]:
    audyt = d["audits"].get(metryka, {})
    print(metryka, ":", audyt.get("displayValue", "brak danych"))
```

`displayValue` zawiera czytelną wartość z jednostką (np. „1.2 s", „0.05"), a `numericValue` surową
liczbę do dalszych obliczeń/porównań programowych bez parsowania tekstu.

## Audyty SEO warte szczególnej uwagi dla treści portalu Danaco

Poza oczywistymi (`document-title`, `meta-description`), lighthouse sprawdza też:
- **`hreflang`** — poprawność deklaracji wersji językowych strony (istotne dla treści portalu
  publikowanych w wielu wariantach językowych).
- **`canonical`** — poprawność `rel="canonical"` (zapobiega duplikacji treści w oczach wyszukiwarek,
  ważne przy systemach 200+ podstron, gdzie ta sama treść może być dostępna pod kilkoma ścieżkami).
- **`structured-data`** — poprawność danych strukturalnych (Schema.org/JSON-LD) — wpływa na to, czy
  Google pokaże rozszerzone wyniki (gwiazdki ocen, ceny, breadcrumbs) w wynikach wyszukiwania.
- **`robots.txt`** — poprawność składni pliku `robots.txt` całej domeny, nie tylko badanej strony —
  błąd tutaj wpływa na indeksowanie całej witryny, nie tylko jednej podstrony, więc wart osobnej,
  jednorazowej kontroli na poziomie domeny zamiast powtarzania przy każdym audycie pojedynczej strony.

## Różnica między wynikiem lighthouse a rzeczywistym odczuciem użytkownika

Wynik lighthouse to symulacja w kontrolowanych warunkach (headless Chrome, określony profil sieci/
CPU) — realne odczucie użytkownika zależy też od jego urządzenia, jakości łącza, stanu cache
przeglądarki (pierwsza wizyta vs powrót), i geograficznej odległości od serwera. Traktuj wynik
lighthouse jako **wiarygodny, powtarzalny wskaźnik relatywny** (czy strona A jest szybsza niż wersja
B tej samej strony, czy dana zmiana poprawiła czy pogorszyła wydajność) — nie jako dokładną
gwarancję konkretnego czasu ładowania dla każdego realnego użytkownika. Dla danych z rzeczywistego
ruchu (Real User Monitoring) potrzebne byłoby osobne narzędzie zbierające telemetrię z przeglądarek
prawdziwych odwiedzających, czego lighthouse (analiza syntetyczna, jedno symulowane wczytanie) nie
dostarcza.
