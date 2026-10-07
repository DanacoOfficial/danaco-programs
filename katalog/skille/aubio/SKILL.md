---
name: aubio
description: "Analiza dźwięku niskiego poziomu — wykrywanie początków dźwięków (onset), tempo i uderzenia (beat/tempo), wysokość dźwięku (pitch, z konwersją Hz/MIDI/cent), transkrypcja prostych melodii do nut MIDI (notes), wykrywanie cichych/głośnych fragmentów (quiet), współczynniki MFCC do dalszej klasyfikacji dźwięku oraz cięcie pliku audio dokładnie w wykrytych punktach (aubiocut). Sięgaj po ten skill przy montażu wideo/muzyki \"na rytm\" (cięcia zsynchronizowane z beatem), przy analizie tempa utworu przed doborem podkładu, przy prostej transkrypcji melodii monofonicznej, albo gdy inne narzędzie (np. `melt`/`ffmpeg9`) potrzebuje gotowej listy znaczników czasu wygenerowanej z analizy audio. Nie mylić z `demucs` (rozdzielanie na ścieżki: wokal/bas/perkusja — inny cel) ani z `librosa` w środowisku `python-dzwiek` (biblioteka programistyczna o szerszym zakresie, gdy potrzeba więcej niż gotowe polecenia CLI)."
---

# aubio — analiza dźwięku: onset, tempo, pitch, notes, quiet, mfcc, cut

## 1. Do czego to służy i kiedy sięgać

**Skala tego skilla**: `aubio` to celowo mały, gęsty skill — sam program ma wąski, dobrze
zdefiniowany zakres (analiza sygnału, nie generowanie/edycja dźwięku), więc głębia tego dokumentu
pochodzi z dokładnego przetestowania **każdej** z ośmiu analiz na materiale o znanych z góry
właściwościach, nie z sztucznego mnożenia liczby przykładów na tej samej funkcji.

`aubio` to mały, wyspecjalizowany zestaw analiz sygnału audio, dostępny na dwa sposoby na tym
serwerze: jako **jedno polecenie z podkomendami** (`aubio onset|pitch|beat|tempo|notes|mfcc|
melbands|quiet|cut`, interfejs Python nad biblioteką `libaubio`) oraz jako **osobne, starsze
binaria** (`aubioonset`, `aubiopitch`, `aubiotrack`, `aubioquiet`, `aubionotes`, `aubiocut`,
`aubiomfcc`) z nieco inną, własną składnią flag — oba źródła tej samej analizy, ten skill koncentruje
się na nowszym, ujednoliconym `aubio <podkomenda>`, z wyjątkiem cięcia plików (`aubiocut` — sekcja 3
wyjaśnia dlaczego).

**Mocne strony**: każda z ośmiu analiz to osobny, mały, szybki algorytm (nie ciężki model AI) —
działają w czasie rzeczywistym nawet na CPU, dają liczbowy, precyzyjny wynik (znaczniki czasu, Hz,
numery MIDI) gotowy do dalszego przetwarzania programowego, bez potrzeby interpretacji wzrokowej
wykresu. To narzędzie **analityczne**, nie generujące/przetwarzające dźwięk — wynik to zawsze liczby/
znaczniki czasu (z wyjątkiem `aubiocut`, które fizycznie tnie plik).

**Dwie rodziny poleceń, jeden silnik**: warto rozumieć, że `aubio <podkomenda>` (nowszy interfejs
Python) i starsze binaria (`aubioonset`, `aubiopitch`, `aubiotrack`, `aubioquiet`, `aubionotes`,
`aubiomfcc`, `aubiocut`) to **ten sam** silnik analizy `libaubio` w C, tylko z dwiema różnymi
powłokami wiersza poleceń rozwijanymi w różnym czasie — dają identyczne wyniki liczbowe dla tych
samych parametrów, różnią się wyłącznie składnią flag. Ten skill dokumentuje nowszy, spójniejszy
interfejs `aubio <podkomenda>` jako główny, z wyjątkiem `aubiocut` (sekcja 3) — ale napotkanie
starszej nazwy binarki w istniejącym skrypcie/dokumentacji zewnętrznej nie oznacza innego programu,
tylko inny "dialekt" wywołania tego samego algorytmu.

## 2. Kiedy NIE używać i czym zastąpić

- **Rozdzielenie nagrania na wokal/bas/perkusję/resztę** → `demucs` — zupełnie inny cel (separacja
  źródeł, nie analiza cech pojedynczego sygnału).
- **Transkrypcja melodii polifonicznej** (wiele nut naraz, akordy) → `aubio notes` obsługuje tylko
  materiał **monofoniczny** (jedna nuta na raz, jak w przepisie 7); akordy/polifonia wymagają
  poważniejszych modeli transkrypcji (poza zakresem tego narzędzia).
- **Rozpoznawanie mowy/muzyki jako gatunku/treści** → to zadanie dla modeli klasyfikacji (np. przez
  cechy MFCC z `aubio mfcc` jako **wejście** do własnego klasyfikatora w `python-dzwiek`, nie coś,
  co `aubio` robi samo z siebie).
- **Precyzyjne strojenie instrumentu w czasie rzeczywistym** → `aubio pitch` daje surowe dane, ale
  nie ma trybu interaktywnego/wizualnego stroika — do tego dedykowane narzędzia poza tym rejestrem.
- **Potrzebna biblioteka programistyczna z większą kontrolą** (własne okna analizy, łączenie z innymi
  przekształceniami) → `librosa` w środowisku `python-dzwiek` (`/danaco/programy/dzwiek/python-dzwiek/srodowisko/
  bin/python`) daje pełny dostęp programistyczny; `aubio` CLI to gotowe polecenia na typowe pytania,
  nie framework.

## 3. Uruchamianie na serwerze Nexusa

Wszystkie podkomendy `aubio` oraz `aubiocut` są zwykłymi poleceniami CLI w `PATH` przez pakiet
systemowy (`/usr/bin`) — nie potrzeba żadnego środowiska Pythona domeny (`srodowiska/dzwiek` itp.) do
samego wywołania, mimo że `aubio` jest wewnętrznie napisane w Pythonie z rozszerzeniem C.

| Polecenie | Ścieżka | Wersja potwierdzona |
|---|---|---|
| `aubio` | `/danaco/programy/bin/aubio` | 0.4.9 |
| `aubiocut` | `/danaco/programy/bin/aubiocut` | ta sama biblioteka `libaubio` 0.4.9 |

**Dlaczego `aubiocut`, a nie `aubio cut`**: podkomenda `aubio cut` w tej wersji istnieje tylko do
**wykrywania** punktów cięcia (te same dane co `aubio onset`) — **fizyczne cięcie pliku** na osobne
pliki `.wav` robi wyłącznie starszy, osobny program `aubiocut`, z **własną** składnią flag (`-O`
zamiast `-m` dla metody, `-c`/`--cut` jako przełącznik zapisu — sekcja 6, krytyczna pułapka
potwierdzona testem). Traktuj `aubiocut` jako naturalne dopełnienie `aubio onset`/`aubio beat`, nie
jako coś niezależnego.

Wszystko działa lokalnie na CPU, bez sieci, bez modeli AI (algorytmy sygnałowe, nie uczenie
maszynowe) — każda analiza pliku kilkusekundowego zamyka się poniżej sekundy. Wejście: dowolny format
odczytywany przez `libsndfile`/`ffmpeg` pod spodem (WAV bezpiecznie zawsze, dla innych formatów
sprawdź, czy `aubio` sam poradzi sobie z dekodowaniem, czy najpierw potrzeba `ffmpeg9 -i wejscie.mp3
-ar 44100 wejscie.wav`).

## 4. Przegląd opcji istotnych w praktyce

Wspólne dla większości podkomend `aubio <cmd>`: `-i`/`--input PLIK` (albo plik jako argument
pozycyjny — oba działają identycznie), `-r`/`--samplerate CZĘSTOTLIWOŚĆ` (wymuszenie innej
częstotliwości próbkowania niż natywna pliku), `-H`/`--hopsize`/`-B`/`--bufsize` (rozmiar okna
analizy — mniejszy hopsize = więcej punktów danych, wolniej), `-T`/`--time-format
samples|ms|seconds` (jednostka znaczników czasu na wyjściu, domyślnie sekundy).

**`onset`**: `-m`/`--method default|energy|hfc|complex|phase|specdiff|kl|mkl|specflux` (algorytm
wykrywania nowości sygnału — różne metody lepiej pasują do różnych typów materiału: `hfc` dobre do
perkusji/uderzeń, `complex`/`phase` do materiału tonalnego), `-t`/`--threshold` (czułość — niższy próg
= więcej wykryć, także fałszywych), `-s`/`--silence` (próg ciszy w dB poniżej którego nic nie jest
wykrywane), `-M`/`--minioi` (minimalny odstęp między kolejnymi wykryciami — filtr przeciw
"drganiom").

**`pitch`**: `-m default|yinfft|yin|mcomb|fcomb|schmitt` (algorytm estymacji wysokości), `-u`/
`--pitch-unit Hz|midi|bin|cent` (jednostka wyniku — `midi` wygodne do dalszej pracy nutowej, `Hz`
do raportu dla człowieka).

**`notes`**: bez własnych flag metody — łączy wewnętrznie detekcję onsetów i wysokości, wynik to
trójki `[numer_MIDI, czas_początku, czas_końca]` per wykryta nuta.

**`quiet`**: `-s`/`--silence PRÓG_DB` — jedyny naprawdę istotny parametr; wynik to znacznik `NOISY:
CZAS` przy pierwszym przejściu z ciszy do dźwięku powyżej progu (kalibracja progu — przepis 10).

**`aubiocut`**: `-O`/`--onset-method` (jak `-m` w `aubio onset`, ale inna nazwa flagi!), `-t`/
`--threshold`, `-o`/`--output KATALOG` (gdzie zapisać wycinki), **`-c`/`--cut`** (patrz krytyczna
pułapka, sekcja 6 — bez tej flagi program tylko **wypisuje** znaczniki, nic nie zapisuje),
`-b`/`--beat` (tnij wg lokalizacji uderzeń zamiast onsetów), `--cut-every-nslices`/
`--cut-until-nslices` (grupowanie kilku wykryć w jeden większy wycinek zamiast ciąć na każdym).

### 4.1 Dobór metody — krótki przewodnik decyzyjny

Bez dostępu do dokumentacji akademickiej każdej metody, praktyczna reguła sprawdzona w tej partii:
zacznij zawsze od metody **domyślnej** (`default` dla `onset`/`pitch`) — w testach (przepisy 6–7) dała
czystszy, szybciej stabilizujący się wynik niż `yin` na prostym materiale tonalnym. Sięgaj po
alternatywy dopiero gdy domyślna zawodzi na **konkretnym** materiale: `hfc` (high frequency content)
dla materiału perkusyjnego/uderzeniowego o wyraźnych atakach (werble, klaśnięcia) — reaguje mocniej na
nagłe zmiany energii w wysokich częstotliwościach; `complex`/`phase` dla materiału tonalnego/melodycznego,
gdzie zmiany fazy sygnału niosą więcej informacji o nowym zdarzeniu niż sama energia; `specflux`/`kl`/
`mkl` dla materiału o złożonym widmie (miks wielu instrumentów), gdzie liczy się zmiana **kształtu**
widma, nie tylko jego głośności. Dla `pitch`: `yinfft` (wariant YIN liczony w dziedzinie
częstotliwości) bywa szybszy obliczeniowo niż klasyczny `yin` przy zachowaniu podobnej dokładności —
dobry pierwszy wybór **zamiast** `yin`, jeśli domyślna metoda nie satysfakcjonuje; `mcomb`/`fcomb`
(grzebieniowe) i `schmitt` (prosty detektor przejść przez zero) to specjalizowane warianty dla
konkretnych typów sygnału (niska częstotliwość podstawowa, sygnały o bardzo regularnym kształcie fali)
— testuj je dopiero, gdy żadna z powyższych nie daje sensownego wyniku na Twoim materiale.

## 5. Przepisy krok po kroku (przetestowane na ns341156, 2026-09-28)

Materiał testowy w pełni syntetyczny (`sox`), odtwarzalny skryptem `proby/przygotowanie-materialu.sh`:
`klikniecia.wav` (8 kliknięć co ~0,5 s = 120 BPM), `ton440.wav` (czysty ton 440 Hz/A4, 2 s),
`melodia.wav` (C4-E4-G4, po 0,3 s każda), `cichy_glosny.wav` (1 s cicho + 1 s głośno). Pełny log w
`proby/log-przebieg.txt`.

**1. Wersja**
```bash
aubio --version
```
Wynik: `aubio version 0.4.9`.

**2. Wykrywanie początków dźwięków**
```bash
aubio onset klikniecia.wav
```
Wynik: 8 znaczników czasu (`0.000000` … `3.493401`) — dokładnie tyle, ile kliknięć zaprojektowano w
pliku, w odstępach bliskich 0,5 s.

**3. Ta sama analiza, inna metoda i próg**
```bash
aubio onset -m hfc -t 0.3 klikniecia.wav
```
Wynik: te same 8 zdarzeń, znikomo inne znaczniki czasu (`0.492109` zamiast `0.492336`) — wybór metody
wpływa na precyzję, nie tylko na liczbę wykryć.

**4. Tempo**
```bash
aubio tempo klikniecia.wav
```
Wynik: `120.74 bpm (uncertain)` — zaprojektowane tempo to dokładnie 120 BPM (8 kliknięć / 4 s × 60),
trafione niemal idealnie; etykieta `(uncertain)` to uczciwa informacja o pewności estymacji na
krótkim materiale, nie błąd.

**5. Lokalizacja uderzeń**
```bash
aubio beat klikniecia.wav
```
Wynik: tylko 5 znaczników, zaczynając od `1.508458` — algorytm śledzenia potrzebuje "rozpędzenia się"
na kilku pierwszych cyklach; na 4-sekundowym materiale pierwsza ok. 1,5 s to faza kalibracji, nie
pominięcie danych.

**6. Wysokość dźwięku — zbieżność metody domyślnej**
```bash
aubio pitch ton440.wav
```
Wynik: start `463.75 Hz` → stabilizacja `440.76 Hz` po ok. 40 ms (naturalny czas potrzebny
algorytmowi na "zobaczenie" pełnego okresu fali od ataku dźwięku).

**7. Wysokość dźwięku — metoda yin, porównanie**
```bash
aubio pitch -m yin ton440.wav
```
Wynik: znacznie mniej stabilny start — `57.46`, `86.22`, `172.60`, następnie **`88200.000000`**
(dokładnie częstotliwość próbkowania pliku — klasyczny artefakt/sentinel YIN przy braku pewnego
kandydata w danej ramce), dopiero od ~23 ms stabilne `441.80`→`440.02 Hz`. **Wniosek z bezpośredniego
porównania**: na tym materiale metoda domyślna zbiegła szybciej i bez wartości odstających — zawsze
testuj kilka metod na własnym materiale zamiast zakładać, która będzie najlepsza.

**8. Wysokość w jednostkach MIDI**
```bash
aubio pitch -u midi ton440.wav
```
Wynik: stabilizacja ok. `69.07` — MIDI 69 to dokładnie A4/440 Hz, potwierdza poprawność konwersji
jednostek.

**9. Transkrypcja prostej melodii**
```bash
aubio notes melodia.wav
```
Wynik: trzy nuty rozpoznane z **dokładnymi** numerami MIDI: `60.0` (C4), `64.0` (E4), `67.0` (G4),
każda z przedziałem czasu (`0.029025`–`0.342494` itd.) zgodnym z zaprojektowanym plikiem (segmenty po
0,3 s). Pełna zgodność z projektem materiału.

**10. Wykrywanie przejścia cisza→hałas — kalibracja progu**
```bash
aubio quiet -s -20 cichy_glosny.wav   # -> NOISY: 0.998458 (trafione: granica zaprojektowana na 1.0s)
aubio quiet -s -30 cichy_glosny.wav   # -> NOISY: 0.000000 (prog za lagodny - caly plik "głośny")
```
Wynik: próg `-20` dB poprawnie zlokalizował granicę cichej/głośnej połowy pliku; próg `-30` dB
(bardziej permisywny) uznał już pierwszą, "cichą" połowę za wystarczająco głośną. Zawsze kalibruj
`-s` na próbce reprezentatywnej dla realnego materiału, nie ufaj wartości domyślnej bez sprawdzenia.

**11. Współczynniki MFCC**
```bash
aubio mfcc ton440.wav
```
Wynik: 13 współczynników na ramkę (np. `-11.94, 5.40, 0.67, ...`) — wektor cech do dalszego
przetwarzania (klasyfikacja/porównanie barwy dźwięku w innym narzędziu), nie do bezpośredniej
interpretacji "na oko".

**12. Cięcie pliku — krytyczna pułapka brakującej flagi `-c`**
```bash
aubiocut -i klikniecia.wav -o pociete          # BEZ -c
```
Wynik: `found 8 timestamps...` + lista znaczników — **ale katalog `pociete/` pozostaje pusty**, zero
plików zapisanych, **bez żadnego błędu ani ostrzeżenia**.
```bash
aubiocut -c -i klikniecia.wav -o pociete       # Z -c/--cut
```
Wynik: `found 8 timestamps...`, **`created 8 slices from klikniecia.wav`**, 8 plików
`klikniecia_0000.000000.wav` … `klikniecia_0003.493175.wav` (nazwane wg oryginału + znacznika czasu)
poprawnie zapisanych. **Flaga `-c`/`--cut` jest obowiązkowa do fizycznego zapisu** — bez niej program
działa wyłącznie w trybie podglądu, mimo nazwy sugerującej, że tnie od razu.

**13. Energie w pasmach melowych**
```bash
aubio melbands ton440.wav
```
Wynik: 40 współczynników energii na ramkę, z wyraźnym **szczytem** w pasmach o indeksach 2–5
(`0.66`, `0.82`, `0.81`, `0.59`) — dokładnie tam, gdzie na skali melowej mieści się energia czystego
tonu 440 Hz, reszta pasm bliska zeru. `melbands` różni się od `mfcc` tym, że daje **energie surowe**
per pasmo (łatwiejsze do intuicyjnej interpretacji "gdzie jest energia dźwięku"), podczas gdy `mfcc`
stosuje dodatkowo transformatę kosinusową (kompresja informacji, mniej intuicyjna, ale standardowa
jako wejście do klasyfikatorów uczenia maszynowego — obie wartości warto znać, żeby świadomie wybrać właściwą do
konkretnego dalszego zastosowania, zamiast kopiować jedną z nich bez zastanowienia).

## 5a. Na prawdziwej muzyce — porównanie i decyzje (sprawdzone 02.10.2026)

Przepisy wyżej używają sygnałów syntetycznych. Na 60-sekundowych fragmentach pięciu utworów
Kevina MacLeoda (CC BY) porównano tempo z `aubio tempo`, `aubio beat`, essentia
(`RhythmExtractor2013`) i siecią `beat_this` (skill `python-dzwiek`, przepis 4); F = zgodność
uderzeń aubio z uderzeniami beat_this (tolerancja 70 ms, 1 = identyczne).

| Utwór (charakter) | beat_this | aubio tempo | aubio beat | essentia | F |
|---|---|---|---|---|---|
| Cloud Dancer (pop/elektronika 4/4) | 107,1 | 106,4 | 108,1 | 107,0 | 0,96 |
| Werq (taneczny) | 125,0 | 125,1 | 126,7 | 125,0 | 0,99 |
| Spy Groove (funk) | 115,4 | 114,4 | 116,6 | 114,9 | 0,96 |
| Slow Jam (swing, synkopy) | 142,9 | 147,6 | 152,5 | 150,0 | 0,81 |
| Feather Waltz (walc 3/4, rubato) | 48,8 | 132,8 | 134,0 | 117,6 | 0,18 |

Wnioski:
- **Muzyka z wyraźnym rytmem 4/4** — aubio zgadza się z siecią neuronową (F 0,96–0,99, tempo ±1 BPM):
  wystarczy do montażu na rytm i katalogowania BPM; jest najszybsze (bez modelu).
- **Swing, synkopy** — rozbieżność 5–10 BPM między metodami; **metrum 3/4, rubato** — każda metoda
  podała co innego (49, 118, 133). Tempo takiego utworu nie jest „faktem z jednej komendy”.
- Tempo z mediany odstępów `aubio beat` jest stabilniejsze niż etykieta `aubio tempo` na krótkich
  fragmentach; liczbę w okolicy 60–80 i 120–160 sprawdzaj pod kątem pomyłki ×2.

Kontrola odsłuchowa wykrytych uderzeń — nałóż kliknięcia na muzykę i posłuchaj (albo daj
człowiekowi do odsłuchu):

```bash
aubio beat utwor.wav > uderzenia.txt
python-dzwiek /danaco/programy/katalog/skille/aubio/references/klik.py utwor.wav uderzenia.txt kontrola.wav
# 103 kliknięć — kliknięcia mają wypadać na stopie/werblu; „pływające” kliknięcia = złe tempo
```

Onsety do cięć: na tanecznym utworze `aubio onset` dał 308 zdarzeń/min (każdy dźwięk hi-hatu),
`-t 0.6` — 259. Do cięć montażowych bierz uderzenia (`beat`) albo początki taktów (beat_this),
nie onsety; onsety służą do efektów zsynchronizowanych z każdym dźwiękiem.

## 6. Jakość, wydajność, limity, typowe pułapki

- **PUŁAPKA KRYTYCZNA POTWIERDZONA TESTEM (przepis 12)**: `aubiocut` bez `-c`/`--cut` **nie zapisuje
  niczego**, mimo poprawnego raportu liczby wykrytych znaczników i braku komunikatu błędu — łatwa do
  przeoczenia usterka **własnego** skryptu agenta, nie narzędzia. Zawsze sprawdzaj **zawartość
  katalogu wyjściowego**, nie tylko kod wyjścia/log tekstowy.
- **Pułapka niespójnych nazw flag między `aubio <cmd>` a `aubiocut`** (sekcja 4): metoda onsetu to
  `-m` w `aubio onset`, ale `-O` (wielka litera) w `aubiocut` — łatwa pomyłka przy przełączaniu się
  między nowszym a starszym interfejsem tego samego narzędzia.
- **Pułapka artefaktów YIN na krótkich/czystych sygnałach** (przepis 7): wartości odstające takie
  jak dokładna częstotliwość próbkowania mogą pojawić się w pierwszych ramkach — zawsze odrzucaj/
  wygładzaj pierwsze kilka wartości pitch-trackingu w dalszym przetwarzaniu, nie bierz pierwszej
  ramki jako reprezentatywnej.
- **Pułapka fazy "rozruchu" `aubio beat`** (przepis 5): brak wykryć w pierwszej sekundzie-dwóch
  krótkiego pliku to normalne zachowanie algorytmu śledzącego, nie błąd/pominięcie danych — na
  dłuższym, realnym nagraniu ten efekt brzegowy ma proporcjonalnie mniejsze znaczenie.
- **Wydajność potwierdzona**: każda analiza plików kilkusekundowych — poniżej 1 sekundy, w tym start
  interpretera Pythona (`aubio` to nakładka Python na `libaubio` w C) — dla wsadowego przetworzenia
  wielu plików liczy się głównie ten narzut startowy, nie sama analiza; rozważ jeden dłuższy proces
  zamiast wielu osobnych wywołań przy masowym przetwarzaniu.
- **Jakość na poziomie studia**: przy montażu "na rytm" (cięcia wideo zsynchronizowane z muzyką) —
  `aubio beat` na **pełnym** utworze (nie fragmencie), z marginesem czasu na fazę rozruchu algorytmu
  (przepis 5) uwzględnionym świadomie, a nie zignorowanym; przy wątpliwych wynikach `tempo`/`beat`
  zawsze sprawdź etykietę `(uncertain)` i rozważ krótszy/dłuższy fragment analizy albo inną metodę.
- **Limit**: `aubio notes` działa tylko na materiale **monofonicznym** — akordy/wielogłosowość dadzą
  niewiarygodny wynik (miesza częstotliwości składowe w jedną estymację), nie zgłaszając tego jako
  ograniczenie w samym wyniku.

- **`aubio tempo`/`beat` → dobór podkładu muzycznego**: przed dobraniem gotowego podkładu z biblioteki
  `media-zasoby` do materiału klienta o znanym charakterze ruchu/tempa, zmierz tempo istniejącej
  ścieżki referencyjnej `aubio tempo` zamiast zgadywać "na ucho" — szybkie, obiektywne kryterium
  doboru.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **`aubio beat`/`aubiocut -c` → `ffmpeg9`/`melt`**: znaczniki czasu z `aubio beat` jako punkty cięcia
  w edycji wideo zsynchronizowanej z muzyką (`ffmpeg9 -ss CZAS -to CZAS -i wejscie.mp4 ...` per
  segment, albo pełna lista do `melt`) — most między analizą audio a montażem wideo bez ręcznego
  wyszukiwania uderzeń na oko na fali dźwiękowej.
- **`aubio mfcc` → własny klasyfikator (`python-dzwiek`)**: cechy MFCC jako wejście do prostego
  porównania podobieństwa brzmienia (odległość euklidesowa między wektorami cech dwóch nagrań) bez
  trenowania pełnego modelu uczenia maszynowego.
- **`aubio onset`/`quiet` → `auto-editor`**: `auto-editor` (osobne narzędzie w rejestrze Nexusa) tnie
  ciszę automatycznie z własną logiką — `aubio quiet`/`aubio onset` dają **surowe** dane do własnej,
  bardziej precyzyjnej logiki cięcia, gdy domyślne zachowanie `auto-editor` nie pasuje do materiału.
- **Weryfikacja wyniku dla agenta**: dla `onset`/`beat`/`notes` — licz linie wyjścia i porównaj z
  oczekiwaną liczbą zdarzeń (np. znana liczba uderzeń w znanym takcie) jako prostą kontrolę
  sensowności; dla `aubiocut -c` — **zawsze** `ls KATALOG_WYJŚCIOWY` po wywołaniu, nigdy nie ufaj
  samemu tekstowi `created N slices` bez potwierdzenia plików na dysku; dla `pitch`/`mfcc` — sprawdź,
  czy wartości mieszczą się w sensownym zakresie dla typu materiału (np. głos ludzki 80–400 Hz), jako
  szybki test "czy w ogóle to ma sens", zanim wynik trafi do dalszego przetwarzania.

- **Materiał testowy w pełni syntetyczny, dlaczego to ma znaczenie**: wszystkie przepisy w tej partii
  użyły dźwięku wygenerowanego `sox`em (tony czyste, ciche piknięcia) — celowo, żeby mieć **znaną z
  góry** poprawną odpowiedź do porównania z wynikiem `aubio` (np. "wiem, że to jest dokładnie 440 Hz,
  więc widzę, jak szybko i dokładnie algorytm to potwierdza"). Na **prawdziwym** nagraniu (głos,
  instrument akustyczny, nagranie z tłem) spodziewaj się więcej szumu w wynikach niż w tych czystych
  próbach — potraktuj czasy stabilizacji i literalne wartości z tej sekcji jako **dolną granicę**
  trudności, nie gwarancję identycznej precyzji na dowolnym materiale.

Brak modeli AI (algorytmy sygnałowe klasyczne, nie uczenie maszynowe), brak zależności od sieci —
cała praca w pełni lokalna i offline.

## 8. Licencja

`aubio`/`libaubio` — GNU General Public License v3 (GPL-3.0), projekt społecznościowy rozwijany od
ponad piętnastu lat, stabilny i szeroko używany w narzędziach analizy audio open source. Używanie jako zewnętrzny proces
wiersza poleceń (wywoływany, nie linkowany z własnym kodem) nie nakłada GPL na projekt korzystający z
jego wyniku — dotyczy to jednak wyłącznie **wywołania** narzędzia; ewentualne linkowanie
`libaubio` bezpośrednio z własnym programem (np. przez bindingi Pythona) już podlega warunkom GPL-3.0
i wymaga odrębnej analizy prawnej przed użyciem w zamkniętym, komercyjnym produkcie dystrybuowanym
klientowi.
