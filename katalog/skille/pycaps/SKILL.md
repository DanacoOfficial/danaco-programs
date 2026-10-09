---
name: pycaps
description: "pycaps — automatyczne napisy na filmie w stylu popularnym w social media (słowo po słowie, animacje, emoji, motywy CSS): transkrypcja Whisper, gotowe szablony (hype, minimalist, neo-minimal, retro-gaming...) albo własny CSS. Sięgaj po ten skill przy „dodaj napisy do filmu/rolki\", „zrób podpisy słowo po słowie jak na TikToku/Reels\", „automatyczne napisy z transkrypcją po polsku\", „ostyluj napisy CSS-em\", „podgląd wideo z podpisami przed pełnym renderem\". NIE do zwykłych statycznych napisów SRT/VTT bez animacji (to `ffmpeg`/`srt`), NIE do dubbingu czy syntezy głosu (to programy z rodziny `lektor-*`), NIE do transkrypcji bez wideo (to gołe `whisperx`)."
license: pycaps — licencja MIT (kod), bez ograniczeń użycia komercyjnego. Model transkrypcji Whisper (`large-v3-turbo`, dostępny lokalnie na serwerze) — licencja MIT. Playwright/Chromium użyty do renderowania napisów — licencja Apache 2.0/BSD.
---

# pycaps — automatyczne, animowane napisy CSS na filmie

## 1. Do czego służy i kiedy sięgać

`pycaps` bierze plik wideo, transkrybuje mowę modelem Whisper (z dokładnością co do słowa, nie tylko
zdania) i nakłada na obraz **animowane napisy stylizowane CSS** — w stylu znanym z rolek TikToka,
Instagram Reels, YouTube Shorts: słowa podświetlają się/skalują/zmieniają kolor w rytm mowy, całość
zbudowana z gotowych szablonów albo własnego arkusza stylów. To narzędzie **produkcyjne, nie
interaktywny edytor** — cały przebieg (transkrypcja → tagowanie → render) jest jednym poleceniem.

**Mocne strony:**
- Transkrypcja z dokładnością do słowa (word-level timestamps) — napisy realnie synchronizują się z
  mową, nie tylko z segmentem zdania.
- 12 gotowych szablonów wizualnych (`classic, default, explosive, fast, hype, line-focus,
  minimalist, model, neo-minimal, retro-gaming, vibrant, word-focus`) — różne charaktery: od
  spokojnego minimalizmu do agresywnego „hype" z emoji i efektami.
- Nadpisywanie stylu bez grzebania w plikach szablonu: `--style word.color=red` zmienia jedną
  właściwość CSS z linii poleceń.
- Tryb podglądu (`--preview`, `--preview-time`) — szybki, niska jakość, krótki fragment, żeby
  ocenić styl przed pełnym renderem długiego materiału.
- Można podać własną transkrypcję (`--transcript`/`--subtitle-data`) i pominąć Whisper — przydatne,
  gdy transkrypcja już istnieje (np. z `whisperx`) albo wymaga ręcznej korekty przed renderem.

**Kiedy NIE używać:**
- Zwykłe statyczne napisy `.srt`/`.vtt` wgrywane jako osobny plik/ścieżka, bez animacji per-słowo →
  prościej i szybciej `ffmpeg9` z filtrem `subtitles` albo `srt`/`srt-mux`.
- Transkrypcja sama w sobie (tekst, bez nakładania na wideo) → `whisperx` bezpośrednio, z diarizacją
  mówców jeśli potrzeba.
- Dubbing, zmiana głosu, lektor → rodzina `python (lektor-*)`.
- Napisy w dokumentach/PDF, nie na wideo → poza zakresem tego narzędzia.

**Zamienniki/uzupełnienia na serwerze:** `whisperx` (transkrypcja z diarizacją mówców, gdy trzeba
oznaczyć KTO mówi — `pycaps` samo tego nie robi), `ffmpeg9` (statyczne napisy, inne filtry wideo),
`srt`/`srt-process`/`srt-normalise` (obróbka gotowych plików SRT), `auto-editor` (wycinanie cisz
przed dodaniem napisów, żeby nie animować pustych fragmentów).

## 2. Uruchamianie na serwerze Nexusa

```
pycaps --help
pycaps template list
```

Polecenie `/danaco-nexus/danaco-programs/bin/pycaps` to owijka. Kluczowe dla działania w piaskownicy:

- **Model Whisper**: owijka linkuje `$XDG_CACHE_HOME/pycaps-danaco/whisper` do
  `/danaco-nexus/danaco-programs/modele/mowa/openai-whisper`, gdzie na serwerze jest dostępny **tylko model
  `large-v3-turbo`** (plik `large-v3-turbo.pt`, ok. 1,6 GB). Modele `tiny`/`base`/`medium` NIE są
  pobrane — próba `--whisper-model tiny` skończy się `PermissionError`/`FileNotFoundError` przy
  próbie pobrania (piaskownica blokuje sieć poza pośrednikiem, a pliku i tak nie ma na dysku). **Nie
  podawaj `--whisper-model`** albo podaj wprost `turbo` — owijka i tak wymusza `turbo` w trybie
  `render` bez jawnej transkrypcji.
- **Playwright/Chromium**: renderowanie stylów CSS napisów dzieje się przez headless Chromium
  (Playwright). Owijka ustawia `PLAYWRIGHT_BROWSERS_PATH=/danaco-nexus/danaco-programs/web/playwright` — nie
  trzeba nic doinstalowywać, przeglądarka jest już na dysku serwera.
- **Katalog domowy — nadpisywanie `HOME` jest tu bezpieczne i niepotrzebne (zweryfikowane kontrolnie
  po błędnym wstępnym wniosku).** Cache modelu Whisper idzie do `$XDG_CACHE_HOME` (ustawionego
  globalnie przez owijkę, poza katalogiem domowym) — `pycaps` sam nie zapisuje niczego istotnego w
  `$HOME`. Pierwsza próba w tej sesji z nadpisanym `HOME` (szablon `fast`) skończyła się błędem
  `RuntimeError: Error rendering word 'jest': Page.screenshot: Clipped area is either empty or
  outside the resulting image` i wyglądało to na problem z izolacją `$HOME`/Chromium — **ale test
  kontrolny obalił tę hipotezę**: to samo słowo z tym samym szablonem `fast` zawodzi identycznie
  **też z domyślnym, nienadpisanym `$HOME`**, a szablon `classic` na tym samym materiale renderuje
  się bez błędu **także z nadpisanym `HOME`**. Rzeczywista przyczyna leży w szablonie `fast` (patrz
  pułapka niżej), nie w katalogu domowym. Nadpisywanie `HOME`/`TMPDIR` dla `pycaps` jest więc
  nieszkodliwe, jeśli robisz to z innych powodów porządkowych, ale nie jest wymagane.
- Praca bez okna, tylko CPU. Whisper `large-v3-turbo` na CPU jest szybszy niż mogłoby się wydawać z
  nazwy „turbo" — w testach transkrypcja ok. 4 s materiału trwała ~7 s, a cały render (transkrypcja
  + generacja obrazów napisów + kompozycja wideo) zamknął się w kilkanaście–kilkadziesiąt sekund dla
  krótkiego klipu.

## 3. Polecenia i opcje istotne w praktyce

`pycaps` ma cztery podpolecenia: `render` (główne), `preview-styles`, `template`, `config`.

### `pycaps template`
- `pycaps template list` — lista szablonów lokalnych (w katalogu roboczym) i wbudowanych.
- `pycaps template create` — tworzy w katalogu bieżącym szkielet własnego szablonu (CSS + config) do
  dalszej edycji, jeśli 12 wbudowanych nie wystarcza.

### `pycaps render` — najważniejsze opcje
- `--input PLIK` *(wymagane)* — plik wideo wejściowy.
- `--output PLIK` — plik wynikowy (domyślnie dopisuje do nazwy wejściowej).
- `--template NAZWA` — jeden z 12 wbudowanych szablonów (albo nazwa własnego z `template create`).
  Bez `--template` i bez `--config` używany jest szablon `default`.
- `--config PLIK.json` — pełna własna konfiguracja (zamiast/obok szablonu) — dla precyzyjnej kontroli
  poza tym, co dają opcje CLI.
- `--lang KOD` — język transkrypcji Whisper, np. `--lang pl`. **Zawsze podawaj dla materiału
  polskiego** — bez tego Whisper próbuje wykryć język automatycznie, co przy krótkich/cichych
  fragmentach bywa niepewne.
- `--whisper-model NAZWA` — patrz pułapka wyżej: na tym serwerze praktycznie tylko `turbo` ma sens.
- `--whisper-prompt "słowa"` — podpowiedzi słownikowe (nazwy własne, żargon), poprawiają trafność
  transkrypcji bez zmiany modelu.
- `--style "selektor.właściwość=wartość"` — nadpisanie jednej reguły CSS szablonu, np.
  `--style "word.color=#ffcc00"` (zmiana koloru aktywnego słowa). Można powtarzać.
- `--layout-align {bottom|center|top}` i `--layout-align-offset FLOAT` — pozycja napisów w kadrze.
- `--video-quality {low|middle|high|very_high}` — kompromis jakość/czas renderu końcowego wideo.
- `--preview` / `--preview-time "OD,DO"` — render tylko fragmentu w niskiej jakości, do szybkiej
  oceny stylu przed pełnym przebiegiem na całym materiale.
- `--subtitle-data PLIK` / `--transcript PLIK` — pomija transkrypcję Whisper, używa dostarczonych
  danych (przydatne przy długich materiałach transkrybowanych wcześniej albo po ręcznej korekcie).
- `--transcription-preview` — zatrzymuje pipeline po transkrypcji i pokazuje edytowalny podgląd
  (do interaktywnej korekty tekstu przed renderem finalnym — w piaskownicy bez interakcji human-in-
  the-loop lepiej użyć `--subtitle-data` z już poprawionym plikiem).

### `pycaps preview-styles`
Podgląd samego arkusza CSS (własnego pliku albo stylu wybranego szablonu) bez pełnej transkrypcji —
szybki sposób ocenić wygląd napisów zanim poświęci się czas na transkrypcję długiego materiału.

## 4. Przepisy krok po kroku (przetestowane na tym serwerze)

Testy w `/danaco/nexus/skille-robocze/pycaps/proby/`, materiał: 4 s polskiej mowy syntetycznej
(`espeak-ng -v pl`) na jednolitym tle 480×270, wygenerowane `ffmpeg9`.

**1) Przygotowanie materiału testowego (poza samym `pycaps`, do prób)**
```
espeak-ng -v pl -w mowa.wav "To jest krótki test napisów po polsku dla programu pycaps."
ffmpeg9 -y -f lavfi -i color=c=0x2244aa:s=480x270:d=6 -i mowa.wav -shortest \
  -c:v libx264 -pix_fmt yuv420p -c:a aac test.mp4
```
Wynik: `test.mp4`, ok. 46 KB, 3,97 s (obcięte do długości audio przez `-shortest`).

**2) Lista dostępnych szablonów**
```
pycaps template list
```
Wynik: 12 szablonów wbudowanych (wymienione w sekcji 3), brak lokalnych — natychmiastowe.

**3) Pierwszy render z szablonem `minimalist`, po polsku**
```
nice -n 19 ionice -c3 timeout 600 \
  pycaps render --input test.mp4 --output wynik.mp4 --template minimalist \
  --lang pl --whisper-model turbo --video-quality low
```
Wynik: `wynik.mp4` (73 637 B), H.264/AAC 480×270, log pipeline: transkrypcja 7 s (399 klatek audio),
5 klipów napisów, render <1 s. **Czas całkowity pierwszego wywołania: 1 min 41 s** — praktycznie cały
ten czas to wczytanie modelu Whisper `large-v3-turbo` z dysku do pamięci (jednorazowy koszt startu
procesu). Sprawdzenie: `ffprobe9 -show_entries stream=width,height,codec_name` potwierdza poprawny
kontener i wymiary.

**4) Drugi render (inny szablon, nadpisanie stylu) — koszt startu dużo niższy z ciepłym cache dysku**
```
nice -n 19 ionice -c3 timeout 300 \
  pycaps render --input test.mp4 --output wynik2.mp4 --template hype \
  --lang pl --whisper-model turbo --video-quality low --style "word.color=#ffcc00"
```
Wynik: `wynik2.mp4` (107 646 B) — więcej klipów podpisów (20 vs 5, bo szablon `hype` segmentuje
gęściej), log ostrzega `Neither Pycaps API nor external LLM API key are set. Ignoring AI auto emojis`
(funkcja auto-emoji wymaga klucza zewnętrznego API — bez niego po prostu wyłącza się, render mimo to
się kończy poprawnie). **Czas całkowity: 15,6 s** (model już w pamięci podręcznej systemu plików) —
realistyczny czas dla kolejnych renderów w tej samej sesji roboczej.

**5) Podgląd samego stylu bez transkrypcji — potwierdzona pułapka: nie działa bez GUI**
```
pycaps preview-styles --template hype
```
Wynik testu: **błąd**, `WebViewException: You must have either QT or GTK with Python extensions
installed in order to use pywebview.` — `preview-styles` otwiera podgląd w oknie webview (GTK/Qt),
co wymaga środowiska graficznego niedostępnego w piaskownicy bez okna. **To polecenie nie działa na
tym serwerze** — do oceny stylu bez pełnej transkrypcji użyj zamiast tego `--preview-time` na
prawdziwym renderze (przepis 6), które generuje plik wideo do obejrzenia, nie okno na żywo.

**6) Ograniczenie renderu do fragmentu materiału — i pułapka: to nie jest podgląd transkrypcji**
```
pycaps render --input test.mp4 --output podglad_czas.mp4 --template fast \
  --lang pl --whisper-model turbo --preview-time "0,2"
```
Wynik potwierdzony testem: `podglad_czas.mp4`, 37 184 B, **czas 2,46 s** — radykalnie szybciej niż
pełny render (przepis 3–4: 15–100 s), bo log ostrzega `Generating preview: using dummy text and
reducing quality to save time` — **`--preview-time` całkowicie pomija transkrypcję Whisper i używa
tekstu zastępczego („dummy")**, nie prawdziwych słów z materiału. To narzędzie oceny **wyglądu i
tempa animacji stylu**, nie treści napisów — do oceny prawdziwej transkrypcji trzeba pełnego renderu
(bez `--preview-time`).

**7) Wymuszenie języka polskiego z podpowiedzią słownikową**
```
pycaps render --input test.mp4 --output wynik_prompt.mp4 --template classic \
  --lang pl --whisper-model turbo --whisper-prompt "Danaco, Nexus"
```
Wynik potwierdzony testem: `wynik_prompt.mp4`, 58 624 B, transkrypcja **19,4 s** (zauważalnie dłużej
niż 7 s bez podpowiedzi w przepisach 3–4 — podpowiedź słownikowa ma swój koszt czasowy), render
finalny <1 s, **czas całości 56,1 s** (w tym koszt startu — proces uruchomiony samodzielnie, nie po
rozgrzanym cache poprzedniego wywołania w tej samej sesji). Warto stosować, gdy w materiale
występują nazwy firm/produktów, które model mógłby przekręcić fonetycznie.

**8) Wyrównanie napisów do góry kadru z przesunięciem**
```
pycaps render --input test.mp4 --output wynik_top.mp4 --template minimalist \
  --lang pl --whisper-model turbo --layout-align top --layout-align-offset 20
```
Wynik potwierdzony testem: `wynik_top.mp4`, 56 967 B, transkrypcja 7 s, **czas całości 15,6 s**.
Typowe zastosowanie: gdy dolna część kadru zajęta jest logo/interfejsem, a napisy muszą trafić na
górę.

**9) Render z zewnętrzną transkrypcją (pominięcie Whisper) — i odkryty format pliku**
Plik JSON zapisywany automatycznie przez `pycaps` obok każdego renderu (np. `wynik.json` z przepisu
3) **jest w formacie zgodnym z `--subtitle-data`** — można go podać ponownie jako gotową
transkrypcję, np. po ręcznej korekcie tekstu w edytorze:
```
pycaps render --input test.mp4 --output wynik_subdata.mp4 --template classic \
  --subtitle-data wynik.json
```
Wynik potwierdzony testem: `wynik_subdata.mp4`, 58 781 B, log: `Loading subtitle data from:
wynik.json` (transkrypcja Whisper **całkowicie pominięta**), **czas całości 2,47 s** — kilkukrotnie
szybciej niż pełny render z transkrypcją. To najszybsza droga do wielu wariantów stylu na tym samym
materiale: transkrybuj raz, renderuj wiele razy różnymi szablonami z `--subtitle-data` na tym samym
pliku JSON, bez ponownego uruchamiania Whisper.

**10) Jakość wideo — porównanie ustawień na tym samym materiale i tej samej transkrypcji**
```
pycaps render --input test.mp4 --output wynik_low.mp4 --template classic \
  --subtitle-data wynik.json --video-quality low
pycaps render --input test.mp4 --output wynik_vh.mp4  --template classic \
  --subtitle-data wynik.json --video-quality very_high
```
Wynik potwierdzony testem (z `--subtitle-data`, bez powtarzania transkrypcji — patrz przepis 9, żeby
porównanie jakości nie było zniekształcone różną transkrypcją): `wynik_low.mp4` 59 708 B,
`wynik_vh.mp4` 60 102 B — **różnica rozmiaru minimalna** na tym krótkim, prostym materiale testowym
(jednolite tło, mało ruchu). Czas renderu też praktycznie identyczny (~1,5 s pipeline w obu
przypadkach). Różnica między poziomami jakości będzie znacznie bardziej widoczna na materiale z
realnym ruchem/szczegółami tła — na prostym tle testowym kompresja i tak już jest bliska minimum.
Wniosek praktyczny: koszt przejścia na `very_high` jest tu marginalny, więc dla publikacji finalnej
nie ma powodu zostawać przy `low`.

**11) Sprawdzenie wyniku**
```
ffprobe9 -v error -show_entries stream=width,height,codec_name -of default=noprint_wrappers=1 wynik_low.mp4
```
Wynik potwierdzony testem: `codec_name=h264`, `width=480`, `height=270` — zgodne z materiałem
wejściowym (`pycaps` domyślnie zachowuje rozdzielczość źródła), plus druga ścieżka `codec_name=aac`.

**12) Potwierdzona pułapka: szablon `fast` może zawodzić na konkretnym słowie — z przyczyną w
szablonie, nie w `$HOME` (i jak to sprawdzono)**
```
pycaps render --input test.mp4 --output ctrl_fast.mp4 --template fast --subtitle-data wynik.json
```
Wynik testu: **błąd**, ten sam co opisany wyżej —
`RuntimeError: Error rendering word 'jest': Page.screenshot: Clipped area is either empty or
outside the resulting image`, plik nie powstaje. **To wystąpiło z domyślnym, nienadpisanym `$HOME`**
— dowód, że przyczyna nie leży w izolacji katalogu domowego (test kontrolny z nadpisanym `HOME` i
szablonem `classic` na identycznym materiale zakończył się sukcesem, patrz sekcja 2). Najbardziej
prawdopodobna przyczyna: reguła CSS szablonu `fast` daje temu konkretnemu słowu/klasie zerowy
rozmiar renderowanego elementu, co Playwright odrzuca przy próbie zrzutu ekranu tego fragmentu.
**Praktyczny wniosek: jeśli render zawodzi na konkretnym słowie z komunikatem o „Clipped area", zmień
szablon** (w teście `classic`, `minimalist` i `hype` na tym samym materiale renderowały się
bezproblemowo) **zanim zaczniesz podejrzewać środowisko/`$HOME`/Playwright** — to szybszy i trafniejszy
pierwszy krok diagnostyczny niż zmiana zmiennych środowiskowych.

## 4a. Szablony i kontrola treści — próba 02.10.2026

Klip pionowy 1080×1920, 13,5 s, lektor (XTTS — wycofany 02.10.2026, zamiast niego `python-lektor-chatterbox`; 2 zdania), wszystkie 12 szablonów z `--lang pl
--whisper-prompt "Danaco"`:

| Szablon | Wynik | Co pokazuje na ekranie |
|---|---|---|
| `classic`, `default` | OK, 34 s | cały segment (5–7 linii tekstu) — „ściana tekstu”, do rolek się nie nadaje; do nagrań poziomych z dłuższym czytaniem |
| `hype`, `explosive`, `fast`, `vibrant` | OK, 33–41 s | 1–3 słowa, duże, kolorowe podświetlenie — styl rolek |
| `line-focus`, `word-focus` | OK, 31–37 s | 2–4 słowa w ramce z podświetleniem aktywnego słowa; domyślnie **na środku kadru** — zasłaniały treść filmu |
| `minimalist`, `neo-minimal`, `retro-gaming` | OK, 35–40 s | małe napisy, słabo czytelne na telefonie przy 1080×1920 |
| `model` | **błąd** `JSONDecodeError("Extra data"…)` po 1 s | nie używać |

Wcześniej opisany błąd szablonu `fast` (`Clipped area is either empty`) w tej próbie nie wystąpił —
zależy od konkretnego słowa i miejsca; przy takim błędzie zmień szablon lub `--layout-align`.

Decyzje:
- **Rolki 9:16** — `hype`/`explosive`/`fast` albo `word-focus` z `--layout-align bottom
  --layout-align-offset -0.15` (nad interfejsem aplikacji, nie na twarzy/produkcie).
- **Treść przed stylem.** Transkrypcja Whispera trafia na ekran bez korekty: w próbie napis
  pokazał „Danaco w **PONTU**” (słowo dopowiedziane przez lektora XTTS, wycofanego 02.10.2026 m.in. z tego powodu — zamiast niego `python-lektor-chatterbox`).
  Sprawdź i popraw transkrypcję, zanim zaczniesz renderować warianty:

```bash
whisperx klip.mp4 --model turbo --language pl --compute_type int8 --threads 8 \
  --initial_prompt "Firma Danaco." --output_dir tr --output_format json      # czasy słów
# … popraw tr/klip.json (słowa w segments[].words[].word; usuń/zmień błędne) …
pycaps render --input klip.mp4 --output wynik.mp4 --template hype \
  --transcript tr/klip_pop.json --transcript-format whisper_json --layout-align bottom
```

Z gotową transkrypcją render trwał **9 s zamiast ok. 35 s** (pycaps pomija własnego Whispera) — przy
kilku wariantach stylu transkrybuj raz, renderuj wiele razy. Alternatywa interaktywna:
`--transcription-preview` (wymaga człowieka przy terminalu).
- Kontrola wyniku: klatki co 1–2 s (`ffmpeg9 … -vf "select='not(mod(n,40))',scale=270:-1,tile=6x1"`),
  czy napis nie wychodzi poza kadr, nie zasłania twarzy/logo i ma polskie znaki.

## 5. Jakość, wydajność, pułapki

- **Pierwsze wywołanie w sesji jest wolne (~1,5–2 min), kolejne szybkie (~15 s)** — to koszt
  wczytania 1,6 GB modelu Whisper z dysku. Jeśli zadanie wymaga wielu renderów pod rząd, planuj
  pierwszy jako „rozgrzewkę" i nie licz jego czasu jako reprezentatywnego dla kolejnych.
- **`--whisper-model tiny/base/medium` nie zadziała** — modele te nie są pobrane na serwer, a
  piaskownica nie pozwala ściągnąć ich z sieci ogólnej. Zostań przy `turbo`.
- **`pycaps preview-styles` nie działa w piaskownicy bez okna** — wymaga webview GTK/Qt, którego tu
  nie ma (`WebViewException`, potwierdzone testem). Do oceny stylu użyj `--preview-time` na
  prawdziwym renderze.
- **`--preview-time`/`--preview` nie transkrybują materiału** — używają tekstu zastępczego
  („dummy"), więc oceniają tylko wygląd/tempo animacji stylu, nie treść napisów (potwierdzone
  testem: log jawnie o tym informuje). Do oceny transkrypcji potrzebny jest pełny render.
- **Plik `.json` zapisywany automatycznie po każdym renderze jest gotowym wejściem dla
  `--subtitle-data`** (potwierdzone testem) — transkrybuj raz, dalej iteruj stylami bez ponownego
  wywoływania Whisper.
- **Auto-emoji w szablonach wymagających API (np. `hype`) wyłącza się po cichu bez klucza** — log
  pisze ostrzeżenie, render się kończy normalnie, po prostu bez emoji. To nie błąd wymagający
  naprawy, chyba że klient wprost chce emoji — wtedy potrzebny byłby klucz API (poza zakresem tego,
  co jest testowalne bez sekretów).
- **Transkrypcja bez `--lang pl` bywa niepewna na krótkich/cichych fragmentach** — zawsze podawaj
  język explicite dla materiału polskiego.
- **Rozmiar wynikowego wideo silnie zależy od liczby segmentów napisów, nie tylko długości
  materiału** — szablon `hype` (gęste tagowanie, więcej klipów graficznych) dał plik ~1,5× większy
  niż `minimalist` na tym samym materiale wejściowym.
- **Render korzysta z headless Chromium** — to najciężej ważący komponent procesu poza samym
  Whisperem; nie próbuj równoległych renderów na tej samej maszynie bez `flock` na ciężki zamek,
  zgodnie z zasadami zlecenia.

## 6. Łączenie z innymi programami serwera

- **Przygotowanie materiału:** `auto-editor` (wycięcie cisz przed renderem napisów, żeby nie
  animować pustych fragmentów), `ffmpeg-normalize` (ujednolicenie głośności przed transkrypcją —
  Whisper radzi sobie lepiej z równym poziomem audio).
- **Alternatywna/uzupełniająca transkrypcja:** `whisperx --diarize`, gdy trzeba rozdzielić kilku
  mówców — wynik można podać do `pycaps` przez `--transcript`/`--subtitle-data` (format do
  zweryfikowania osobno, nieprzetestowane w tej sesji).
- **Weryfikacja wyniku:** `ffprobe9` (parametry pliku), `ffmpeg-quality-metrics` (jeśli trzeba
  porównać jakość skompresowanego wideo z oryginałem po dodaniu napisów).
- **Dalsza postprodukcja:** `ffmpeg9` do złożenia z dodatkową muzyką/przejściami po nałożeniu
  napisów, `MP4Box` do finalnego pakowania (fast start pod publikację w sieci).
