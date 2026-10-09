---
name: tlumaczenie-maszynowe
description: "Dwa silniki tłumaczenia maszynowego offline na serwerze Danaco Nexus, o przeciwstawnych kompromisach: `madlad` (model MADLAD-400 3B, CTranslate2 int8, CPU — 493 kody języków docelowych w słowniku, dobra jakość, ale wywołanie liczone w sekundach, rząd wielkości wolniej niż translateLocally) i `translateLocally` (silnik Bergamot/Firefox Translations, modele en-pl-tiny/ pl-en-tiny — tłumaczenie polsko-angielskie w ułamku sekundy, ale tylko ta jedna para językowa na tym serwerze). Sięgaj po ten skill przy: „przetłumacz ten tekst/dokument na polski/angielski\", „przetłumacz ofertę/e-mail/stronę offline bez wysyłania danych na zewnątrz\", „szybkie tłumaczenie robocze dużej ilości tekstu PL↔EN\" (`translateLocally`), „dokładne tłumaczenie na rzadki język albo z rzadkiego języka, gdzie liczy się jakość bardziej niż czas\" (`madlad`)."
license: >
  madlad — skrypt Nexusa na CTranslate2 (MIT) i SentencePiece (Apache-2.0); model MADLAD-400 3B —
  Apache-2.0 (karta modelu). translateLocally — program Bergamot: MIT (deklaracja instalatora, plik
  LICENSE nie jest zainstalowany w drzewie); zainstalowane modele en-pl-tiny/pl-en-tiny —
  **CC-BY-SA-4.0** (potwierdzone `catalog-entry.yml` modeli — wymaga uznania autorstwa i udostępnienia
  na tej samej licencji przy redystrybucji/modyfikacji SAMEGO MODELU, nie dotyczy wyników tłumaczenia).
---

# tlumaczenie-maszynowe — madlad, translateLocally

Dwa niezależne silniki tłumaczenia tekstu, oba w pełni offline (modele z dysku, bez pobierania), oba
tylko na CPU. Różnią się kompromisem jakość/szybkość/zasięg językowy na tyle wyraźnie, że dobór
właściwego narzędzia do zadania jest głównym pytaniem tego skilla — nie „czy tłumaczyć”, tylko
„którym z dwóch”.

## 1. Do czego służą i kiedy sięgać

### 1.1 `madlad` — MADLAD-400 3B, jakość i zasięg językowy kosztem czasu

Model wielojęzyczny Google (`google/madlad-400-3b-mt`), tu w wersji skwantyzowanej do int8 i
skonwertowanej do formatu CTranslate2 pod inferencję na CPU. Tłumaczy **z dowolnego wykrytego języka
źródłowego** (nie deklarujesz go — model rozpoznaje sam) **na jawnie wskazany język docelowy**
(`--na KOD`). Słownik modelu zawiera **493 tokeny `<2xx>`** (zweryfikowane bezpośrednio z
`shared_vocabulary.json`, obejmuje `pl`, `en`, `uk`, `de` i setki innych, część to warianty
skryptu/regionu tego samego języka) — praktyczne pokrycie odpowiada deklarowanym „400+ językom”.

**Kiedy używać**: tłumaczenie, gdzie liczy się jakość i/lub potrzebny jest język inny niż
polski/angielski (`translateLocally` na tym serwerze **nie ma** modeli do żadnej innej pary);
pojedyncze zdania/akapity, oferty, dokumenty do publikacji, gdzie warto poczekać ekstra sekundę-dwie
za lepsze tłumaczenie; tłumaczenie z języka **automatycznie wykrywanego** (nie trzeba wiedzieć z
góry, w jakim języku jest tekst źródłowy).

**Kiedy NIE używać i czym zastąpić**:
- Duży wolumen krótkich zdań PL↔EN, gdzie liczy się przepustowość → `translateLocally` (sekcja 1.2) —
  na tej samej maszynie, ten sam tekst, `translateLocally` jest **rząd wielkości szybszy** (zmierzone
  w sekcji 5: pojedyncze zdanie 0,14 s vs 1,8–3,2 s dla `madlad`).
- Bardzo długi, wielozdaniowy akapit **w jednej linii** → `madlad` tnie wejście na **linie**, nie na
  zdania, i każdą linię koduje z limitem `max_decoding_length=512` tokenów (na sztywno w skrypcie) —
  długi akapit bez podziału na wiersze ryzykuje ucięcie tłumaczenia w połowie zdania. Podziel długi
  tekst na akapity/zdania jako osobne linie pliku wejściowego, zanim podasz go do `madlad`.
- Tłumaczenie z/na wiele języków naraz w jednym wywołaniu → `--na` przyjmuje **jeden** kod na
  wywołanie; przy wielu językach docelowych trzeba wywołać `madlad` osobno dla każdego.

### 1.2 `translateLocally` — Bergamot/Firefox Translations, szybkość kosztem zasięgu

Silnik używany w tłumaczu wbudowanym w przeglądarkę Firefox (projekt Bergamot/Mozilla), tu jako
samodzielny program wiersza poleceń. Modele **student** (mocno skompresowane sieci transformer,
`tiny11`) — na tym serwerze zainstalowane są dokładnie **dwa**: `en-pl-tiny` i `pl-en-tiny`
(zweryfikowane `translateLocally -l`). Tłumaczenie liczone w **milisekundach**, nie sekundach —
zmierzone 100 linii w 0,188 s (sekcja 5.6).

**Kiedy używać**: każde zadanie tłumaczenia PL↔EN, gdzie szybkość ma znaczenie (tłumaczenie „na
żywo” fragmentu rozmowy/strony, wsadowe tłumaczenie dużej liczby krótkich tekstów, np. opisów
produktów albo komentarzy klientów), tłumaczenie fragmentów HTML z zachowaniem znaczników
(`--html`).

**Kiedy NIE używać i czym zastąpić**:
- Jakakolwiek para językowa inna niż polski↔angielski → **na tym serwerze nie ma do tego modeli** —
  jedyna opcja to `madlad` (dowolny język źródłowy, dowolny z 493 kodów docelowych).
- Tekst do publikacji, gdzie jakość ma pierwszeństwo nad szybkością i różnice stylistyczne/leksykalne
  mają znaczenie → `madlad` daje zauważalnie płynniejsze, bardziej naturalne tłumaczenia dłuższych
  zdań (porównanie jakościowe w sekcji 6) — modele „tiny” Bergamota czasem gubią niuanse
  gramatyczne (przykład błędu w sekcji 5.2).
- Trzecia opcja pośrednia na tym serwerze: `argos-translate` (`/danaco-nexus/danaco-programs/bin/argos-translate`)
  — też offline, też obecnie ograniczony na dysku do pary en↔pl (modele
  `/danaco-nexus/danaco-programs/modele/dokumenty/argos-translate/translate-en_pl-1_9` i `translate-pl_en-1_9`),
  zmierzony czas pośredni między dwoma powyższymi (1,6 s na zdanie, sekcja 5.8) — nie ma dziś przewagi
  nad żadnym z dwóch głównych programów tego skilla na tym serwerze, warto o nim wiedzieć jako o
  trzecim punkcie odniesienia przy ocenie jakości tłumaczenia.

## 2. Uruchamianie na serwerze Nexusa

| Program | Polecenie | Ścieżka | Wersja | Model(e) |
|---|---|---|---|---|
| madlad | `madlad` | `/danaco-nexus/danaco-programs/bin/madlad` → `srodowisko/bin/python program/madlad.py` w `/danaco-nexus/danaco-programs/tresci/madlad/` | skrypt Nexusa (bez własnego numeru); `ctranslate2` 4.8.2, `sentencepiece` 0.2.2 | `/danaco-nexus/danaco-programs/modele/dokumenty/madlad400-3b-mt-ct2-int8` (MADLAD-400 3B, int8) |
| translateLocally | `translateLocally` | `/danaco-nexus/danaco-programs/bin/translateLocally` → `/danaco-nexus/danaco-programs/tresci/translatelocally/program/translateLocally` | `v0.0.2+1d0d382` (`translateLocally --version`) | `/danaco-nexus/danaco-programs/modele/dokumenty/bergamot/translateLocally/{enpl,plen}.student.tiny11...` (43 MB łącznie) |

**madlad**: zmienna `MADLAD_MODEL` pozwala wskazać inny katalog modelu (domyślnie katalog wyżej);
`--watki` (domyślnie **16** w skrypcie) ustawia `intra_threads` CTranslate2 — na współdzielonym
serwerze dopasuj do realnie dostępnych rdzeni, nie zostawiaj wartości domyślnej bez zastanowienia.
Kod źródłowy skryptu (`/danaco-nexus/danaco-programs/tresci/madlad/program/madlad.py`) jest krótki i wart
przejrzenia przed użyciem — ujawnia dokładnie, jak działa dzielenie na linie, kodowanie
SentencePiece i limit długości dekodowania (patrz sekcja 6).

**translateLocally**: opakowanie ustawia `XDG_DATA_HOME` na katalog modeli Nexusa i
`QT_QPA_PLATFORM=offscreen` (biblioteka Qt bez okna — program mimo pochodzenia GUI-owego działa w
pełni w trybie tekstowym, zweryfikowane brakiem jakichkolwiek problemów z ekranem we wszystkich
testach sekcji 5, w przeciwieństwie do `diff-pdf` opisanego w skillu `narzedzia-dokumentow-dodatkowe`).

## 3. Warunki pracy agenta

Z `_zrodla/srodowisko-pracy-agenta.txt` („Środowisko pracy”):

> run_program uruchamia program w piaskownicy. Widzi: katalog roboczy zadania (bieżący katalog, do
> zapisu; znika po zadaniu, a nowe pliki wracają jako wyniki), /danaco-nexus/danaco-programs z programami,
> modelami i materiałami, /usr i /etc — te trzy tylko do odczytu — oraz własny /tmp. [...] Sieć tylko
> przez pośrednika: adresy publiczne na portach 80 i 443. Sieci prywatne, usługi i adresy serwera
> oraz inne porty dostają odmowę. Liczy tylko procesor, bez karty graficznej: w programach z modelami
> wybierasz CPU, a liczbę wątków ustawiasz według liczby dostępnych rdzeni. Ciężkie modele serwer
> uruchamia po jednym, reszta czeka w kolejce; pamięć serwera jest wspólna, więc duże dane dzielisz
> na części. Limity run_program: czas `limit_s` domyślnie 600 s, najwyżej 3600 s; wyników najwyżej 40
> plików i razem 1,5 GB; `pliki_tekstowe` razem do 200 000 znaków; z wyjścia programu wraca ostatnie
> 6000 znaków — długie dzienniki zapisuj do pliku. Modele AI leżą na dysku i programy biorą je
> stamtąd, bez pobierania. Ekranu serwera w piaskownicy nie ma. Kosza też nie ma: `rm` kasuje od
> razu, ale tylko w katalogu roboczym. Pliki użytkownika dostajesz jako kopie.

Konkretnie dla tej paczki:

- **Oba programy działają w pełni offline w normalnej pracy** — żadnego z przepisów sekcji 5 (poza
  jednym, jawnie oznaczonym testem sieciowym w 5.7) nie trzeba przepuszczać przez pośrednika.
- **`madlad` to jedyny z dwóch programów obciążający CPU zauważalnie** — model 3B parametrów
  (skwantyzowany, ale nadal duży) ładowany do pamięci przy **każdym** wywołaniu; zmierzone czasy
  (sekcja 5) to 1,8–3,4 s na krótkie zdanie/małą partię — nie jest to „ciężki proces” w rozumieniu
  wymagającym `flock`/`nice`/`timeout` przy pojedynczym, krótkim wywołaniu (testy tego skilla
  wykonano właśnie w ten sposób, na najmniejszych sensownych danych, zgodnie z zasadami serwera
  testowego), ale przy tłumaczeniu **dużych plików** (setki/tysiące linii) w jednym wywołaniu warto
  rozważyć podział na części i uruchomienie z `flock .../ciezki-proces.lock nice -n 19 ionice -c3
  timeout 900 madlad ...`, żeby nie zdominować współdzielonego procesora.
- **`translateLocally` jest na tyle lekki (0,14–0,19 s nawet dla 100 linii, sekcja 5), że nie ma
  potrzeby żadnych specjalnych środków ostrożności** — normalne, krótkie wywołanie `run_program`.
- Sieć: opcja `-a`/`--available-models` `translateLocally` (i analogicznie `kraken list`/`get` w
  skillu `kraken`) łączy się z serwerem modeli przez HTTPS (port 443, adres publiczny) — **w
  piaskownicy agenta wymagałoby to ustawienia `HTTPS_PROXY=http://127.0.0.1:3128`**, o ile program
  faktycznie honoruje tę zmienną; test z tej sesji (sekcja 5.7) z ustawionym `HTTPS_PROXY` dał kod
  wyjścia 0, ale **bez żadnego wypisanego wyniku** — nie jest to jednoznaczne potwierdzenie, że ruch
  faktycznie poszedł przez pośrednika. Traktuj to jako zastrzeżenie, nie pewnik, i **nie buduj
  przepisów zależnych od pobierania nowych modeli w piaskownicy** — oba programy mają już na dysku
  wszystko, co potrzebne do pary polsko-angielskiej.

## 4. Przegląd opcji istotnych w praktyce

### 4.1 madlad

| Opcja | Działanie |
|---|---|
| `--na KOD` | **wymagana** — kod języka docelowego (np. `pl`, `en`, `uk`, `de`); źródłowy wykrywany automatycznie |
| `--plik PLIK` | plik wejściowy; bez tej opcji czyta `stdin` |
| `--watki N` | liczba wątków CTranslate2 (`intra_threads`), domyślnie 16 |
| `--wiazka N` | rozmiar wiązki (beam search), domyślnie 4 — wyższa wartość: wolniej, zwykle nieco lepsza jakość |
| (brak flagi walidującej kod) | **nieprawidłowy `--na` NIE powoduje błędu** — model dostaje nieznany token specjalny i zwraca bezsensowny, powtórzony tekst z kodem wyjścia `0` (zweryfikowane, sekcja 5.9) — waliduj kod języka przed wywołaniem, program tego za Ciebie nie zrobi |
| (brak `--version`) | sprawdzaj wersje bibliotek bezpośrednio (`ctranslate2.__version__`, `sentencepiece.__version__`) albo treść `README.md` katalogu modelu |

### 4.2 translateLocally

| Opcja | Działanie |
|---|---|
| `-m, --model NAZWA` | **wymagana** do tłumaczenia — `en-pl-tiny` albo `pl-en-tiny` na tym serwerze |
| `-i, --input PLIK` | plik wejściowy (domyślnie `stdin`) |
| `-o, --output PLIK` | plik wyjściowy (domyślnie `stdout`) |
| `-l, --list-models` | listuje modele **zainstalowane lokalnie** — jedyne bezpieczne, w pełni offline źródło prawdy o dostępnych parach językowych na tym serwerze |
| `-a, --available-models` | listuje modele dostępne **do pobrania z sieci** — wymaga sieci, w piaskownicy zastrzeżenie z sekcji 3 |
| `-d, --download-model` | pobiera model — **nie używaj** w piaskownicy (sieć, zapis poza katalogiem roboczym zadania) |
| `--html` | traktuje wejście jako HTML — tłumaczy tylko węzły tekstowe, zachowuje znaczniki nietknięte (zweryfikowane, sekcja 5.5) |
| błędna nazwa modelu w `-m` | czytelny błąd na `stderr` (`We could not find a model identified as: "..."`) i kod wyjścia `1` — w przeciwieństwie do `madlad`, `translateLocally` **waliduje** nazwę modelu i jasno sygnalizuje pomyłkę |

## 5. Przepisy krok po kroku (przetestowane na ns341156)

### madlad

Wywołania uruchamiane pod `flock /danaco-nexus/danaco-cache/blokady/ciezki-proces.lock nice -n 19 ionice
-c3 timeout 900 ...` zgodnie z zasadą „ciężki proces” dla modelu 3B, nawet przy krótkich zdaniach
testowych. Katalog prób: `~/tmp/skille-proby/tlumaczenie-maszynowe/`.

**5.1 EN → PL, krótkie zdanie biznesowe**
```
echo "Please send the updated invoice today." | madlad --na pl
```
Wynik: `Prosimy o przesłanie zaktualizowanej faktury jeszcze dziś.` — naturalne, poprawne
gramatycznie polskie zdanie (forma grzecznościowa „Prosimy”, nie dosłowne tłumaczenie słowo w
słowo). Czas: **3,153 s** (real), 22,142 s user, 1,593 s sys.

**5.2 PL → EN, krótkie zdanie**
```
echo "Prosimy o pilny kontakt w sprawie zamowienia." | madlad --na en
```
Wynik: `Please contact us urgently regarding your order.` — poprawne, naturalne. Czas: **1,822 s**
(real), 10,959 s user — szybciej niż 5.1 (krótszy tekst wynikowy, mniej kroków dekodowania).

**5.3 Partia kilku linii w jednym pliku, EN → PL**
```
madlad --na pl --plik partia-en.txt
```
(plik z 3 zdaniami). Wynik: pierwsza linia poprawna i pojedyncza, ale **linie 2 i 3 wyszły
zdublowane** — całe przetłumaczone zdanie powtórzone dwukrotnie pod rząd, np. „Nasz zespół wsparcia
skontaktuje się z Tobą jutro. Nasz zespół wsparcia skontaktuje się z Tobą jutro.”. Czas: 3,395 s /
35,476 s user. **To realny, zaobserwowany defekt jakości tego narzędzia** (patrz analiza w sekcji 6),
nie błąd testu — zawsze sprawdzaj wynik partii pod kątem powtórzonych zdań, szczególnie dla linii
innych niż pierwsza.

**5.4 Rzadszy język docelowy — ukraiński**
```
echo "Please confirm the delivery address." | madlad --na uk
```
Wynik: `Будь ласка, підтвердіть адресу доставки. Будь ласка, підтвердіть адресу доставки.` —
poprawna cyrylica, ale znów **całe zdanie zdublowane** (mimo że to pojedyncza linia, nie partia) —
dowód, że duplikacja nie jest wyłącznie efektem przetwarzania wsadowego, patrz sekcja 6. Czas:
2,728 s / 24,048 s user.

**5.5 Beam size 1 zamiast domyślnego 4 — szybkość kontra jakość**
```
madlad --na pl --plik partia-en.txt --wiazka 1
```
Wynik: linia 1 dostała doklejony, niepowiązany fragment („...jeszcze dziś. Aktualizacja faktury”),
linia 2 znów zdublowana w całości, linia 3 niemal zdublowana z drobną różnicą leksykalną
(„planowana”/„zaplanowana”). Koszt obliczeniowy niżej niż `--wiazka 4` z 5.3 (29,2 s user wobec
35,5 s user na tej samej partii) — **niższy beam nie naprawia duplikacji, tylko kosztuje mniej CPU**;
nie traktuj `--wiazka 1` jako sposobu na poprawę jakości, tylko na przyspieszenie kosztem lekko
gorszego doboru słów.

**5.6 Nieprawidłowy kod języka — brak walidacji, cichy błąd jakościowy**
```
echo "test" | madlad --na nieistniejacyjezyk
echo "exit=$?"
```
Wynik: `<nieistniejaciizyk> test> <nieistniejaciizyk> test> <nieistniejaciizyk> test>` (fragmenty
tokenu specjalnego i wejścia powtórzone trzykrotnie, słowo `nieistniejacyjezyk` dodatkowo
skorumpowane przez tokenizację), **kod wyjścia `0`** — **program nie sygnalizuje błędu przy złym
kodzie języka**. Zawsze waliduj `--na` względem realnej listy kodów (pełna lista w
`references/opcje-i-przyklady.md`) przed wywołaniem w automatycznym potoku, bo `madlad` sam tego nie
sprawdzi i zwróci bezużyteczny tekst z kodem sukcesu.

### translateLocally

Żadne z poniższych wywołań nie wymagało `flock`/`nice` — wszystkie to pojedyncze, milisekundowe
operacje.

**5.7 EN → PL i PL → EN, pojedyncze zdania przez stdin**
```
echo "Our new application helps small businesses track expenses and automatically send reminders." | translateLocally -m en-pl-tiny
echo "Prosimy o pilny kontakt w sprawie zaległej faktury." | translateLocally -m pl-en-tiny
```
Wyniki: `Nasza nowa aplikacja pomaga małym firmom śledzić wydatki i automatycznie wysyłać
przypomnienia.` (0,140 s) i `Please contact us in urgently regarding the overdue invoice.`
(0,141 s — **błąd gramatyczny**: „in urgently” to niepoprawny angielski, powinno być po prostu
„urgently”; przykład realnej różnicy jakości wobec `madlad`, patrz sekcja 6).

**5.8 Plik wejściowy/wyjściowy**
```
translateLocally -m en-pl-tiny -i wej-en.txt -o wyj-pl.txt
```
(3 zdania). Wynik: 0,138 s, 3 poprawne linie polskie w `wyj-pl.txt`. Porównanie z `argos-translate`
na jednym z tych zdań: `echo "Please send the invoice today." | argos-translate --from-lang en
--to-lang pl` → `Proszę wysłać fakturę dzisiaj.` w **1,609 s** — poprawne tłumaczenie, ale rząd
wielkości wolniejsze niż `translateLocally` na tym samym zdaniu.

**5.9 Tryb HTML — tłumaczenie z zachowaniem znaczników**
```
translateLocally -m en-pl-tiny --html -i fragment.html -o fragment-pl.html
```
Wejście: `<p>Welcome to our platform.</p><p>Track your invoices in one place.</p>`. Wynik:
`<p>Witamy na naszej platformie.</p><p>Śledź faktury w jednym miejscu.</p>` — znaczniki `<p>`
nietknięte, przetłumaczona wyłącznie treść tekstowa. Przydatne do tłumaczenia fragmentów stron
generowanych przez Nexusa bez ryzyka uszkodzenia struktury HTML.

**5.10 Przepustowość — 100 linii w jednym wywołaniu**
```
translateLocally -m en-pl-tiny -i duzy-en.txt -o duzy-pl.txt
```
(100 wygenerowanych zdań testowych). Wynik: **0,188 s** na wszystkie 100 linii, wszystkie
przetłumaczone poprawnie i w komplecie (100 linii wyniku). To pokazuje realną skalę przewagi
`translateLocally` nad `madlad` przy wolumenie — dla tej samej liczby zdań `madlad` potrzebowałby
rzędu dziesiątek–setek sekund (ekstrapolacja z czasu pojedynczego zdania w 5.1–5.2, ponieważ
`madlad` ładuje model 3B do pamięci przy każdym osobnym wywołaniu procesu; w jednym wywołaniu na
plik ten koszt płaci się raz, ale sama inferencja per linia jest u niego nieporównanie droższa niż u
`translateLocally`).

**5.11 Zła nazwa modelu — czytelny błąd (kontrast z `madlad`)**
```
echo "test" | translateLocally -m nieistniejacy-model
echo "exit=$?"
```
Wynik: `We could not find a model identified as: "nieistniejacy-model" . Use translateLocally -l to
list available models...`, `exit=1` — **jasny błąd i niezerowy kod wyjścia**, dokładne
przeciwieństwo zachowania `madlad` przy złym kodzie języka (5.6). Buduj automatyczne bramki jakości
wokół `translateLocally` na podstawie kodu wyjścia śmiało; wokół `madlad` **nie** polegaj na samym
kodzie wyjścia.

**5.12 Lista lokalnie zainstalowanych modeli**
```
translateLocally -l
```
Wynik: `English-Polish type: tiny version: 1; To invoke do -m en-pl-tiny` i `Polish-English type:
tiny version: 1; To invoke do -m pl-en-tiny` — dokładnie dwa modele, potwierdza zakres języka
opisany w sekcji 1.2. Uruchom to jako pierwszy krok, zanim założysz, że jakaś inna para językowa jest
dostępna.

## 5a. Porównanie jakości z Argos (pomiar 01.10.2026)

Zestaw 10 zdań biznesowo-prawnych z tłumaczeniem wzorcowym, miara chrF2 (pliki i skrypt w skillu
`python-tlumacz`, `references/`):

| Silnik | PL→EN | EN→PL | Czas 10 zdań |
|---|---|---|---|
| `madlad --watki 8` | **81,2** | 72,2 | 8 s |
| `translateLocally` (tiny) | 80,1 | **83,2** | 0,18 s |
| `argos-translate` (API) | 77,0 | 76,2 | 0,9 s |

MADLAD EN→PL powtórzył fragment pierwszego zdania, zamienił „czternastu dni” na „14 dni”,
„Zamawiający” na „Klient” i zgubił „ń” w „Poznań” – w kierunku na polski wybieraj `translateLocally`;
PL→EN MADLAD dał najlepszą lokalizację kwot (`PLN 1,234.56`). `translateLocally -o -` nie pisze na
standardowe wyjście – podawaj plik wynikowy. Kontrola liczb po tłumaczeniu i progi chrF – skill
`python-tlumacz`, przepisy 3–4.

## 6. Jakość studyjna, wydajność, limity, pułapki

- **Duplikacja zdań w `madlad` — realny, powtarzalny problem jakościowy, nie usterka testu.**
  Zaobserwowano w 3 z 6 wywołań tej sesji (5.3: linie 2–3 partii; 5.4: jedyna linia testu
  ukraińskiego; 5.5: linia 2 partii przy `--wiazka 1`) — model/dekoder CTranslate2 czasem powtarza
  całe przetłumaczone zdanie zamiast zakończyć generowanie. Nie ustalono jednoznacznej przyczyny
  (prawdopodobnie brak kary za powtórzenia w konfiguracji `translate_batch` użytej w skrypcie
  Nexusa — `beam_size`/`max_decoding_length` są jedynymi parametrami dekodowania ustawianymi jawnie),
  ale zjawisko jest **łatwe do wykrycia automatycznie**: podziel wynik na połowy i porównaj, albo
  sprawdź, czy druga połowa tekstu wynikowego zawiera prawie identyczny fragment jak pierwsza.
  **Nigdy nie zwracaj wyniku `madlad` klientowi bez tej kontroli.**
- **`madlad` nie waliduje kodu języka (`--na`) — `translateLocally` waliduje nazwę modelu (`-m`).**
  Dokładnie odwrotne zachowania dwóch programów tej paczki (5.6 vs 5.11) — buduj bramki jakości z tą
  asymetrią w pamięci: dla `madlad` sprawdzaj **treść** wyniku (heurystyka długości/duplikacji
  powyżej), dla `translateLocally` wystarczy sprawdzić **kod wyjścia**.
- **Różnica szybkości jest rzędu wielkości, nie kilkudziesięciu procent**: `translateLocally` na
  pojedynczym zdaniu to ok. 0,14 s, `madlad` na porównywalnym zdaniu to 1,8–3,4 s — **10–20× wolniej**.
  Przy 100 zdaniach różnica byłaby jeszcze bardziej wyrazista (5.10). Wybór programu to pierwsza
  decyzja, nie dostrajanie parametrów później.
- **Różnica jakości bywa odwrotna**: `madlad` w testach tej sesji dał bardziej naturalne, poprawne
  gramatycznie tłumaczenia (5.1–5.2) niż `translateLocally`, który w 5.7 popełnił błąd gramatyczny
  („in urgently” zamiast „urgently”). Kompromis jest realny w obie strony, nie tylko deklaratywny —
  testuj oba na próbce właściwego materiału klienta, zanim zdecydujesz, którego użyć produkcyjnie dla
  danego zadania.
- **`madlad` jako proces 3B parametrów** — nawet w int8, ładowanie modelu do pamięci dominuje czas
  pojedynczego, krótkiego wywołania (rząd 1,5–3 s z tego właśnie powodu, nie z powodu samego
  tłumaczenia). Dla wielu krótkich tekstów **zawsze łącz je w jeden plik/jedno wywołanie** (jak w
  5.3), zamiast wywoływać `madlad` osobno na każdym — ta sama zasada obowiązuje każdy program
  ładujący duży model (np. `ocr-vlm`, `whisperx`).
- **Limit długości dekodowania w `madlad` jest sztywny w kodzie** (`max_decoding_length=512`,
  `/danaco-nexus/danaco-programs/tresci/madlad/program/madlad.py`) — nie do zmiany z wiersza poleceń. Dla
  bardzo długich linii (cały akapit bez podziału) tłumaczenie może zostać ucięte w połowie zdania
  bez ostrzeżenia — dziel długi tekst na zdania/akapity jako osobne linie pliku wejściowego.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **Tłumaczenie treści strony/dokumentu generowanego przez Nexusa**: wyciągnij tekst
  (`pdftotext -layout plik.pdf -` dla PDF, albo bezpośrednio plik `.md`/`.html` źródłowy) →
  `translateLocally -m en-pl-tiny --html -i strona.html -o strona-pl.html` dla fragmentów HTML, albo
  `madlad --na pl --plik tekst.txt` dla zwykłego tekstu wymagającego wyższej jakości → w obu
  przypadkach **zawsze** kontrola jakości opisana w sekcji 6 przed zwróceniem wyniku.
- **Weryfikacja wyniku `translateLocally`**: kod wyjścia (`0`/`1`) jako pierwsza bramka (5.11); dla
  trybu plikowego porównaj liczbę linii wejścia i wyjścia (`wc -l`) — niezgodność sygnalizuje problem
  z parsowaniem wejścia.
- **Weryfikacja wyniku `madlad`**: **nie polegaj na kodzie wyjścia** (zawsze `0`, nawet przy złym
  języku docelowym, 5.6) — porównaj liczbę linii wejścia/wyjścia, i dodatkowo sprawdź duplikację:
  ```
  python3 -c "
  import sys
  linie = open('wynik.txt', encoding='utf-8').read().splitlines()
  for i, w in enumerate(linie):
      polowa = len(w) // 2
      if polowa > 10 and w[:polowa].strip() == w[polowa:].strip():
          print('mozliwa duplikacja w linii', i, ':', w)
  "
  ```
  (heurystyka: sprawdza, czy pierwsza i druga połowa linii są identyczne — dokładnie wzorzec
  zaobserwowany w 5.3/5.4/5.5).
- **Tłumaczenie dwustronne jako kontrola jakości (back-translation)**: przetłumacz wynik z powrotem
  do języka źródłowego drugim wywołaniem tego samego albo drugiego programu i porównaj z oryginałem
  (`difflib`/przegląd ręczny) — nie jest to dowód poprawności, ale tani sygnał ostrzegawczy przy
  tekstach o krytycznym znaczeniu (umowy, dane liczbowe).

## 8. Licencja

- **madlad**: skrypt Nexusa (kilkanaście linii) korzysta z **CTranslate2** (**MIT**, potwierdzone
  `ctranslate2-4.8.2.dist-info/METADATA`) i **SentencePiece** (**Apache-2.0**, potwierdzone
  `sentencepiece-0.2.2.dist-info/METADATA`). Model **MADLAD-400 3B**: **Apache-2.0** wg karty modelu
  (`/danaco-nexus/danaco-programs/modele/dokumenty/madlad400-3b-mt-ct2-int8/README.md`, pole `license: apache-2.0`)
  — bez ograniczeń użycia komercyjnego.
- **translateLocally**: program (Bergamot, `XapaJIaMnu/translateLocally`) — **MIT** wg deklaracji
  README instalacji Nexusa; plik `LICENSE` **nie jest zainstalowany** w drzewie programu na tym
  serwerze i nie udało się go potwierdzić bezpośrednio z artefaktu binarnego — traktuj to jako
  wiarygodną, ale nie w 100% zweryfikowaną z pierwszej ręki deklarację.
- **Modele `en-pl-tiny`/`pl-en-tiny`**: **CC-BY-SA-4.0** — potwierdzone bezpośrednio z
  `catalog-entry.yml` obu modeli na dysku (`/danaco-nexus/danaco-programs/modele/dokumenty/bergamot/
  translateLocally/{enpl,plen}.student.tiny11.../catalog-entry.yml`, kurator Ulrich Germann,
  University of Edinburgh; **nie** ogólne „MPL-2.0”, jak sugeruje README instalacji — to rozbieżność
  między opisem instalatora a rzeczywistą, per-modelową deklaracją licencji, rozstrzygnięta tutaj na
  korzyść źródła bardziej szczegółowego). **CC-BY-SA-4.0 pozwala na użycie komercyjne, ale wymaga
  uznania autorstwa i udostępnienia na tej samej licencji przy redystrybucji lub modyfikacji SAMYCH
  PLIKÓW MODELU** — nie dotyczy to zwykłego używania modelu do produkowania tłumaczeń (wynik
  tłumaczenia nie jest „utworem zależnym” od modelu w rozumieniu prawa autorskiego w tym sensie, w
  jakim byłby nim np. zmodyfikowany i redystrybuowany plik modelu), ale **jeśli Nexus miałby
  kiedykolwiek redystrybuować sam plik modelu** (np. jako część produktu wysyłanego klientowi), trzeba
  dołączyć informację o autorstwie i tej samej licencji.

## 9. Materiały uzupełniające

`references/opcje-i-przyklady.md` — pełna lista wykrytych kodów językowych `madlad` (493 tokeny,
przykładowa lista i skrypt do sprawdzenia, czy dany kod istnieje przed wywołaniem), rozszerzony
przykład wykrywania duplikacji zdań, oraz uwagi o formacie modeli Bergamota (`translateLocally`)
i różnicy między `intgemm8bitalpha` a innymi wariantami kwantyzacji widocznymi w plikach modeli.
