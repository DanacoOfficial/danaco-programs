---
name: napisy-srt
description: Osiem poleceń biblioteki `srt` (Python, pakiet `srt` 3.5.3, MIT) do obróbki plików napisów SubRip (.srt) z wiersza poleceń, bez pisania własnego skryptu — usuwanie duplikatów (`srt-deduplicate`), przesunięcie czasu o stałą wartość (`srt-fixed-timeshift`) albo liniowa korekta dryfu między dwoma punktami (`srt-linear-timeshift`), filtrowanie linii wg wzorca (`srt-lines-matching`), łączenie kilku plików w napisy dwujęzyczne (`srt-mux`), naprawa źle sformatowanego pliku (`srt-normalise`), podgląd czasowy w terminalu (`srt-play`) i dowolne przekształcenie tekstu kodem Python (`srt-process`) — oraz jedno polecenie-rozdzielacz `srt` (w PATH przez `/danaco-nexus/danaco-programs/bin/srt`), które wywołuje te same osiem operacji jako `srt deduplicate`, `srt mux` itd., bez potrzeby pamiętania pełnych ścieżek do ośmiu osobnych binarek. Sięgaj po ten skill zawsze, gdy trzeba poprawić, przesunąć w czasie, oczyścić, scalić albo przetworzyć napisy `.srt` — np. po transkrypcji `whisperx` z dryfującym czasem, przy przygotowaniu napisów dwujęzycznych do wideo klienta, albo przy usuwaniu powielonych linii z automatycznego rozpoznawania mowy.
---

# napisy-srt — osiem poleceń biblioteki `srt` do obróbki napisów `.srt`

## 1. Do czego służy i kiedy sięgać

Pakiet Pythona `srt` (autor: cdown, wersja **3.5.3**, licencja **MIT**) instaluje bibliotekę
programistyczną (`import srt`) **oraz** osiem gotowych poleceń wiersza poleceń — jedno narzędzie na
jedną typową operację na pliku `.srt`, bez potrzeby pisania własnego skryptu Pythona. Wszystkie osiem
żyje w tym samym środowisku wirtualnym co Manim (`wideo/manim/srodowisko`) — to zbieg instalacyjny
(obie biblioteki trafiły do wspólnego venv), nie związek funkcjonalny; nic w tym skillu nie wymaga
Manim ani odwrotnie.

**Osiem poleceń w skrócie:**

| Polecenie | Co robi |
|---|---|
| `srt-deduplicate` | usuwa powielone napisy w zadanym oknie czasowym |
| `srt-fixed-timeshift` | przesuwa **wszystkie** napisy o stałą liczbę sekund (do przodu/tyłu) |
| `srt-linear-timeshift` | liniowa korekta dryfu — różne przesunięcie na początku i końcu |
| `srt-lines-matching` | filtruje linie/napisy pasujące (albo niepasujące) do wzorca Pythona |
| `srt-mux` | scala dwa lub więcej plików `.srt` w jeden (napisy dwujęzyczne) |
| `srt-normalise` | naprawia źle sformatowany plik do w pełni poprawnego SRT |
| `srt-play` | odtwarza napisy z zachowaniem czasu na stdout (podgląd terminalowy) |
| `srt-process` | dowolne przekształcenie treści kodem Python (lambda) |

**Mocne strony:**
- Każde polecenie robi jedną, dobrze zdefiniowaną rzecz — łatwe do złożenia w potok powłoki
  (`srt-normalise -i brzydki.srt | srt-deduplicate -o czysty.srt`, wszystkie czytają domyślnie stdin i
  piszą na stdout, gdy nie podasz `-i`/`-o`).
- `srt-process`/`srt-lines-matching` dają **dowolną** logikę Pythona (`-f 'lambda ...'`) bez pisania
  osobnego pliku `.py` — jedna linia wystarcza do usunięcia tagów HTML, zmiany wielkości liter, filtracji
  po długości linii itd.
- Zero zależności od modeli AI czy sieci — czysto tekstowe operacje na milisekundach czasu i treści,
  działają natychmiastowo nawet na plikach z tysiącami napisów.
- `srt-linear-timeshift` rozwiązuje częsty, realny problem: napisy dobrze zsynchronizowane na początku
  filmu, ale „rozjeżdżające się” pod koniec (typowe przy różnicy liczby klatek na sekundę między źródłem
  napisów a plikiem wideo) — korekta dwupunktowa naprawia to liniowo w jednym poleceniu.

**Kiedy NIE używać i czym zastąpić:**
- **Transkrypcja audio/wideo na napisy od zera** — to `whisperx` (transkrypcja z czasami słów i
  diaryzacją mówców) albo biblioteka `stable-ts` ze środowiska `python-wideo`; te osiem poleceń
  **przetwarza już istniejący** plik `.srt`, nie tworzy go z dźwięku.
- **Osadzenie/wypalenie napisów w obrazie wideo** — to `ffmpeg9` (filtr `subtitles=`) albo `mkvmerge`
  (dołączenie jako osobnej ścieżki do kontenera MKV bez wypalania) — żadne z ośmiu poleceń tego skilla
  nie dotyka samego wideo, tylko plik tekstowy `.srt`.
- **Formaty napisów inne niż SRT** (WebVTT `.vtt`, ASS/SSA z zaawansowanym stylem) — biblioteka `srt`
  czyta i zapisuje wyłącznie SubRip; do VTT/ASS potrzebna konwersja (np. `ffmpeg9 -i wejscie.vtt
  wyjscie.srt` jako krok pośredni, potem te osiem poleceń na wyniku).
- **Edycja wizualna z podglądem wideo w tle** — to Kdenlive/Shotcut (interaktywne, poza automatyzacją
  agenta) — te polecenia są ślepe na treść wideo, operują wyłącznie na czasie i tekście pliku `.srt`.
- **Proste zliczenie/sprawdzenie pliku bez modyfikacji** — czasem szybszy będzie zwykły `grep`/`wc -l`
  na samym pliku tekstowym niż uruchamianie któregokolwiek z tych ośmiu poleceń.

**Zamienniki na serwerze:** `ffmpeg9` (konwersja formatów napisów, wypalanie w obraz), `whisperx`
(transkrypcja od zera), `mkvmerge`/`mkvextract` (dołączanie/wyciąganie ścieżek napisów z kontenera),
`python (wideo)` — środowisko `srodowiska/wideo` z `ffsubsync` do automatycznej synchronizacji napisów
z dźwiękiem metodą korelacji akustycznej (bardziej zaawansowane niż liniowa korekta `srt-linear-
timeshift`, gdy nie znasz dokładnych punktów dryfu).

## 1b. Dobre napisy — normy i kontrola (sprawdzone 02.10.2026)

Polecenia `srt-*` przesuwają i przetwarzają napisy, ale nie oceniają ich jakości. Napisy czyta się
wygodnie, gdy spełniają normy stosowane w telewizji i serwisach VOD:

| Cecha | Norma | Dlaczego |
|---|---|---|
| długość linii | ≤ 42 znaki (pion 9:16: ≤ 32) | oko obejmuje linię bez ruchu głowy |
| liczba linii | ≤ 2 | więcej zasłania obraz |
| prędkość czytania | ≤ 15–17 znaków/s (dzieci ≤ 12) | szybsze plansze znikają przed przeczytaniem |
| czas planszy | 1–7 s | krótsza miga, dłuższa „wisi” |
| przerwa między planszami | ≥ 80 ms (2 klatki przy 25 kl/s) | oko zauważa zmianę planszy |
| łamanie linii | po interpunkcji, bez jednoliterowych wyrazów (a, i, w, z…) na końcu linii | typografia polska |
| treść | zgodna z mową, liczby jak w nagraniu albo cyframi konsekwentnie | — |

Kontrola automatyczna (czysty Python, bez zależności, kod wyjścia 1 przy uwagach):

```bash
python3 /danaco-nexus/danaco-programs/katalog/skille/napisy-srt/references/kontrola_srt.py napisy.srt   # opcje: --znaki 32 --cps 15 …
```

Sprawdzone na napisach z `whisperx --max_line_width 42 --max_line_count 2` (7 plansz):
**18 uwag** — 14 linii po 44–51 znaków, przerwy 20–61 ms, 2 sieroty. Te same słowa przez
`srt_ze_slow.py` (skill `whisperx`, przepis 4): 9 plansz, **1 uwaga** (sierota „i”, której nie da się
usunąć bez przekroczenia 42 znaków — decyzja człowieka: przeredagować albo zostawić).

Naprawa czasów istniejącego pliku (gdy nie masz czasów słów):

```bash
/danaco-nexus/danaco-programs/wideo/manim/srodowisko/bin/python /danaco-nexus/danaco-programs/katalog/skille/napisy-srt/references/napraw_czasy.py we.srt wy.srt
```

Ustawia minimum 1 s na planszę i przerwę 80 ms bez nakładania (w próbie usunęło uwagi o przerwach;
za długich linii nie poprawia — te wymagają ponownego podziału tekstu: z JSON whisperx
`srt_ze_slow.py`, ręcznie albo `srt-process` z własną funkcją).

## 1a. Dziewiąte wejście: rozdzielacz `srt` (jedno polecenie w PATH na wszystkie osiem operacji)

Ten sam pakiet `srt` 3.5.3 instaluje **dziewiąte** polecenie — `srt`, rozdzielacz (dispatcher) bez
własnej logiki obróbki napisów: przyjmuje nazwę operacji jako pierwszy argument i podmienia proces
(`os.execvp`) na odpowiednią binarkę `srt-<operacja>` znalezioną w `PATH`. Różnica względem ośmiu
poleceń `srt-*` opisanych w resztach tego skilla jest wyłącznie **organizacyjna**:

- **`srt` (sam rozdzielacz) jest w `/danaco-nexus/danaco-programs/bin/srt`**, czyli **w PATH z automatu** — działa
  jako zwykłe `srt deduplicate ...`/`srt mux ...` bez pełnej ścieżki i bez konieczności wcześniejszego
  dopisania katalogu `wideo/manim/srodowisko/bin` do `PATH`.
- **Osiem poleceń `srt-*` NIE mają** własnego wpisu w `/danaco-nexus/danaco-programs/bin` — bez rozdzielacza trzeba
  je wołać pełną ścieżką (`/danaco-nexus/danaco-programs/wideo/manim/srodowisko/bin/srt-deduplicate`) albo dodać ten
  katalog do `PATH` ręcznie.
- Sama logika obróbki (flagi, zachowanie, pułapki z sekcji 3–5) jest **identyczna** — `srt deduplicate
  -i plik.srt` i `srt-deduplicate -i plik.srt` wykonują dokładnie ten sam kod, rozdzielacz tylko znajduje
  i podmienia proces na właściwą binarkę.

**Kiedy używać `srt` zamiast pełnej ścieżki do `srt-*`:** praktycznie zawsze na tym serwerze, gdy nie
chcesz zależeć od tego, czy katalog `wideo/manim/srodowisko/bin` jest akurat w `PATH` sesji — `srt` jest
gwarantowanym punktem wejścia z `/danaco-nexus/danaco-programs/bin`. Wyjątek: w potokach powłoki łączących wiele
operacji (`srt-normalise -i x | srt-deduplicate -o y`) pełne nazwy `srt-*` są równie krótkie i czytelne
jak `srt normalise | srt deduplicate` — kwestia stylu, nie funkcji.

**Pułapka:** rozdzielacz odnajduje binarki `srt-*` przeszukując **każdy** katalog z `PATH` w poszukiwaniu
plików zaczynających się od `srt-` (patrz przepis 13) — jeśli katalog `wideo/manim/srodowisko/bin`
zniknie z `PATH` sesji zadania (np. inny profil środowiska niż na tym serwerze podczas testów), `srt
deduplicate` zwróci `Unknown command: "deduplicate"` mimo że sam plik `srt-deduplicate` fizycznie
istnieje na dysku — w takim wypadku wywołaj `srt-deduplicate` pełną ścieżką bezpośrednio, z pominięciem
rozdzielacza.

## 2. Uruchamianie na serwerze Nexusa

Wszystkie osiem poleceń leży w `/danaco-nexus/danaco-programs/wideo/manim/srodowisko/bin/` — pełne ścieżki, gdyby
trzeba wywołać z pominięciem PATH:

```
/danaco-nexus/danaco-programs/wideo/manim/srodowisko/bin/srt-deduplicate
/danaco-nexus/danaco-programs/wideo/manim/srodowisko/bin/srt-fixed-timeshift
/danaco-nexus/danaco-programs/wideo/manim/srodowisko/bin/srt-linear-timeshift
/danaco-nexus/danaco-programs/wideo/manim/srodowisko/bin/srt-lines-matching
/danaco-nexus/danaco-programs/wideo/manim/srodowisko/bin/srt-mux
/danaco-nexus/danaco-programs/wideo/manim/srodowisko/bin/srt-normalise
/danaco-nexus/danaco-programs/wideo/manim/srodowisko/bin/srt-play
/danaco-nexus/danaco-programs/wideo/manim/srodowisko/bin/srt-process
```

Wersja pakietu (sprawdzona, ns341156, 2026-09-28): **`srt` 3.5.3** — brak jednego, wspólnego
`--version` na poziomie „paczki poleceń”; każde polecenie ma swój `--help`, żaden nie ma osobnego
`--version` (sam plik `.dist-info` w site-packages potwierdza numer wersji, patrz sekcja 7).

**Wszystkie osiem to lekkie operacje czysto tekstowe** (żadne nie ładuje modelu AI, żadne nie dotyka
sieci) — `nice`/`ionice`/`timeout` z zasad dla ciężkich programów nie są tu potrzebne; jedyny wyjątek to
`srt-play`, które **celowo czeka w czasie rzeczywistym** między napisami (patrz przepis 7) — na duży
plik z długimi przerwami czasowymi zawsze owijaj je w `timeout`, inaczej agent czeka realny czas trwania
napisów (może to być godzina przy pełnometrażowym filmie).

Praca w pełni bezokienna, bez sieci (żadne z ośmiu poleceń jej nie potrzebuje), katalog roboczy zadania
jak zwykle — pliki wejściowe/wyjściowe to zwykłe pliki tekstowe `.srt` w kodowaniu UTF-8 (domyślnie;
`--encoding` zmienia, jeśli klient dostarczy plik w innym kodowaniu, np. `windows-1250` ze starszego
oprogramowania).

## 3. Przegląd opcji wspólnych i specyficznych

**Flagi wspólne dla większości ośmiu poleceń** (nie wszystkie mają wszystkie — `srt-play` np. nie ma
`--output`, bo zawsze pisze na stdout w czasie rzeczywistym):

| Flaga | Znaczenie |
|---|---|
| `-i`/`--input PLIK` | plik wejściowy (domyślnie stdin — pozwala budować potoki) |
| `-o`/`--output PLIK` | plik wyjściowy (domyślnie stdout) |
| `-p`/`--inplace` | modyfikuj plik wejściowy w miejscu (wymaga `-i`, niedostępne z stdin) |
| `--no-strict` | dopuszcza puste linie w wyniku (ostrzeżenie: „your media player may explode” —
  niektóre odtwarzacze źle radzą sobie z pustymi napisami) |
| `-c`/`--ignore-parsing-errors` | próbuje kontynuować mimo błędów parsowania wejścia (przydatne na
  napisach z nietypowych źródeł, np. eksport z innego narzędzia z drobnymi błędami formatu) |
| `-e`/`--encoding KODOWANIE` | kodowanie odczytu/zapisu (domyślnie `utf8`) |
| `--debug` | pełne logowanie diagnostyczne |

**Opcje specyficzne dla poszczególnych poleceń:**
- `srt-deduplicate -t MILISEKUNDY` (`--ms`) — szerokość okna czasowego uznawanego za duplikat
  (domyślnie **5000 ms** — szerokie okno, patrz pułapka w przepisie 1).
- `srt-fixed-timeshift --seconds LICZBA` — przesunięcie w sekundach (ujemne = wcześniej; napisy, które
  wypadłyby przed czasem 0, są **po cichu pomijane**, patrz przepis 2).
- `srt-linear-timeshift --from-start/--to-start/--from-end/--to-end CZAS` — cztery znaczniki czasu
  (format `GG:MM:SS,mss`) definiujące przekształcenie liniowe; wymaga wszystkich czterech naraz.
- `srt-lines-matching -f FUNKCJA [-m MODUŁ] [-s] [-v]` — `-f` to wyrażenie `lambda linia: ...` zwracające
  `True`/`False`; `-s`/`--per-subtitle` dopasowuje całą treść napisu naraz (nie linia po linii);
  `-v`/`--invert` odwraca dopasowanie; `-m` importuje dodatkowy moduł do kontekstu funkcji (np. `re`).
- `srt-mux -i PLIK [-i PLIK...] --ms MILISEKUNDY -w SZEROKOŚĆ -t/--top-and-bottom` — wiele `-i` dla wielu
  plików wejściowych; `--ms` (domyślnie 600) to okno dopasowania czasowego przy scalaniu bliskich
  napisów; `-t` dodaje znaczniki SSA umieszczające pliki góra/dół (wyłącza dopasowanie czasowe).
- `srt-lines-matching`/`srt-process -f`/`-m` — **kod Python wykonywany dosłownie** (`eval`) — nie
  podawaj tu treści pochodzącej od niezaufanego użytkownika bez przeglądu, tak jak przy każdym `eval`.

## 4. Przepisy krok po kroku (przetestowane na tym serwerze, ns341156, 2026-09-28)

Wszystkie przepisy uruchomione w `~/tmp/skille-proby/napisy-srt/`, na pliku `wejscie.srt` (4 napisy,
w tym dwa niemal identyczne w napisach 2–3 do testu deduplikacji, jeden z tagiem `<i>` do testu
`srt-process`) i pliku `en.srt` (2 napisy po angielsku do testu `srt-mux`).

### Przepis 1 — `srt-deduplicate`: okno domyślne vs okno wąskie

```bash
srt-deduplicate -i wejscie.srt -o dedup.srt
```
Wejście miało napisy 2 i 3 z niemal identycznym tekstem („To jest przykładowy napis.”) w czasie
4,000s i 4,200s (200 ms różnicy). Wynik: **trzy** napisy zamiast czterech — para 2/3 scalona w jeden
(zachowany pierwszy, czas 00:00:04,000–00:00:06,000). Domyślne okno to **5000 ms** — bardzo szerokie,
zamierzone do czyszczenia napisów z automatycznego OCR/ASR, gdzie ten sam tekst potrafi powtórzyć się
w kolejnych klatkach.

```bash
srt-deduplicate -i wejscie.srt -o dedup_waskie.srt -t 100
```
Z oknem **100 ms** (różnica 200 ms > 100 ms) para 2/3 **pozostaje nierozdzielona** — cztery napisy w
wyniku. **Pułapka:** domyślne okno 5000 ms scali też dwa **naprawdę różne** napisy, jeśli przypadkiem
mają identyczny tekst w krótkim odstępie (np. powtórzone „Tak.” w dialogu) — na napisach z prawdziwej
rozmowy (nie z ASR) warto zawęzić `-t` do wartości bliższej rzeczywistemu ryzyku duplikatu (np. 500–1000
ms), żeby nie stracić dialogowych powtórzeń.

### Przepis 2 — `srt-fixed-timeshift`: przesunięcie w obie strony, z pułapką ujemnego czasu

```bash
srt-fixed-timeshift -i wejscie.srt -o plus5.srt --seconds 5
```
Wynik: pierwszy napis `00:00:01,000` → `00:00:06,000` — proste przesunięcie o +5s, wszystkie cztery
napisy zachowane.

```bash
srt-fixed-timeshift -i wejscie.srt -o minus3.srt --seconds -3
```
Wynik (potwierdzone, **zachowanie nieoczywiste**): log `INFO:srt:Skipped subtitle at index 1: Start
time < 0 seconds` — pierwszy napis (start 1,000s − 3s = −2s) został **po cichu usunięty** z wyniku,
nie obcięty do 0s. Plik wyjściowy zaczyna się od **oryginalnego napisu nr 2**, przenumerowanego na 1.
**Pułapka:** jeśli oczekujesz, że przesunięcie ujemne przytnie czas do zera (zachowując liczbę napisów),
to złe założenie — `srt-fixed-timeshift` **usuwa** napisy, które wypadłyby przed czasem 0. Przed
przesunięciem dużym ujemnym o wiele sekund sprawdź czas pierwszego napisu (`head -2 plik.srt`), żeby
świadomie ocenić, ile napisów na początku zniknie.

### Przepis 3 — `srt-linear-timeshift`: korekta dryfu dwoma punktami

```bash
srt-linear-timeshift -i wejscie.srt -o skorygowany.srt \
  --from-start 00:00:01,000 --to-start 00:00:01,200 \
  --from-end   00:00:09,000 --to-end   00:00:09,500
```
Wynik (potwierdzone): pierwszy napis `00:00:01,200` (przesunięcie +200 ms na starcie), ostatni
`00:00:09,500` (przesunięcie +500 ms na końcu) — napisy pomiędzy przesunięte **proporcjonalnie**
(interpolacja liniowa, np. napis przy 4,000s → 4,312s, nie płaskie +200/+500 ms). To dokładnie
przypadek „napisy dobre na początku, rozjechane pod koniec” — typowy skutek niewielkiej różnicy
częstotliwości klatek (23,976 vs 24,000 fps) między źródłem napisów a plikiem wideo klienta. Znajdź
dwa pewne punkty odniesienia (pierwsza i ostatnia wypowiedź, których czas znasz z wideo) i podaj je
jako cztery znaczniki — narzędzie zrobi resztę.

### Przepis 4 — `srt-lines-matching`: filtrowanie po treści, z odwróceniem

```bash
srt-lines-matching -i wejscie.srt -f 'lambda line: "Danaco" in line'
```
Wynik: tylko napis zawierający „Danaco” (pierwszy, „Witaj w Danaco Nexus.”) — pozostałe trzy odrzucone
z logiem `INFO:srt:Skipped subtitle at index N: No content` (bo po odfiltrowaniu linii niepasujących
napis zostaje bez żadnej treści i jest pomijany w całości).

```bash
srt-lines-matching -i wejscie.srt -f 'lambda line: "Danaco" in line' -v
```
Z `-v` (odwrócenie) — dokładnie odwrotny zestaw: trzy napisy **bez** słowa „Danaco”. **Domyślnie
dopasowanie jest PER LINIA** (napis wielolinijkowy może stracić tylko część linii, nie cały) — dodaj
`-s`/`--per-subtitle`, żeby dopasowanie dotyczyło całej treści napisu naraz (użyteczne przy filtrowaniu
np. napisów dwujęzycznych po tym, w jakim skrypcie/języku jest CAŁY napis, nie pojedyncza linia).

### Przepis 5 — `srt-mux`: napisy dwujęzyczne z dwóch plików

```bash
srt-mux -i wejscie.srt -i en.srt -o dwujezyczny.srt
```
Wynik (potwierdzone): sześć napisów w kolejności czasowej, **przeplecionych** — polski napis o czasie
1,000–3,000s, zaraz po nim angielski o tym samym czasie (dopasowane w oknie domyślnym 600 ms), potem
kolejna para dla drugiego zdania. To gotowy plik napisów dwujęzycznych (PL+EN) do przygotowania
materiału dla klienta zagranicznego bez ręcznego przeplatania linii. Dla napisów, które mają się
wyświetlać **jednocześnie na dwóch liniach tego samego wpisu** (a nie jako osobne, kolejne wpisy),
użyj `-t`/`--top-and-bottom` — wtedy `srt-mux` dokłada znaczniki SSA `{\an8}`/`{\an2}` do pozycjonowania
góra/dół w jednym napisie zamiast tworzyć dwa osobne wpisy.

### Przepis 6 — `srt-normalise`: naprawa źle sformatowanego pliku

```bash
srt-normalise -i zly.srt -o dobry.srt --ignore-parsing-errors
```
Wejście: plik z błędną numeracją (zaczynał się od „5” zamiast „1”) i brakującym numerem drugiego
wpisu. Wynik: plik przenumerowany poprawnie od 1, oba wpisy zachowane z treścią. **Zawsze dodawaj
`--ignore-parsing-errors`/`-c` przy pierwszym kontakcie z plikiem z nieznanego źródła** — bez tej flagi
`srt-normalise` na mocno uszkodzonym wejściu może zakończyć się błędem zamiast próbą naprawy. Po
naprawie **zawsze zweryfikuj wizualnie** wynik (np. `cat -A plik.srt | head` do sprawdzenia białych
znaków) — na bardzo zniekształconych wejściach naprawiona struktura numeracji/czasu bywa poprawna, ale
warto potwierdzić, że sama treść tekstowa nie ucierpiała.

### Przepis 7 — `srt-play`: podgląd czasowy w terminalu, zawsze pod `timeout`

```bash
timeout 4 srt-play -i krotki.srt
```
Wynik (plik jednonapisowy, start 1,000s): program **czeka rzeczywisty czas** do momentu startu napisu,
potem wypisuje jego treść na stdout i kończy działanie (albo czeka na kolejny napis, jeśli plik ma
więcej wpisów). Kod wyjścia `0`. **Pułapka istotna dla agenta: `srt-play` na pliku z wieloma napisami
rozłożonymi na cały film będzie „odtwarzał” je przez cały realny czas trwania napisów** — bez `timeout`
to może być kwestia minut/godzin, nie sekund. Praktyczne zastosowanie na serwerze jest wąskie (podgląd
pierwszych kilku sekund napisów, np. do szybkiej kontroli, czy plik zaczyna się we właściwym momencie)
— zawsze z jawnym, krótkim `timeout`, nigdy na pełnym pliku bez ograniczenia czasu.

### Przepis 8 — `srt-process`: dowolne przekształcenie tekstu kodem Python

```bash
srt-process -i wejscie.srt -m re -f 'lambda sub: re.sub("<[^<]+?>", "", sub)' -o bez_tagow.srt
```
Wynik: napis `<i>Kursywa i inne tagi HTML.</i>` → `Kursywa i inne tagi HTML.` (tagi HTML/SSA usunięte
wyrażeniem regularnym) — przydatne, gdy napisy pochodzą z eksportu, który dodaje znaczniki stylu
niepotrzebne w docelowym odtwarzaczu.

```bash
srt-process -i wejscie.srt -f 'lambda sub: sub.upper()' -o wielkie.srt
```
Wynik: cały tekst każdego napisu zamieniony na WIELKIE LITERY — przykład prostszego przekształcenia bez
dodatkowego modułu. **Różnica względem `srt-lines-matching`:** `srt-process` **przekształca** treść
(funkcja zwraca nowy tekst), `srt-lines-matching` **filtruje** (funkcja zwraca `True`/`False`, decydując
czy zachować linię/napis) — dwa osobne narzędzia do dwóch różnych zadań, łatwe do pomylenia po nazwie.

### Przepis 9 — `srt-mux -t`: napisy góra/dół zamiast przeplecionych wpisów

```bash
srt-mux -i wejscie.srt -i en.srt -o dwujezyczny_ssa.srt -t
```
Wynik (potwierdzone):
```
1
00:00:01,000 --> 00:00:03,000
{\an8}Witaj w Danaco Nexus.

2
00:00:01,000 --> 00:00:03,000
{\an2}Welcome to Danaco Nexus.
```
Zamiast przeplatania wpisów w kolejności czasowej (jak w przepisie 5), `-t` dokłada znaczniki
pozycjonowania stylu SSA (`{\an8}` = wyrównanie do góry, `{\an2}` = do dołu) i **wyłącza** dopasowanie
czasowe — oba języki dla tej samej wypowiedzi mają identyczny czas startu/końca, różnią się tylko
pozycją na ekranie. Wymaga odtwarzacza rozpoznającego znaczniki SSA (większość nowoczesnych odtwarzaczy
wideo) — w przeciwnym razie kod `{\an8}`/`{\an2}` pojawi się jako widoczny tekst zamiast wpłynąć na
pozycję.

### Przepis 10 — `srt-lines-matching -s`: dopasowanie całego napisu zamiast pojedynczej linii

```bash
cat > wielolinijkowy.srt << 'EOF'
1
00:00:01,000 --> 00:00:03,000
Pierwsza linia z Danaco
Druga linia bez tego slowa

2
00:00:04,000 --> 00:00:06,000
Zupelnie inna tresc
EOF
srt-lines-matching -i wielolinijkowy.srt -f 'lambda line: "Danaco" in line'
```
Wynik (bez `-s`, potwierdzone): tylko `Pierwsza linia z Danaco` — **druga linia tego samego napisu
została odcięta**, mimo że obie linie należą do jednego, wspólnego wpisu czasowego.
```bash
srt-lines-matching -i wielolinijkowy.srt -f 'lambda content: "Danaco" in content' -s
```
Wynik (z `-s`, potwierdzone): **cała treść napisu 1 zachowana** (obie linie) — `-s`/`--per-subtitle`
ocenia funkcję dopasowania względem **całej, złączonej treści** napisu naraz, nie linia po linii.
**Kiedy który tryb:** domyślny (bez `-s`) do **wycinania** pojedynczych, niepasujących linii wewnątrz
wielolinijkowych napisów (np. usuwanie linii z jednym językiem z napisów dwujęzycznych); `-s` do
**zachowania lub odrzucenia całego wpisu** na podstawie tego, czy którakolwiek jego część pasuje.

### Przepis 11 — `srt-deduplicate --debug`: dokładna przyczyna usunięcia konkretnego wpisu

```bash
srt-deduplicate -i wejscie.srt -o /dev/null --debug
```
Wynik (potwierdzone, wybrana linia): `DEBUG:__main__:Marking l2/s3 for removal, duplicate of l1/s2` —
dokładnie wskazuje, **który** wpis (indeks listy `l2`, numer napisu `s3`) został oznaczony do usunięcia
jako duplikat **którego** innego wpisu (`l1/s2`). Przydatne przy nieoczekiwanym wyniku deduplikacji na
dużym pliku — zamiast zgadywać, które dokładnie napisy się połączyły, `--debug` pokazuje to wprost.

### Przepis 12 — `srt-fixed-timeshift`: domyślna tolerancja parsera na nietypową treść

```bash
cat > z_bledem.srt << 'EOF'
1
00:00:01,000 --> 00:00:03,000
Dobry napis

BLAD TU NIE JEST TIMESTAMPEM
Zly wpis
EOF
srt-fixed-timeshift -i z_bledem.srt -o naprawiony.srt --seconds 2
```
Wynik (potwierdzone, **bez** `--ignore-parsing-errors`): działa mimo wszystko — log `INFO:srt: Legalised
content 'Dobry napis\n\nBLAD TU NIE JEST TIMESTAMPEM\nZly wpis' to 'Dobry napis\nBLAD TU NIE JEST
TIMESTAMPEM\nZly wpis'`. Parser **domyślnie** próbuje „zalegalizować" nietypową strukturę (tu: tekst po
pustej linii bez własnego numeru/znacznika czasu potraktowany jako **kontynuacja** tekstu poprzedniego
napisu, nie jako osobny, błędny wpis) — `--ignore-parsing-errors` daje **identyczny** wynik na tym
konkretnym pliku, bo wejście nie było na tyle zepsute, żeby wywołać prawdziwy błąd parsowania (dopiero
to demonstruje, że sama flaga jest potrzebna tylko przy **naprawdę** nieparsowalnej strukturze — np.
całkowicie brakujący znacznik czasu w środku pliku, nie tylko nietypowe łamanie linii jak tutaj).

### Przepis 13 — rozdzielacz `srt`: te same operacje bez pełnej ścieżki, i jego dwie pułapki

```bash
srt deduplicate -i wejscie.srt -o dedup.srt
cat dedup.srt
```
Wynik (potwierdzone): identyczny co `srt-deduplicate -i wejscie.srt -o dedup.srt` z przepisu 1 — trzy
napisy zamiast czterech (para 2/3 scalona domyślnym oknem 5000 ms). Rozdzielacz doszedł do binarki
`srt-deduplicate` przez `os.execvp` mimo że `srt-deduplicate` **nie jest** w `/danaco-nexus/danaco-programs/bin`
(znalazł ją, bo `PATH` sesji zawierał też `wideo/manim/srodowisko/bin` — patrz pułapka w sekcji 1a).

```bash
srt
```
Wynik (potwierdzone, wywołanie bez argumentów): wypisuje listę ośmiu dostępnych operacji
(`deduplicate`, `fixed-timeshift`, `linear-timeshift`, `lines-matching`, `mux`, `normalise`, `play`,
`process`) i **kod wyjścia `0`** — użyteczne jako szybkie „co ten dispatcher widzi w PATH”, np. do
potwierdzenia, że środowisko zadania ma dostęp do wszystkich ośmiu binarek, zanim zbuduje się dłuższy
łańcuch operacji.

```bash
srt cofnij
```
Wynik (potwierdzone): `Unknown command: "cofnij"` + ta sama lista ośmiu poprawnych operacji, **kod
wyjścia `1`** — w przeciwieństwie do wywołania bez argumentów (kod `0`), błędna nazwa operacji **jest**
sygnalizowana niezerowym kodem; rozdzielacz nie ma własnego `--help` per operacja (to `srt deduplicate
--help`, nie `srt --help deduplicate` — flaga trafia do podprocesu, nie do samego rozdzielacza).

```bash
srt process -i wejscie.srt -f 'lambda s: s.upper()' -o wielkie.srt
head -4 wielkie.srt
```
Wynik (potwierdzone): `WITAJ W DANACO NEXUS.` — potwierdza, że `srt process` przez rozdzielacz i
`srt-process` bezpośrednio (przepis 8 w sekcji 4) to dosłownie ten sam kod, zero różnic w zachowaniu.

## 5. Jakość studyjna, wydajność, limity, pułapki

- **Wydajność:** wszystkie operacje na plikach rzędu kilkudziesięciu–kilkuset napisów to ułamki sekund
  (każdy z ośmiu przepisów powyżej: poniżej 0,1 s) — dla pełnometrażowego filmu (tysiące napisów)
  spodziewaj się nadal pojedynczych sekund, biblioteka parsuje cały plik do pamięci naraz, ale format
  SRT jest lekki tekstowo.
- **`srt-deduplicate` z domyślnym oknem 5000 ms może scalić różne, przypadkowo identyczne linie
  dialogowe** (przepis 1) — na napisach z prawdziwej rozmowy (nie z ASR) zawęź `-t`.
- **`srt-fixed-timeshift` z przesunięciem ujemnym po cichu usuwa napisy, które wypadłyby przed czasem
  0** (przepis 2) — sprawdź czas pierwszego napisu przed dużym przesunięciem wstecz.
- **`srt-play` bez `timeout` czeka realny czas trwania napisów** (przepis 7) — zawsze owijaj w krótki,
  jawny `timeout`.
- **`-f`/funkcje Pythona w `srt-process`/`srt-lines-matching` to `eval` dosłownego kodu** — nie
  przepuszczaj przez nie treści pochodzącej wprost od nieznanego/niezaufanego źródła bez przeglądu,
  tak jak przy każdym mechanizmie `eval` w Pythonie.
- **Rozdzielacz `srt` zależy od tego, czy `wideo/manim/srodowisko/bin` jest w `PATH` sesji** (sekcja 1a,
  przepis 13) — jeśli po zmianie środowiska zadania `srt deduplicate` zwraca `Unknown command`, sprawdź
  `echo $PATH` i w razie potrzeby wywołaj `srt-deduplicate` pełną ścieżką, z pominięciem rozdzielacza.
- **`srt` bez argumentów kończy się kodem `0`** (lista operacji, nie błąd), ale **`srt` z błędną nazwą
  operacji kończy się kodem `1`** (przepis 13) — te dwa przypadki wygląda podobnie na wyjściu (obie
  wypisują listę operacji), rozróżniaj je kodem wyjścia, nie samą treścią.
- **`--no-strict` dopuszcza puste napisy w wyniku** — część odtwarzaczy/playerów źle je obsługuje
  (ostrzeżenie samego narzędzia: „your media player may explode”); używaj tylko, gdy docelowy odtwarzacz
  jest znany i tolerancyjny, albo gdy i tak następuje dalsze przetworzenie (np. kolejny krok usuwa puste
  wpisy).
- **Poziom studyjny materiału dla klienta:** zawsze kończ łańcuch obróbki `srt-normalise` (przepis 6)
  jako ostatni krok przed oddaniem pliku — gwarantuje ścisłą zgodność formatu SRT niezależnie od tego,
  ile wcześniejszych operacji (`-o`/`-i` między poleceniami) mogło zostawić drobne niezgodności.
- **Kodowanie znaków:** domyślnie `utf8` — pliki `.srt` od starszych narzędzi bywają w `windows-1250`
  (polskie znaki jako `Ä…`/`Ä™` przy błędnym odczycie) — zawsze sprawdź `file plik.srt` przed obróbką, w
  razie potrzeby dodaj `-e windows-1250` przy odczycie i `-e utf8` przy zapisie, żeby ujednolicić.

## 6. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch typowy — napisy z ASR do gotowego, dwujęzycznego materiału:**
`whisperx` (transkrypcja z czasami słów) → `srt-deduplicate` (czyszczenie powtórzeń z rozpoznawania
mowy) → `srt-linear-timeshift` (korekta dryfu względem wideo) → `srt-mux` (dołączenie tłumaczenia jako
drugiego pliku) → `srt-normalise` (bramka jakości formatu) → `mkvmerge`/`ffmpeg9` (dołączenie/wypalenie
w plik wideo finalny).

**Potok w jednej linii powłoki** (wszystkie polecenia domyślnie czytają stdin/piszą stdout):
```bash
srt-normalise -i brzydki.srt | srt-deduplicate -t 800 | srt-process -f 'lambda s: s.strip()' -o czysty.srt
```

**Weryfikacja wyniku bez odtwarzacza wideo:**
- Poprawność struktury: `srt-normalise -i wynik.srt -o /dev/null` kończy się kodem `0` bez błędu = plik
  parsuje się poprawnie jako SRT (szybka bramka programowa, bez potrzeby wizualnej kontroli).
- Liczba napisów przed/po: `grep -c '\-\->' plik.srt` liczy linie znacznika czasu (każdy napis ma
  dokładnie jedną) — szybkie porównanie „czy operacja usunęła więcej niż zamierzano”.
- Zakres czasowy: `tail -4 plik.srt` pokazuje czas ostatniego napisu — zestaw z realną długością pliku
  wideo (`ffprobe -v quiet -show_entries format=duration plik.mp4`) potwierdza, że napisy nie kończą się
  przedwcześnie ani nie wykraczają poza koniec materiału.
- Podgląd treści bez czekania na czas rzeczywisty: zwykłe `cat plik.srt`/`head -20 plik.srt` zamiast
  `srt-play` do szybkiej kontroli treści (patrz pułapka w przepisie 7).

## 7. Licencja

Pakiet `srt` (autor: cdown) — **licencja MIT**, potwierdzone `importlib.metadata` w zainstalowanym
środowisku (`Development Status :: 5 - Production/Stable`) — wolne użycie, w tym komercyjne, bez
ograniczeń. Osiem poleceń tego skilla to część tego samego pakietu (moduł `srt_tools`), ta sama
licencja dotyczy wszystkich ośmiu. Brak modeli AI ani danych z osobną licencją — czysto tekstowe
narzędzie, zero zależności od materiału chronionego prawem autorskim poza samą treścią napisów, którą
dostarcza użytkownik/klient.
