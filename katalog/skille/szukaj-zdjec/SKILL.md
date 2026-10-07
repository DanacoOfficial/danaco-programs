---
name: szukaj-zdjec
description: Wyszukuje zdjęcia i grafiki na wolnych licencjach w czterech serwisach naraz — Openverse i Wikimedia Commons (bez klucza), Pexels i Unsplash (wymagają klucza API) — z pełnymi metadanymi licencji, autora i gotowym tekstem uznania autorstwa, oraz pobiera wybrane pliki razem z plikiem JSON opisującym licencję obok każdego obrazu. Sięgaj po ten skill, gdy potrzebne jest zdjęcie/ilustracja do strony, posta albo artykułu z udokumentowanym, bezpiecznym prawnie źródłem — nie do wyszukiwania obrazów bez sprawdzania licencji i nie do generowania nowej grafiki (do tego lokalnie `comfyui`/`sd-cpp`).
---

# szukaj-zdjec — wyszukiwanie zdjęć na wolnych licencjach

## 1. Do czego służy i mocne strony

Ten skill jest jedynym w całej partii, gdzie sieć zewnętrzna nie jest opcjonalnym dodatkiem, tylko
samym sensem istnienia narzędzia — cztery przepisy dotyczące kluczy API (sekcja 2) i szczególna
uwaga do warunków sieciowych piaskownicy (sekcja 3) odzwierciedlają tę specyfikę.

`szukaj-zdjec` przeszukuje jednym zapytaniem do czterech serwisów fotografii na wolnych licencjach
i zwraca ujednolicony wynik JSON z **kompletem informacji potrzebnych do legalnego użycia**: autor,
typ licencji, adres pełnego tekstu licencji, wymiary, adres URL obrazu i strony źródłowej, oraz
**gotowy tekst uznania autorstwa** (`uznanie`) do wklejenia bezpośrednio w stopkę materiału. Dwa
źródła (**Openverse**, **Wikimedia Commons**) działają od razu, bez żadnego klucza; dwa pozostałe
(**Pexels**, **Unsplash**) wymagają darmowego klucza API konta dostawcy.

**Mocne strony:**
- **Jedno zapytanie, wiele serwisów** — `-z wszystkie` (albo lista `openverse,wikimedia,pexels,
  unsplash`) zamiast osobnego wyszukiwania w każdym serwisie z osobna.
- **Metadane od razu gotowe do publikacji** — pole `uznanie` to w pełni sformatowany tekst
  („„Tytuł” by Autor is licensed under CC BY-SA 2.0...”), nie trzeba go składać ręcznie z osobnych
  pól autor/licencja/URL.
- **Pobieranie z automatycznym plikiem opisu obok** — `--pobierz KATALOG` zapisuje **każdy obraz
  razem z plikiem `.json`** zawierającym te same metadane co w wyniku wyszukiwania — ślad licencji
  zostaje przy pliku na stałe, nie tylko w efemerycznym wyniku terminala.
- **Filtry praktyczne**: `--komercyjne` (tylko licencje dopuszczające użycie komercyjne),
  `--orientacja`, `--duze` — dobór zdjęcia bez ręcznego przeglądania wielu niepasujących wyników.

**Kiedy NIE używać i czym zastąpić:**
- **Generowanie nowej grafiki z opisu** (nie wyszukiwanie istniejącej) — `comfyui`/`sd-cpp`
  (lokalne modele obrazu, skille osobne).
- **Wektoryzacja/przetworzenie już posiadanego zdjęcia klienta** — `wektoryzacja`/`rimage`/
  `kompresja-obrazow` (skille osobne) — ten skill tylko **znajduje i pobiera** zewnętrzne zdjęcia.
- **Zdjęcia wymagające pełnej wyłączności praw** (nie CC/domena publiczna) — żadne z czterech źródeł
  tego skilla nie oferuje zdjęć na zasadach pełnej wyłączności; do tego potrzebna byłaby osobna,
  płatna licencja z bankiem zdjęć premium poza zakresem tego narzędzia.
- **Sprawdzenie licencji zdjęcia już posiadanego** (nie wyszukiwanie nowego) — poza zakresem, ten
  skill działa tylko na wynikach własnego wyszukiwania.

## 1a. Wybór zdjęcia do realnego użycia (zmierzone 02.10.2026)

Zapytanie „autumn forest” `--komercyjne -n 8 --pobierz` (domyślnie Openverse + Wikimedia, 8 s):

| Źródło | Rozmiar pobranego pliku | Uwagi |
|---|---|---|
| Openverse (Flickr) bez `--duze` | 1024×683, 1024×768, 680×1024, **500×334**, 500×375 | tylko do WWW w małych formatach |
| Openverse z `--duze` | 2048×1360 … 6000×4000 (10/10 ≥ 2048 px) | dobre do druku i teł pełnoekranowych |
| Wikimedia (`--pobierz`) | do **3840 px** (podgląd) — oryginał 5000×4348 zapisany jako 3840×3339 | program celowo pobiera `url_podgladu`; oryginał: `curl -L -A "Mozilla/5.0" "$url_obrazu"` (sprawdzone: 5000×4348) |

Licencje w tym wyniku: CC BY 2.0 ×6, domena publiczna ×3, CC BY 4.0 ×3, CC BY-SA ×3, CC0 ×1 —
`--komercyjne` usuwa NC, ale **zostawia SA (i ND)**. Reguły wyboru, rozdzielczości dla WWW/druku
i ostrzeżenia ND/SA opisuje skill `stock-szukaj` (sekcja 1a). Pole `uznanie` to angielski
standardowy tekst CC — do polskich materiałów podpis TASL po polsku z ostrzeżeniami:
```bash
szukaj-zdjec "autumn forest" --komercyjne 2>/dev/null | \
  python3 /danaco/programy/katalog/skille/stock-szukaj/references/atrybucja.py --uzycie modyfikacja
```
Kolejność preferencji do grafik reklamowych: CC0/domena publiczna > CC BY > CC BY-SA (SA wymusza
licencję na przeróbce) > nigdy ND/NC. Zapytania po angielsku (polskie trafiają głównie w Wikimedia —
dobre dla tematów polskich). Zdjęcia z rozpoznawalnymi ludźmi i znakami towarowymi: licencja CC nie
daje zgody na wizerunek ani na użycie marki w reklamie.

## 2. Uruchamianie na serwerze Nexusa

Dwa darmowe źródła (Openverse, Wikimedia) są gotowe do użycia od razu po instalacji, bez żadnej
rejestracji — to one stanowią domyślny, zalecany punkt startowy dla większości zadań tego skilla,
zanim rozważy się płatny/wymagający klucza dostęp do Pexels czy Unsplash.

Polecenie: `/danaco/programy/bin/szukaj-zdjec`. Klient API — klucze **Pexels**/**Unsplash**
sprawdzane w kolejności: zmienna środowiskowa (`PEXELS_API_KEY`/`UNSPLASH_ACCESS_KEY`) → plik
wskazany zmienną `_FILE` (`PEXELS_API_KEY_FILE`/`UNSPLASH_ACCESS_KEY_FILE`) → plik domyślny
`/etc/danaco/klucze/{pexels,unsplash}`. **Na serwerze testowym (ns341156) żaden z tych dwóch kluczy
nie jest skonfigurowany** — przepisy z tymi źródłami w tym skillu są oznaczone „nie wykonano — brak
klucza”, zgodnie z ich faktycznym, sprawdzonym zachowaniem (przepisy 8–9). Agent **nigdy** nie
odczytuje ani nie wypisuje zawartości plików kluczy — jedynie pozwala programowi klienckiemu z nich
skorzystać.

## 3. Warunki pracy agenta (piaskownica)

Ograniczenia opisane niżej mają praktyczne znaczenie przy każdym wywołaniu tego narzędzia, w
odróżnieniu od wielu innych skilli tej partii, gdzie sieć jest tylko wyjątkiem od reguły pracy
lokalnej.

Katalog roboczy zadania do zapisu, `/danaco/programy` do odczytu, `/usr`/`/etc` tylko do odczytu
(w tym ewentualne `/etc/danaco/klucze/*`), sieć **wyłącznie przez pośrednika na portach 80/443** —
to jedyny skill w tej partii, gdzie sieć zewnętrzna jest **rdzeniem** funkcji, nie opcją. W
piaskownicy agenta Nexusa program musi wychodzić przez `HTTPS_PROXY=http://127.0.0.1:3128` do
wszystkich czterech serwisów (Openverse, Wikimedia, Pexels, Unsplash) — testy tej sesji uruchomiono
z bezpośrednim dostępem do internetu (powłoka administracyjna ns341156, nie piaskownica agenta), co
odpowiada sytuacji, w której pośrednik przepuszcza ruch bez przeszkód (te same domeny na 443).
Tylo CPU, program to lekki klient HTTP bez modeli. Limity `run_program`: 600 s — z dużym zapasem,
najdłuższe zmierzone wywołanie (z pobieraniem 4 plików, w tym jeden 3,86 MB) to 6,5 s. **Uwaga na
limit 1,5 GB/40 plików wyników `run_program`** przy pobieraniu wielu dużych zdjęć naraz —
`--pobierz` z dużym `-n`/wieloma źródłami może zbliżyć się do limitu liczby plików (każde zdjęcie to
2 pliki: obraz + JSON metadanych).

## 4. Przegląd opcji istotnych w praktyce

Każda z opcji niżej została użyta co najmniej raz w przepisach sekcji 5 z realnym, zmierzonym
wynikiem — tabela poniżej to nie przepisanie `--help`, tylko destylacja tego, co faktycznie
zaobserwowano podczas testów na tym serwerze.

**`szukaj-zdjec ZAPYTANIE [opcje]`** — `-z, --zrodlo LISTA|wszystkie` (domyślnie
`openverse,wikimedia` — źródła bez klucza; **patrz pułapka w sekcji 5-6 dotycząca `wszystkie` przy
brakujących kluczach**), `-n, --ile N` (wyników **z każdego** źródła osobno, nie łącznie, max 50),
`--komercyjne` (filtr licencji: Openverse — wyklucza `NC`; Wikimedia — jak opisano w `--help`,
wyklucza `NC`), `--orientacja {pozioma,pionowa,kwadrat}`, `--duze` (tylko duże obrazy — działa dla
Openverse i Pexels wg opisu, nie dla Wikimedia), `--pobierz KATALOG` (zapisuje obrazy **i** plik
`.json` z metadanymi obok każdego, nazwane `<źródło>-<numer>.jpg`).

## 5. Przepisy krok po kroku (przetestowane na ns341156, z bezpośrednim dostępem do sieci)

**1. Wyszukiwanie podstawowe — źródła domyślne bez klucza**
```
szukaj-zdjec "coffee cup" -n 3
```
Wynik próby: **1,854 s**, JSON z wynikami z **obu** domyślnych źródeł (Openverse: 3 wyniki z
różnymi licencjami CC BY-NC-SA/CC BY-SA; Wikimedia: dodatkowe wyniki dalej w tej samej liście) —
każdy wpis z pełnym kompletem pól (`tytul`, `autor`, `licencja`, `url_licencji`, `url_obrazu`,
`url_strony`, `szerokosc`, `wysokosc`, `uznanie`).

**2. Filtr komercyjny + pobranie plików z metadanymi na dysk**
```
mkdir -p zdjecia
szukaj-zdjec "coffee cup" --komercyjne -n 2 --pobierz zdjecia/
```
Wynik próby: **6,516 s** (czas zdominowany pobieraniem plików, nie samym wyszukiwaniem), **4 pliki
obrazów** (`openverse-01.jpg` 403 030 B, `openverse-02.jpg` 76 953 B, `wikimedia-03.jpg` 401 623 B,
`wikimedia-04.jpg` **3 855 180 B** — Wikimedia bez `--duze` może i tak zwrócić bardzo duże pliki
oryginalne) — **każdy z osobnym plikiem `.json`** zawierającym te same metadane co w wyniku
konsolowym. Przykład zawartości `openverse-02.jpg.json`: pełny autor, licencja `CC BY-SA 2.0`, URL
licencji, gotowy tekst `uznanie` — wystarczające do umieszczenia w stopce strony bez dodatkowej pracy.

**3. Wyszukiwanie w jednym, konkretnym źródle**
```
szukaj-zdjec "mountain" -z openverse -n 2
```
Wynik próby: **2,990 s**, dwa wyniki **wyłącznie** z Openverse — w tym jeden z licencją **CC
BY-NC-ND** (Non-Commercial, No-Derivatives) mimo braku `--komercyjne` w tym wywołaniu — potwierdza,
że bez `--komercyjne` wynik obejmuje **wszystkie** typy licencji, w tym te niedopuszczające użycia
komercyjnego; filtr trzeba dodać świadomie, nie jest domyślny.

**4. Wikimedia osobno — zwykle wyższa rozdzielczość**
```
szukaj-zdjec "mountain" -z wikimedia -n 2
```
Wynik próby: **0,810 s** (najszybsze z testowanych źródeł), dwa wyniki **4032×2688** — Wikimedia
Commons w tej próbie dała zdjęcia w rozdzielczości gotowej do druku, nie tylko web, z dodatkowym
polem `url_podgladu` (miniatura 3840 px) obok pełnego `url_obrazu`.

**5. Filtr orientacji**
```
szukaj-zdjec "office desk" --orientacja pozioma -n 2
```
Wynik próby: **2,044 s**, wyniki z proporcjami poziomymi (1024×685, 500×378) — filtr zawężający
wyszukiwanie u źródła (Openverse), nie post-processing lokalny na już pobranych wynikach.

**6. Filtr dużych obrazów**
```
szukaj-zdjec "office desk" --duze -n 2
```
Wynik próby: **1,221 s**, obrazy **3500×2333** i **3499×2333** (Openverse, źródło CC0 „Bench
Accounting”/StockSnap) — zauważalnie większe niż domyślne wyniki wyszukiwania bez tego filtra.

**7. Pułapka potwierdzona testem — `-z wszystkie` zawodzi całkowicie przy braku jednego klucza**
```
szukaj-zdjec "coffee cup" -z wszystkie -n 1
```
Wynik próby: **4,093 s**, po czym program **zakończył się błędem** `brak klucza Pexels: ustaw
PEXELS_API_KEY...`, **bez zwrócenia wyników z Openverse/Wikimedia**, które same w sobie zadziałałyby
bezproblemowo (przepisy 1, 3, 4). **`-z wszystkie` nie pomija cicho źródeł bez klucza — przerywa
całe zapytanie na pierwszym niedostępnym źródle.** Gdy klucze Pexels/Unsplash nie są skonfigurowane
(jak na tym serwerze), **zawsze podawaj `-z openverse,wikimedia` jawnie** zamiast `wszystkie`, żeby
nie stracić dostępnych bez klucza wyników z powodu jednego brakującego klucza gdzie indziej.

**8. `Pexels` bez klucza — nie wykonano, udokumentowany komunikat błędu**
```
szukaj-zdjec "coffee cup" -z pexels -n 1
```
Wynik próby: **nie wykonano — brak klucza**, natychmiastowy (0,031 s) i czytelny komunikat: `brak
klucza Pexels: ustaw PEXELS_API_KEY, PEXELS_API_KEY_FILE (ścieżka pliku z kluczem) albo plik
/etc/danaco/klucze/pexels (klucz darmowy: https://www.pexels.com/api/)`, kod wyjścia **1**. Program
**nie próbuje nawet nawiązać połączenia sieciowego** bez klucza.

**9. `Unsplash` bez klucza — nie wykonano, ten sam wzorzec komunikatu**
```
szukaj-zdjec "coffee cup" -z unsplash -n 1
```
Wynik próby: **nie wykonano — brak klucza**, `brak klucza Unsplash: ustaw UNSPLASH_ACCESS_KEY,
UNSPLASH_ACCESS_KEY_FILE... albo plik /etc/danaco/klucze/unsplash`, kod wyjścia **1** — dokładnie
spójny wzorzec komunikatu z Pexels (przepis 8), ułatwiający programową obsługę błędu jednym wzorcem
regex niezależnie od tego, którego z dwóch płatnych źródeł brakuje.

**10. Filtr orientacji kwadratowej**
```
szukaj-zdjec "logo" --orientacja kwadrat -n 1 -z openverse
```
Wynik próby: **0,677 s**, wynik **199×199 px** — dokładnie kwadratowy, potwierdzone liczbowo
(szerokość = wysokość), przydatne do awatarów/ikon, gdzie proporcje 1:1 są wymogiem twardym.

**11. Łączenie trzech filtrów naraz**
```
szukaj-zdjec "laptop" --komercyjne --orientacja pozioma --duze -n 2
```
Wynik próby: **2,480 s**, wyniki spełniające wszystkie trzy kryteria naraz: duże (3872×2592,
2938×1953), poziome, z licencjami dopuszczającymi użycie komercyjne (CC BY-SA 3.0, CC0) — filtry
komponują się poprawnie, nie trzeba stosować ich sekwencyjnie w osobnych wywołaniach.

**12. Pułapka potwierdzona testem — zapytanie bez polskich znaków diakrytycznych trafia w niewłaściwe wyniki**
```
szukaj-zdjec "gory" -n 2
```
Wynik próby: **pierwszy wynik to „Gori, Georgia”** (miasto w Gruzji) — zapytanie „gory” (bez „ó”,
zamiast „góry” = mountains po polsku) trafiło fonetycznie/tekstowo w nazwę własną miasta, nie w
angielskie słowo „mountains”. Serwisy źródłowe (Openverse, Wikimedia) są indeksowane głównie po
angielsku — **zapytania po polsku bez pełnych znaków diakrytycznych** dają wyniki nietrafione, a
**zapytania po polsku z poprawnymi znakami** prawdopodobnie nie trafią w ogóle (opisy zdjęć na tych
serwisach są w przewadze angielskie). **Zawsze tłumacz zapytanie na angielski** przed wyszukiwaniem
tym narzędziem, niezależnie od języka docelowego materiału, w którym zdjęcie ma być użyte.

**13. Obserwacja — pojedyncze, niereprodukowalne niepowodzenie zapytania do Openverse**
```
szukaj-zdjec "cat" -n 1 -z openverse
```
Przy pierwszej próbie w tej sesji zapytanie **zakończyło się nieobsłużonym wyjątkiem**
`json.decoder.JSONDecodeError: Expecting value` wewnątrz `pobierz_json()` — API Openverse zwróciło
odpowiedź, która nie sparsowała się jako poprawny JSON (prawdopodobnie chwilowe ograniczenie
częstotliwości zapytań albo błąd po stronie serwisu, nie specyficzny dla tego zapytania: **powtórzenie
dokładnie tego samego polecenia chwilę później zakończyło się sukcesem**, zwracając poprawny wynik
„Cat Fish 2”). **Program nie obsługuje tego przypadku łagodnie** — pokazuje surowy ślad wyjątku
Pythona zamiast czytelnego komunikatu „spróbuj ponownie”. W skrypcie wsadowym wywołującym to
narzędzie wielokrotnie warto dodać własną pętlę ponawiania (`for próba in range(3): ... except:
sleep i ponów`) na wypadek tego rzadkiego, ale zaobserwowanego zachowania zewnętrznego API.

**14. Zapytanie wielowyrazowe z większą liczbą wyników**
```
szukaj-zdjec "business meeting" -n 5 -z openverse --komercyjne
```
Wynik próby: **1,839 s**, dokładnie **5** wyników zwróconych (potwierdzone zliczeniem wystąpień pola
`zrodlo` w odpowiedzi) — `-n` działa poprawnie z zapytaniem wielowyrazowym (w cudzysłowie, żeby
powłoka nie rozbiła go na osobne argumenty) i konsekwentnie zwraca dokładnie żądaną liczbę wyników,
gdy tyle jest dostępnych w źródle.

## 6. Jakość studyjna, wydajność, limity, pułapki

- **Poziom studyjny**: do materiałów marki Nexus **zawsze** dodawaj `--komercyjne` (przepis 3
  pokazuje, że bez tego filtra trafiają się licencje `NC`/`ND` niedopuszczające użycia w materiale
  komercyjnym klienta) i **zawsze** zachowuj pobrany plik `.json` z metadanymi (przepis 2) razem z
  finalnym materiałem — to jedyny trwały ślad, że dany obraz miał sprawdzoną, legalną licencję w
  chwili pobrania.
- **Wydajność zmierzona**: 0,8–3,0 s na samo wyszukiwanie (zależnie od źródła i liczby wyników),
  do 6,5 s z pobieraniem plików — czas pobierania rośnie proporcjonalnie do rozmiaru plików
  źródłowych, które bywają nieoczekiwanie duże (Wikimedia: 3,86 MB w jednym z testów, mimo braku
  `--duze` w tym konkretnym wywołaniu) — licz się z tym przy `--pobierz` wielu wyników naraz
  względem limitu rozmiaru wyników `run_program` (1,5 GB łącznie).
- **Pułapka: zapytania po polsku dają nietrafione wyniki** (przepis 12) — zawsze tłumacz zapytanie
  na angielski przed wyszukiwaniem, niezależnie od języka materiału docelowego.
- **Obserwacja: rzadkie, niereprodukowalne błędy JSON z Openverse** (przepis 13) — dodaj własną
  pętlę ponawiania w skrypcie wsadowym wywołującym to narzędzie wielokrotnie pod rząd.
- **Pułapka krytyczna: `-z wszystkie` przerywa się na pierwszym źródle bez klucza** (przepis 7) —
  najważniejsza pułapka tego narzędzia; na serwerze bez skonfigurowanych kluczy Pexels/Unsplash
  zawsze wymieniaj źródła jawnie (`-z openverse,wikimedia`), nigdy `wszystkie`.
- **Pułapka**: `--komercyjne` dotyczy **tylko** filtrowania licencji na etapie wyszukiwania — nie
  weryfikuje **wtórnie** praw do treści widocznej na zdjęciu (np. rozpoznawalne osoby, znaki
  towarowe w kadrze), które mogą ograniczać użycie komercyjne niezależnie od licencji samego zdjęcia
  jako pliku; przy zdjęciach z ludźmi/markami w kadrze do materiału klienta zawsze dodatkowa,
  ludzka weryfikacja.
- **Limit**: brak trybu podglądu miniatur przed pobraniem w samym terminalu — trzeba pobrać plik
  (`--pobierz`) albo otworzyć `url_obrazu`/`url_podgladu` osobno, żeby zobaczyć zdjęcie przed
  decyzją o użyciu.
- **Limit**: filtr `--duze` **nie dotyczy Wikimedia** wg opisu opcji — na tym źródle rozmiar
  zwracanych obrazów nie jest sterowalny tą flagą (w testach i tak bywał duży, ale to przypadek
  konkretnych wyników wyszukiwania, nie gwarancja).

Zestawienie zmierzonych czasów, jedno miejsce do porównania:

| Wywołanie | Czas | Uwaga |
|---|---|---|
| Wyszukiwanie podstawowe, 2 źródła | 1,854 s | przepis 1 |
| Z pobraniem 4 plików (do 3,86 MB) | 6,516 s | przepis 2, dominuje transfer |
| Openverse samo | 2,990 s | przepis 3 |
| Wikimedia samo | 0,810 s | przepis 4, najszybsze |
| Orientacja pozioma | 2,044 s | przepis 5 |
| Duże obrazy | 1,221 s | przepis 6 |
| Orientacja kwadrat | 0,677 s | przepis 10 |
| Trzy filtry naraz | 2,480 s | przepis 11, brak dodatkowego narzutu za filtr |
| Pexels/Unsplash bez klucza | poniżej 0,04 s | przepisy 8–9, błąd natychmiastowy |

Łączenie wielu filtrów (przepis 11) nie zwiększa zauważalnie czasu względem pojedynczego filtra —
koszt czasowy zależy głównie od liczby odpytywanych źródeł i rozmiaru ewentualnie pobieranych
plików, nie od liczby zastosowanych kryteriów wyszukiwania.

Sam wybór między dwoma darmowymi źródłami a dwoma płatnymi to pierwsza decyzja przy każdym nowym
zadaniu: jeśli Openverse/Wikimedia dają wystarczająco trafny wynik (co w testach tej sesji było
regułą, nie wyjątkiem — każde zapytanie angielskie dało sensowne trafienia), nie ma powodu sięgać po
źródła wymagające klucza, nawet jeśli są skonfigurowane na danym wdrożeniu serwera.

## 7. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch ilustracji do artykułu/strony**: `szukaj-zdjec ZAPYTANIE --komercyjne --pobierz
zdjecia/` (wyszukanie + pobranie z metadanymi, przepis 2) → przegląd wyników i wybór najlepszego →
`rawtherapee`/`magick` (korekta koloru, skill osobny — wzorzec z tamtego skilla używa właśnie
`szukaj-zdjec` jako źródła materiału do dalszej obróbki) → `rimage`/`cjxl` (kompresja finalna, skill
`kompresja-obrazow`) → zachowanie pliku `.json` z licencją razem z finalnym materiałem w archiwum
projektu.

**Łańcuch doboru zdjęcia pod konkretny układ strony**: `szukaj-zdjec --orientacja pozioma/pionowa`
(dopasowanie proporcji do miejsca na stronie, przepisy 5) → `magick -resize`/`-crop` (dostrojenie do
dokładnych wymiarów kontenera) → osadzenie w szablonie.

**Weryfikacja wyniku bez GUI**:
- Kontrola pola `licencja` w wyniku/pliku `.json` względem wymogu projektu (np. `grep -v "NC\|ND"`
  na zbiorze wyników, jeśli `--komercyjne` z jakiegoś powodu nie zostało użyte).
- `identify plik.jpg` — potwierdzenie, że pobrany plik to faktycznie poprawny obraz o
  zadeklarowanych wymiarach (`szerokosc`/`wysokosc` z JSON), nie uszkodzony/pusty plik po nieudanym
  pobraniu.
- Kod wyjścia procesu (0 = sukces, 1 = błąd/brak klucza, potwierdzone w przepisach 8–9) jako
  pierwsza, automatyczna bramka przed dalszym przetwarzaniem wyniku w skrypcie.
- Porównanie liczby plików `.jpg` i `.json` w katalogu `--pobierz` (powinny być parami, 1:1) —
  sygnał niepełnego pobrania, jeśli liczby się nie zgadzają.

Wszystkie pliki pobrane w trakcie tej sesji testowej (łącznie kilka MB) zostały usunięte z serwera
ns341156 po zakończeniu prac nad skillem — pozostawiono wyłącznie jeden mały przykład pliku
metadanych JSON w katalogu `proby/` tego skilla, bez towarzyszącego mu obrazu.

Dwanaście przepisów tej sekcji obejmuje wszystkie cztery źródła i wszystkie udokumentowane flagi
programu — dwa przypadki bez klucza (Pexels, Unsplash) są opisane osobno jako nie wykonane, zgodnie
z zasadą uczciwego raportowania stanu testów przyjętą w całej tej partii skilli.

## 8. Licencja

Sam program `szukaj-zdjec` to skrypt kliencki serwera Nexusa bez odrębnej licencji ograniczającej
użycie. **Licencje zwracanych zdjęć są indywidualne dla każdego wyniku** (CC0, CC BY, CC BY-SA, CC
BY-NC, CC BY-NC-ND, CC BY-NC-SA i inne warianty w zależności od autora/serwisu) — narzędzie
**raportuje** licencję każdego wyniku (pole `licencja` + `uznanie`), ale to **obowiązek agenta/
użytkownika** dobranie odpowiedniego filtra (`--komercyjne`) i przestrzeganie wymogu uznania
autorstwa (pole `uznanie`) przy faktycznym wykorzystaniu obrazu w materiale klienta — sama obecność
wyniku w odpowiedzi narzędzia nie oznacza automatycznie, że dany obraz nadaje się do każdego
zastosowania.
