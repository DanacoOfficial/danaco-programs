---
name: auto-editor
description: auto-editor — automatyczne wycinanie ciszy i martwych fragmentów z nagrań mowy na serwerze Danaco Nexus, z eksportem gotowej osi czasu do Kdenlive/DaVinci Resolve/Premiere albo bezpośrednim renderem MP4. Sięgaj po ten skill zawsze, gdy trzeba szybko skrócić surowe nagranie (webinar, prezentacja, lektor, wywiad) usuwając pauzy i ciszę bez ręcznego przesiadywania w edytorze, albo przygotować wstępny zgrubny montaż jako punkt startowy do dalszej pracy w Kdenlive/Resolve — to narzędzie od automatycznego cięcia na podstawie głośności/ruchu, nie od pełnego montażu ani efektów.
---

# auto-editor — automatyczne wycinanie ciszy

## 1. Do czego służy i kiedy sięgać

`auto-editor` analizuje nagranie (najczęściej po głośności ścieżki audio, opcjonalnie po ruchu w obrazie) i **automatycznie wycina fragmenty uznane za „ciche”/„nieaktywne”**, zostawiając tylko sekcje z realną treścią (mową, ruchem). To pierwszy, zgrubny etap montażu — usuwa najbardziej czasochłonną, mechaniczną część pracy (ręczne wyszukiwanie i wycinanie pauz w nagraniu webinaru/wywiadu/lektora) w ułamku sekundy, zamiast godzin ręcznej pracy.

**Mocne strony**: analiza i cięcie działają na poziomie klatek/próbek bardzo szybko (testowany klip 7,9 s przetworzony w 0,1–0,5 s), elastyczna definicja „aktywności” (próg głośności, ruch, albo kombinacja), zamiast twardego cięcia można **przyspieszyć** ciche fragmenty zamiast je usuwać (`--edit audio -w:0 "speed:N"`) — zachowuje kontekst, ale skraca czas, eksport gotowej osi czasu do formatów **Kdenlive, DaVinci Resolve (FCPXML), Adobe Premiere** — daje gotowy punkt startowy do dalszej ręcznej korekty zamiast finalnego, niepodlegającego edycji pliku.

**Kiedy NIE używać i czym zastąpić**:
- **Precyzyjne cięcie z dokładnością klatkową według własnego uznania** (nie automatycznie po głośności) → montaż ręczny w `kdenlive`/`shotcut`, albo `ffmpeg9`/`mkvmerge --split` z jawnymi timecode'ami.
- **Efekty, przejścia, korekta koloru, grafika** → to nie jest zadanie auto-editora — użyj wyniku auto-editora (surowe cięcie albo gotowa oś czasu) jako punktu startowego w `kdenlive`/`melt`, tam dodaj resztę.
- **Stabilizacja obrazu, synchronizacja ust, zamiana twarzy** → osobne narzędzia (`gyroflow`, `latentsync`/`musetalk`, `facefusion`) — auto-editor tnie w czasie, nie modyfikuje obrazu.
- **Nagranie bez wyraźnych pauz** (ciągła mowa/muzyka bez cichych fragmentów) → auto-editor nie ma czego wyciąć, użycie go nie zaszkodzi, ale nie przyniesie efektu — zweryfikuj najpierw przez `--stats` (przepis 1), zanim zlecisz pełny render.
- **Cięcie na podstawie treści/tematu, nie głośności** (np. „wytnij fragment o produkcie X”) → poza zakresem auto-editora — to wymaga transkrypcji (`whisperx`) i ręcznej/programowej decyzji o zakresie czasowym, potem `--cut-out`/`--add-in` z konkretnymi timecode'ami.

## 2. Uruchamianie na serwerze Nexusa

Polecenie `auto-editor` jest w `PATH` przez `/danaco-nexus/danaco-programs/bin/auto-editor`. Katalog programu: `/danaco-nexus/danaco-programs/wideo/auto-editor/program`. Wersja: **31.6.0** (`auto-editor --version`). Licencja: projekt auto-editor (WyattBlue i społeczność) publikowany jako otwarte oprogramowanie — sprawdź dokładny tekst licencji w repozytorium źródłowym przed cytowaniem w dokumencie prawnym; w tej instalacji nie znaleziono dołączonego pliku LICENSE.

Narzędzie wewnętrznie korzysta z FFmpeg do dekodowania/kodowania — praca bezokienna, tylko CPU. Operacje na krótkich klipach testowych trwały ułamki sekundy; na materiałach produkcyjnych (webinar 60+ minut) czas rośnie proporcjonalnie do długości i rozdzielczości źródła, głównie z powodu kodowania wyjścia (ta sama fizyka co przy zwykłym `ffmpeg`) — dla długich materiałów stosuj `nice -n 19 ionice -c3 timeout 900` zgodnie z ogólną zasadą serwera produkcyjnego.

## 3. Przegląd opcji istotnych w praktyce

**Definicja „aktywności” (co jest cięte)**:
- `-e, --edit METODA` — domyślnie `audio` (głośność ścieżki dźwiękowej). Warianty: `audio:threshold=N%` (własny próg głośności zamiast domyślnego), `motion` (ruch w obrazie zamiast/obok dźwięku), `none` (nic nie jest automatycznie oznaczane jako ciche — do ręcznego sterowania przez `--cut-out`/`--add-in`, przepis 10).
- `-m, --margin DŁUGOŚĆ` — dokłada bufor wokół sekcji uznanych za „głośne”, żeby nie ucinać końcówek słów (domyślnie `0,2s`). Większy margines = mniej agresywne, bezpieczniejsze cięcie kosztem mniejszej redukcji długości.
- `-s, --smooth MIN_CIĘCIE,MIN_KLIP` — reguły minimalnej długości cięcia/klipu, żeby uniknąć „migotania" (bardzo krótkich wstawek ciszy/dźwięku na przemian).
- `-w:0/-w:1, --when-silent/--when-normal AKCJA` — co zrobić z segmentem cichym/głośnym: domyślnie ciche `cut` (wytnij), głośne `nil` (zostaw bez zmian). Można ustawić `speed:N` zamiast `cut`, żeby **przyspieszyć**, a nie usunąć (przepis 9) — zachowuje ciągłość kontekstu przy prezentacjach, gdzie całkowite wycięcie pauzy bywa zbyt agresywne.
- `--cut-out START,STOP` / `--add-in START,STOP` — ręczne nadpisanie automatycznej decyzji dla konkretnego zakresu czasu, niezależnie od `--edit`.

**Eksport wyniku**:
- `-o, --output PLIK` — bezpośredni render MP4 (domyślne zachowanie bez `--export`).
- `-ex, --export TRYB` — zamiast renderu, zapisz **oś czasu** do dalszej edycji: `kdenlive` (MLT XML), `resolve` (FCPXML — format, który importuje też DaVinci Resolve), `premiere` (XML), `v3` (JSON, wewnętrzny format auto-editora, do programowego przetwarzania dalej). **Każdy z tych trybów eksportu narzuca własne rozszerzenie pliku niezależnie od tego, co podasz w `-o`** — patrz krytyczna pułapka w sekcji 5.
- `--transition dissolve:CZAS` — dodaje przenikanie na cięciach zamiast twardego cięcia (kosmetyczne wygładzenie).

**Diagnostyka (podkomendy, nie flagi — składnia `auto-editor PODKOMENDA plik`, nie `auto-editor plik PODKOMENDA`)**:
- `--stats`/`--preview` — podsumowanie cięć **bez zapisu wyniku**: długość przed/po, liczba i rozmiar klipów/cięć — **zawsze uruchamiaj to jako pierwszy krok**, zanim zlecisz pełny render, żeby sprawdzić, czy ustawienia dają sensowny efekt.
- `auto-editor levels --edit METODA plik` — surowe wartości poziomu (głośność/ruch) klatka po klatce, do własnej analizy/wizualizacji.
- `auto-editor subdump plik` — zrzut wewnętrznych danych montażowych.
- `auto-editor info plik` / `auto-editor desc plik` — informacje o pliku źródłowym.

## 3a. Dobór progu i marginesu — pomiar zamiast zgadywania (sprawdzone 02.10.2026)

Materiał: 53,1 s „wykładu” — 7 zdań lektora (XTTS — wycofany 02.10.2026, dziś `python-lektor-chatterbox`; 94 słowa) z pauzami 0,4–3,0 s i szumem tła
ok. −50 dBFS, jako MP4. Kontrola zrozumiałości: whisperx turbo + `wer.py` (skill `whisperx`).

| `--edit audio:threshold=` | `--margin` | Wynik | Tempo mowy | WER |
|---|---|---|---|---|
| 0.04 (domyślny) | 0.2s (domyślny) | 44,6 s (−16%) | 2,11 słowa/s | 4,3% |
| 0.04 | 0s | 38,5 s (−27%) | 2,44 słowa/s | 4,3% |
| 0.04 | 0.5s | 48,2 s (−9%) | 1,95 słowa/s | 5,3% |
| 0.15 | 0.2s | 43,7 s | — | 4,3% |
| 0.01 | 0.2s | 53,1 s — **nic nie wycięte** | — | 5,3% |

Jak to czytać:
- **Próg działa względem szczytu pliku**, a szum tła ma swoje szczyty: przy tle −50 dBFS próg 0,01
  (1% szczytu) leżał poniżej szumu i nic nie zostało wycięte. Próg musi leżeć między poziomem tła
  a mową. Policz go:

  ```bash
  python-dzwiek /danaco-nexus/danaco-programs/katalog/skille/auto-editor/references/prog.py nagranie.mp4
  # tło 0.007, mowa 0.273 szczytu; proponowany próg 0.045 (średnia geometryczna)
  ```
- **Margines decyduje o rytmie.** Lektor naturalnie mówi ok. 2–2,5 słowa/s z pauzami między
  zdaniami. Margines 0,2 s dał 2,11 słowa/s (rytm lektora), 0 s — 2,44 (wycięte także oddechy
  wewnątrz zdań: mowa „zszyta”, męcząca), 0,5 s — dużo ciszy zostaje. Zrozumiałość (WER) nie
  zmieniła się — ucięte końcówki słów zdarzają się przy prawdziwych nagraniach z cichymi
  spółgłoskami („-ść”, „-ch”), nie przy syntezie; tam zostań przy 0,2–0,3 s.
- Wywiad, podcast: margines 0,3 s albo przyspieszenie ciszy (`-w:0 speed:3`, przepis 9) zamiast
  wycinania — rozmowa zachowuje oddech. Wykład/szkolenie z długimi przerwami: domyślne ustawienia.
- Zawsze najpierw `--stats` (przepis 1): procent wyciętego materiału. Więcej niż 30–35% przy
  zwykłej mowie zwykle oznacza za wysoki próg albo zbyt mały margines.

Kontrola po cięciu: tempo `liczba_słów / czas` (whisperx podaje słowa), odsłuch 3–4 miejsc cięcia,
WER względem transkrypcji oryginału (gdy różni się o więcej niż 2 punkty — coś ucięto).
Oś czasu do poprawek ręcznych: `--export shotcut -o os.mlt` (sprawdzone: `melt os.mlt -consumer
avformat:wynik.mp4` dało 44,65 s, tyle co bezpośredni render) albo `--export kdenlive`.

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Materiał testowy: 7,9-sekundowe nagranie 480×270 zbudowane z dwóch fragmentów mowy syntetycznej po polsku (`espeak-ng -v pl`) rozdzielonych ciszą 2,0 s i 1,5 s, zmiksowane z obrazem testowym przez `ffmpeg9`.

**1. Podgląd statystyk cięcia bez zapisywania wyniku (zawsze pierwszy krok)**
```
auto-editor nagranie.mp4 --stats
```
Wynik: `length: input 0:00:07.88 → output 0:00:04.48 (56.85%)`, `clips: amount 2` (dwa wykryte fragmenty mowy), `cuts: amount 2` — dokładnie zgodne z konstrukcją materiału testowego (dwa fragmenty mowy, dwie przerwy). Potwierdza, że wykrywanie ciszy działa poprawnie, zanim poniesiesz koszt pełnego renderu.

**2. Domyślne wycięcie ciszy (margines 0,2 s)**
```
auto-editor nagranie.mp4 -o wyciete.mp4 --no-open
```
Wynik: 124 ms, plik wyjściowy 4,48 s (zgodnie ze statystykami z przepisu 1). `--no-open` zapobiega próbie otwarcia pliku w domyślnym odtwarzaczu systemowym (zbędne/niedziałające na serwerze bezokiennym).

**3. Większy margines — bezpieczniejsze, mniej agresywne cięcie**
```
auto-editor nagranie.mp4 --margin 0.4sec -o wyciete-margines.mp4 --no-open
```
Wynik: 141 ms, 5,08 s (dłużej niż przepis 2, bo większy bufor wokół mowy zostawia więcej ciszy na krawędziach) — do materiałów, gdzie ucięcie końcówki słowa byłoby zauważalne, zwiększ margines kosztem mniejszej redukcji długości.

**4. Własny próg głośności (czulszy/mniej czuły na ciche dźwięki)**
```
auto-editor nagranie.mp4 --edit "audio:threshold=10%" -o wyciete-prog.mp4 --no-open
```
Wynik: 116 ms, 4,48 s (na tym materiale testowym wynik identyczny jak margines domyślny — na materiale z realnym szumem tła próg 10% zamiast domyślnego będzie wyraźnie zmieniał, co uznane jest za „ciszę”; testuj próg na reprezentatywnym fragmencie z prawdziwym szumem tła studia/pokoju).

**5. Eksport osi czasu do Kdenlive**
```
auto-editor nagranie.mp4 --export kdenlive -o oś-kdenlive.mlt --no-open
```
**Pułapka potwierdzona w próbie**: plik faktycznie zapisany jako `oś-kdenlive.kdenlive`, **nie** `.mlt` jak podano w `-o` — auto-editor bierze tylko rdzeń nazwy (przed ostatnią kropką) i doklej własne wymagane rozszerzenie dla trybu `kdenlive` (`.kdenlive`). Zawartość: poprawny XML MLT (`<mlt ... producer="main_bin">`), gotowy do otwarcia w Kdenlive z zachowanymi cięciami.

**6. Eksport do DaVinci Resolve (FCPXML)**
```
auto-editor nagranie.mp4 --export resolve -o oś-resolve.xml --no-open
```
Zapisany jako `oś-resolve.fcpxml` (analogiczna pułapka rozszerzenia). Zawartość potwierdzona: `<fcpxml version="1.11">` z pełną strukturą `resources`/`asset` wskazującą na oryginalny plik źródłowy bezwzględną ścieżką — DaVinci Resolve importuje ten format natywnie (Final Cut Pro XML, standard wymiany osi czasu między NLE).

**7. Eksport do Adobe Premiere**
```
auto-editor nagranie.mp4 --export premiere -o oś-premiere.xml --no-open
```
Zapisany poprawnie jako `.xml` — **ale to przypadek, nie reguła**: dodatkowy test z celowo błędnym rozszerzeniem (`-o plik.mlt --export premiere`) też dał w wyniku plik `.xml`, potwierdzając, że **tryb `premiere` również zawsze wymusza własne rozszerzenie (`.xml`)**, niezależnie od tego, co podano — po prostu w pierwszym teście przypadkiem się zgodziło.

**8. Eksport surowej osi czasu jako JSON (do dalszego przetwarzania programowego)**
```
auto-editor nagranie.mp4 --export v3 -o dane.json --no-open
```
Zapisany jako `dane.v3` (nie `.json`, ta sama pułapka rozszerzenia). Zawartość to w pełni poprawny JSON (`{"version": "3", "templateFile": "nagranie.mp4", "timebase": "25/1", ...}`) — do wczytania w Pythonie wystarczy `json.load()` niezależnie od rozszerzenia na dysku.

**9. Przyspieszenie ciszy zamiast wycięcia (zachowanie kontekstu prezentacji)**
```
auto-editor nagranie.mp4 --edit audio -w:0 "speed:3" -o przyspieszone.mp4 --no-open
```
Wynik: 456 ms, 5,6 s (dłuższy niż twarde cięcie z przepisu 2, bo cisza jest **przyspieszona 3×**, nie usunięta) — dobra opcja do materiałów, gdzie całkowite usunięcie pauzy ucina naturalny rytm wypowiedzi (np. webinar z przerwami na oddech mówcy), a chcesz tylko skrócić, nie eliminować.

**10. Ręczne wskazanie fragmentu do wycięcia, niezależnie od automatycznej detekcji**
```
auto-editor nagranie.mp4 --edit none --cut-out 0,2sec -o reczne-ciecie.mp4 --no-open
```
`--edit none` wyłącza automatyczne wykrywanie ciszy całkowicie, `--cut-out` wycina tylko jawnie wskazany zakres (tu: pierwsze 2 sekundy) — przydatne do usunięcia konkretnego fragmentu (np. przejęzyczenia, materiału poufnego) niezależnie od głośności.

**11. Surowe poziomy głośności klatka po klatce (analiza własna)**
```
auto-editor levels --edit audio nagranie.mp4
```
**Uwaga o kolejności argumentów**: podkomendy (`levels`, `subdump`, `info`, `desc`) idą **przed** nazwą pliku (`auto-editor levels plik`, nie `auto-editor plik levels` — to drugie kończy się błędem „Input file must have an extension: levels”, bo parser próbuje potraktować nazwę podkomendy jako plik wejściowy). Wynik: ciąg wartości 0–1 (znormalizowana głośność), pierwsze wartości bliskie zeru w ciszy startowej, rosnące przy mowie (`0.00009 → 0.098 → 0.346 → 0.574...`) — surowe dane do własnej wizualizacji/analizy progu.

**12. Zrzut wewnętrznych danych montażowych**
```
auto-editor subdump nagranie.mp4
```
Ta sama zasada kolejności co w przepisie 11 (podkomenda przed plikiem). Na materiale testowym zwrócił pustą/minimalną strukturę — użyteczność rośnie na materiałach z już istniejącymi (np. wcześniej zaimportowanymi) danymi montażowymi do zrzutu i inspekcji.

## 5. Jakość studyjna, wydajność, limity, pułapki

- **KRYTYCZNA PUŁAPKA — eksport osi czasu ignoruje podane rozszerzenie**: potwierdzone dla `kdenlive` (wymusza `.kdenlive`), `resolve` (wymusza `.fcpxml`) i `premiere` (wymusza `.xml`) oraz `v3` (wymusza `.v3`) — auto-editor bierze **tylko rdzeń nazwy** z `-o` (wszystko przed ostatnią kropką) i doklej własne, stałe rozszerzenie właściwe dla wybranego trybu eksportu, **całkowicie ignorując rozszerzenie, które podałeś**. W skrypcie automatyzacji nigdy nie zakładaj nazwy pliku wyjściowego na podstawie tego, co przekazałeś w `-o` przy `--export` innym niż domyślny render wideo — zamiast tego po wywołaniu przeszukaj katalog roboczy (`find . -newer plik-wejsciowy`) albo skonstruuj oczekiwaną nazwę na podstawie rdzenia + znanego rozszerzenia trybu (`.kdenlive`/`.fcpxml`/`.xml`/`.v3`).
- **Pułapka kolejności podkomend**: `levels`/`subdump`/`info`/`desc` to **podkomendy**, nie flagi — muszą wystąpić **przed** nazwą pliku wejściowego, inaczej parser myli nazwę podkomendy z brakującym rozszerzeniem pliku wejściowego i zwraca mylący błąd.
- **Automatyczne cięcie to punkt startowy, nie finalny montaż**: nawet przy dobrze dobranym progu/marginesie warto przejrzeć wynik (zwłaszcza granice cięć) przed publikacją — algorytm głośnościowy nie rozumie treści, tylko poziom sygnału; ciche, ale ważne fragmenty mowy (szept, ważna pauza dramaturgiczna) mogą zostać błędnie uznane za ciszę do wycięcia.
- **Wydajność**: wszystkie testowane operacje na 7,9-sekundowym materiale trwały 3 ms (diagnostyka) do 456 ms (render z filtrem prędkości) — narzut dominuje kodowanie wyjściowe (ta sama fizyka co zwykły `ffmpeg`), nie sama analiza cięć, która jest praktycznie natychmiastowa nawet na długich materiałach.
- **Limit progu głośności na cichym materiale testowym**: na materiale ze sztucznie generowaną ciszą (zera cyfrowe) różnica między progami 0% a 10% może być niewidoczna (przepis 4) — na prawdziwym nagraniu z szumem tła pokoju/mikrofonu próg ma znacznie większe znaczenie praktyczne; zawsze kalibruj na reprezentatywnym fragmencie materiału produkcyjnego, nie na sztucznej ciszy.

## 6. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch „szybki webinar/wywiad do publikacji”**: nagranie źródłowe → `auto-editor nagranie.mp4 --stats` (kontrola przed pełnym przetworzeniem) → `auto-editor nagranie.mp4 -o wstepnie-przyciete.mp4` (render) → `ffmpeg9` (napisy `drawtext`/`subtitles`, formaty social) → `c2patool` jeśli materiał wymaga oznaczenia AI (np. lektor syntetyczny) → publikacja.

**Łańcuch „zgrubny montaż → ręczna dopieszczenie”**: nagranie źródłowe → `auto-editor --export kdenlive` (oś czasu z automatycznymi cięciami) → import wynikowego `.kdenlive` do `kdenlive` (GUI po stronie montażysty) → ręczna korekta cięć, dodanie efektów/przejść → `melt` (finalny render osi czasu).

**Weryfikacja wyniku bez GUI**:
- `ffprobe9 -v error -show_entries format=duration -of csv=p=0 plik.mp4` — porównaj rzeczywistą długość wyniku z oczekiwaną z `--stats`.
- Odsłuch/przegląd granic cięć: wyeksportuj kilka klatek wokół każdego punktu cięcia (`ffmpeg9 -ss CZAS -i plik -frames:v 1 klatka.jpg`) do szybkiej wizualnej kontroli, czy cięcie nie ucina istotnej treści.
- Dla eksportu osi czasu: sprawdź, czy plik faktycznie powstał pod nazwą z wymuszonym rozszerzeniem (`find . -name "RDZEN.*"`), zanim zgłosisz błąd braku pliku.

## 7. Licencja

auto-editor: otwarte oprogramowanie (projekt WyattBlue/auto-editor) — dokładny tekst licencji nie był dostępny do zweryfikowania w tej instalacji (brak pliku LICENSE dołączonego do binarium); przed użyciem w kontekście wymagającym formalnej zgodności licencyjnej sprawdź aktualną licencję w repozytorium źródłowym projektu. Program wewnętrznie korzysta z FFmpeg — komponenty FFmpeg mają własne, opisane w skillu `ffmpeg-9` licencje.
