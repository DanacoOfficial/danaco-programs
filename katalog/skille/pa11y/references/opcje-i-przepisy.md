# pa11y – opcje, akcje, pa11y-ci, raporty: sprawdzone przepisy

Przepisy 1–12 sprawdzone 28.09.2026, 13–17 – 01.10.2026 (pa11y 10.0.0, axe-core 4.13, htmlcs).
Porty w przepisach pochodzą z pierwotnych prób – używaj portów ze swojego przydziału.

## 1. Opcje

| Flaga | Działanie |
|---|---|
| `pa11y URL` | Audytuje stronę, domyślny standard WCAG2AA, domyślny silnik `htmlcs`, format `cli`. |
| `-s, --standard nazwa` | `WCAG2A` (podstawowy), `WCAG2AA` (domyślny, standardowy wymóg większości regulacji), `WCAG2AAA` (najbardziej rygorystyczny, tylko dla `htmlcs`). |
| `-e, --runner silnik` | `htmlcs` (domyślny) i/lub `axe` — powtórz flagę dla obu naraz: `--runner htmlcs --runner axe`. |
| `-r, --reporter cli\|csv\|json` | Format wyjścia — `json` do przetwarzania skryptem. |
| `-l, --level poziom` | Poziom, od którego polecenie kończy się kodem błędu `2`: `error`, `warning`, `notice`. |
| `-T, --threshold N` | Dopuszczalna liczba ustaleń przed zwróceniem kodu błędu — analogiczne do `--max-warnings`/`--threshold` w innych narzędziach tego zestawu. |
| `-i, --ignore wzorzec` | Ignoruje konkretny kod reguły WCAG (powtarzalne albo rozdzielone średnikiem). |
| `--include-notices` / `--include-warnings` | Domyślnie w raporcie widoczne są tylko błędy (`error`) — te flagi dołączają też niższe wagi ustaleń. |
| `-R, --root-element selektor` | Ogranicza test do fragmentu strony (np. tylko `<main>`, pomijając wspólny nagłówek/stopkę sprawdzany już gdzie indziej). |
| `-E, --hide-elements selektor` | Wyklucza elementy ze sprawdzania (np. widget zewnętrzny, na który nie masz wpływu). |
| `-c, --config plik` | Plik `pa11y.json` (albo `.js`) z pełną konfiguracją zamiast flag CLI — domyślnie szukany jako `./pa11y.json`. |
| `-t, --timeout ms` / `-w, --wait ms` | Limit czasu całego testu / opóźnienie przed rozpoczęciem testów (np. dla stron z animacją wejścia, żeby test nie łapał stanu przejściowego). |
| `-S, --screen-capture plik.png` | Zapisuje zrzut ekranu strony w momencie testu — do wizualnego skojarzenia z listą problemów. |
| `-n, --environment` | Wypisuje informacje o środowisku (wersje Node/Chrome/pa11y) — diagnostyka przed zgłoszeniem problemu. |

## 2. Przepisy

Katalog prób: `.../skille/pa11y/proby/`, strona testowa z celowymi naruszeniami: `<img>` bez `alt`,
link o kontraście 1,61:1 (poniżej wymaganego 4,5:1), `<input>` bez etykiety.

**1. Wersja.**
```bash
pa11y --version
```
Wynik: `10.0.0`.

**2. Domyślny audyt (silnik htmlcs, standard WCAG2AA).**
```bash
pa11y http://127.0.0.1:8899/
```
Wynik próby (1,7 s): **4 błędy**, każdy z dokładnym kodem WCAG, selektorem CSS i fragmentem HTML:
- brak `alt` na `<img>` (`WCAG2AA...H37`)
- kontrast 1,61:1 zamiast wymaganych 4,5:1, z **konkretną sugestią koloru** (`#767676`) spełniającego
  wymóg — pa11y nie tylko zgłasza problem, ale podpowiada gotowe rozwiązanie.
- `<input>` bez nazwy dostępnej dla API dostępności (`H91`)
- `<input>` bez etykiety (`F68`) — osobne zgłoszenie od poprzedniego, bo to dwa różne wymogi WCAG
  naruszone przez ten sam element.

Kod wyjścia `2` (błędy obecne, domyślny próg to zero błędów).

**3. Drugi silnik (axe-core) — częściowo inne pokrycie.**
```bash
pa11y http://127.0.0.1:8899/ --runner axe
```
Wynik próby: **3 błędy** — te same trzy kategorie problemów (kontrast, brak alt, brak etykiety), ale
`axe` zgłosił jedno zbiorcze ustalenie „label" dla inputa zamiast dwóch osobnych jak `htmlcs`
(`H91`+`F68`). Różne silniki grupują/nazywają te same problemy odmiennie — nie traktuj liczby ustaleń
z jednego silnika jako pełnego obrazu.

**4. Oba silniki razem — najszersze pokrycie.**
```bash
pa11y http://127.0.0.1:8899/ --runner htmlcs --runner axe
```
Wynik próby: **7 błędów** łącznie (suma obu, bez automatycznej deduplikacji między silnikami —
niektóre ustalenia się nakładają tematycznie, ale są raportowane osobno per silnik). Dla najbardziej
kompletnego audytu przed oddaniem strony klientowi, **zawsze uruchamiaj oba silniki razem**, nie
polegaj na samym domyślnym `htmlcs`.

**5. Raport JSON do przetwarzania przez skrypt agenta.**
```bash
pa11y http://127.0.0.1:8899/ --reporter json > raport.json
python3 -c "import json; d=json.load(open('raport.json')); print(len(d), 'ustaleń')"
```
Wynik: tablica JSON, każdy element z polami `code`, `message`, `selector`, `context` (fragment HTML),
`type` (`error`/`warning`/`notice`) — format stabilny do zliczania i kategoryzowania w raporcie
zbiorczym dla wielu stron systemu web Danaco.

**6. Ignorowanie konkretnej reguły (świadoma decyzja, np. element poza kontrolą — widget zewnętrzny).**
```bash
pa11y http://127.0.0.1:8899/ --ignore "WCAG2AA.Principle1.Guideline1_4.1_4_3.G18.Fail"
```
Wynik: liczba błędów spadła z 4 do 3 (kontrast zignorowany) — używaj tego **świadomie i rzadko**, z
udokumentowanym powodem (np. w komentarzu w `pa11y.json`), nie jako sposób na „upiększenie" wyniku
audytu bez faktycznej naprawy problemu.

**7. Brama jakości z progiem tolerancji.**
```bash
pa11y http://127.0.0.1:8899/ --threshold 4; echo "kod (threshold 4, mamy 4 błędy): $?"   # 0
pa11y http://127.0.0.1:8899/ --threshold 3; echo "kod (threshold 3): $?"                  # 2
```
Wynik: próg równy dokładnej liczbie błędów przepuszcza (`0`), niższy blokuje (`2`) — analogicznie do
`--max-warnings`/`--threshold` w innych narzędziach tego zestawu; dla nowych projektów Danaco ustaw
próg na `0` od początku, dla przejmowanych projektów klienta zmierz stan obecny i obniżaj stopniowo.

**8. Plik konfiguracyjny łączący ustawienia (oba silniki, wyjątki, timeout) w jednym miejscu.**
```json
{
  "standard": "WCAG2AA",
  "runners": ["htmlcs", "axe"],
  "ignore": ["WCAG2AA.Principle1.Guideline1_4.1_4_3.G18.Fail"],
  "timeout": 15000
}
```
```bash
pa11y http://127.0.0.1:8899/
```
Wynik: `6 Errors` (7 z obu silników minus 1 zignorowany) — `pa11y.json` w katalogu roboczym jest
wykrywany automatycznie, bez potrzeby `-c` w wierszu poleceń. Preferuj plik configu nad długą listą
flag CLI dla powtarzalnych audytów tej samej strony/projektu.

**9. Zrzut ekranu strony w momencie audytu.**
```bash
pa11y http://127.0.0.1:8899/ --screen-capture zrzut-a11y.png
```
Wynik: plik PNG (~13 KB) — dołącz do raportu przekazywanego klientowi razem z listą ustaleń, żeby
wizualnie skojarzyć zgłoszony problem (np. „ten link ma zbyt niski kontrast") z jego faktycznym
wyglądem na stronie.

**10. Ograniczenie testu do fragmentu strony (pominięcie wspólnego nagłówka/stopki sprawdzanego
gdzie indziej).**
```bash
pa11y http://127.0.0.1:8899/ --root-element "main"
```
Przydatne przy systemach web Danaco ze wspólnym layoutem (200+ podstron dzielących ten sam
nagłówek/stopkę) — sprawdź layout raz osobno, potem testuj tylko unikalną treść `<main>` każdej
podstrony, żeby nie powtarzać tych samych ustaleń o nagłówku setki razy w raporcie zbiorczym.

**11. Dołączenie ostrzeżeń i uwag, nie tylko błędów (pełniejszy obraz do przeglądu).**
```bash
pa11y http://127.0.0.1:8899/ --include-warnings --include-notices
```
Domyślnie pa11y pokazuje tylko `error` — `warning`/`notice` to sugestie niższej wagi (np. „ten
element MOŻE wymagać ręcznej weryfikacji"), przydatne przy dogłębnym, jednorazowym audycie przed
dużym wdrożeniem, ale zwykle pomijane w codziennej bramce jakości, żeby nie zalewać szumem.

**12. Informacje o środowisku przed diagnozowaniem nietypowego błędu.**
```bash
pa11y --environment
```
Wypisuje wersje Node/Chrome/pa11y — pierwszy krok przy nietypowym błędzie (np. strona renderuje się
inaczej niż oczekiwano), żeby wykluczyć niezgodność wersji jako przyczynę.

**13. Strona z typowymi błędami – co znajduje który silnik (sprawdzone 01.10.2026)**

Strona testowa: obraz bez `alt`, szary tekst `#aaa` na białym tle, pole e-mail bez etykiety (tylko
`placeholder`), przycisk bez tekstu, link „kliknij tutaj”.
```bash
python3 -m http.server 18767 --bind 127.0.0.1 &
pa11y --runner axe --runner htmlcs --reporter json http://127.0.0.1:18767/strona.html > wynik.json   # 1,5 s, kod 2
jq -r 'group_by(.code) | .[] | "\(length)× \(.[0].runner) \(.[0].code)"' wynik.json
```
```
1× htmlcs WCAG2AA.Principle1.Guideline1_1.1_1_1.H37            (img bez alt)
1× htmlcs WCAG2AA.Principle1.Guideline1_3.1_3_1.F68            (pole formularza bez etykiety)
1× htmlcs WCAG2AA.Principle1.Guideline1_4.1_4_3.G18.Fail       (kontrast)
1× htmlcs WCAG2AA.Principle4.Guideline4_1.4_1_2.H91.Button.Name
1× htmlcs WCAG2AA.Principle4.Guideline4_1.4_1_2.H91.InputText.Name
1× axe button-name   1× axe color-contrast   1× axe image-alt
```
`placeholder` zamiast etykiety wykrył tylko htmlcs (F68, H91.InputText.Name) – axe go przepuścił; link
„kliknij tutaj” nie wykrył żaden (to ocena człowieka – WCAG 2.4.4). Dlatego w bramce oba silniki, a w
odbiorze – przegląd ręczny. Kod wyjścia 2 = znaleziono błędy (0 = brak, 1 = błąd narzędzia).

**14. Stan po interakcji (menu, okno modalne) i widok telefonu**
```json
{
  "runners": ["axe"],
  "actions": ["click element #otworz", "wait for element #menu to be visible", "screen capture menu.png"],
  "viewport": {"width": 390, "height": 844, "isMobile": true}
}
```
```bash
pa11y --config akcje.json --reporter json http://127.0.0.1:18767/strona.html
```
Akcje wykonują się przed audytem – sprawdzisz elementy widoczne dopiero po kliknięciu (menu, modale,
zakładki, krok koszyka). Zrzut z próby miał **980×2121** px mimo `width: 390` – strona nie ma
`<meta name="viewport" content="width=device-width, initial-scale=1">`, więc przeglądarka w trybie
mobilnym renderuje ją na wirtualnych 980 px (tak samo zrobi telefon). To błąd responsywności, który
pa11y nie zgłasza jako naruszenie – sprawdzaj zrzut. Inne akcje: `set field #email to jan@example.pl`,
`check field #zgoda`, `navigate to http://…`, `wait for url to be http://…`, `press key Enter`.

**15. Wiele adresów i bramka w CI: `pa11y-ci`**
```json
{
  "defaults": {"runners": ["axe"], "timeout": 30000, "threshold": 0},
  "urls": ["http://127.0.0.1:18767/strona.html",
           {"url": "http://127.0.0.1:18767/strona.html", "rootElement": "main h1"}]
}
```
```bash
pa11y-ci --config .pa11yci.json        # 2,8 s; kod 2
#  > http://127.0.0.1:18767/strona.html - 3 errors
#  > http://127.0.0.1:18767/strona.html - 0 errors      (rootElement zawęził audyt do nagłówka)
# ✘ 1/2 URLs passed
```
`pa11y-ci` (`/danaco-nexus/danaco-programs/bin/pa11y-ci`) czyta listę adresów, ustawienia wspólne (`defaults`) i
nadpisania per adres; `--sitemap https://…/sitemap.xml` bierze adresy z mapy strony. Do bramki
wydania: `threshold: 0` i kod wyjścia.

**16. Czas i powtarzalność**

Pojedynczy audyt strony lokalnej: 1,5 s (dwa silniki), strony zewnętrznej `https://example.com`: 1,4 s
(0 błędów). `pa11y-ci` z dwoma adresami: 2,8 s. Wyniki są deterministyczne dla statycznych stron; na
stronach z animacjami, karuzelami i treścią doładowywaną dodaj `wait` (ms) albo akcję `wait for element
… to be visible`, inaczej liczba błędów zmienia się między uruchomieniami. Kontrast liczony jest z
rzeczywistych kolorów po CSS – tekst na obrazie tła axe zgłasza jako „needs review” (wynik w `warning`/
`notice` z `--include-warnings`), nie jako błąd.

**17. Raport dla klienta i arkusza: HTML i CSV**
```bash
pa11y --runner axe --reporter html http://127.0.0.1:18767/strona.html > raport.html     # 2,9 kB, samodzielna strona
pa11y --runner axe --reporter csv  http://127.0.0.1:18767/strona.html > raport.csv
# "type","code","message","context","selector"
# "error","button-name","Buttons must have discernible text (https://dequeuniversity.com/rules/axe/4.13/button-name…)","<button></button>","html > body > main > form > button"
```
Komunikaty są po angielsku (axe 4.13, z linkiem do opisu reguły) – w raporcie dla polskiego klienta
dopisz własne streszczenie i priorytety (`references/reguly-wcag-i-priorytetyzacja.md`). Kolumna
`selector` wskazuje element do poprawy – programista znajdzie go narzędziami deweloperskimi. CSV
otworzysz w arkuszu (separator przecinek, cudzysłowy) albo przetworzysz `duckdb`/`csvkit`, np. liczba
błędów według reguły na wszystkich podstronach.

