---
name: demucs
description: "Demucs 4.1 (HTDemucs, CPU, modele z dysku) na serwerze Danaco — rozdzielanie nagrania muzycznego na ścieżki (stemy): wokal, perkusja, bas, reszta, a modelem htdemucs_6s także gitara i fortepian; tryb dwóch ścieżek (wokal + podkład) do karaoke i wersji instrumentalnych; wybór modelu (htdemucs szybki, htdemucs_ft dokładniejszy, htdemucs_6s sześć ścieżek), jakość (--shifts, --overlap, --segment), zapis WAV 16/24/32-bit, FLAC, MP3, własne nazwy plików, wsad i ocena jakości SDR. Użyj, gdy pada „wyciągnij wokal z piosenki”, „wersja instrumentalna / karaoke”, „odseparuj perkusję albo bas”, „stemy do remiksu”, „usuń muzykę spod lektora”, „podkład bez głosu”. Odszumianie mowy — deep-filter; transkrypcja — whisperx; inne modele separacji (MDX, Roformer) — audio-separator (python-dzwiek)."
license: Demucs — MIT; wagi HTDemucs — licencja projektu (użycie komercyjne dozwolone). Prawa do rozdzielanego utworu ma jego właściciel — separacja nie daje prawa do użycia cudzego nagrania.
---

# Demucs — rozdzielanie nagrania na ścieżki

## 1. Do czego służy, kiedy sięgać, a kiedy nie

Demucs (Meta AI) to sieć neuronowa rozdzielająca miks muzyczny na źródła. Wersja 4 (**HTDemucs**,
hybrydowy transformer pracujący jednocześnie na przebiegu i spektrogramie) jest jednym z najlepszych
otwartych modeli separacji. Na serwerze: **Demucs 4.1** w środowisku `whisperx`, trzy modele na dysku
(`/danaco-nexus/danaco-programs/modele/muzyka/hf/hub`): `htdemucs`, `htdemucs_ft`, `htdemucs_6s`. Nakładka ustawia
`HF_HUB_CACHE`, więc działa bez sieci na każdym koncie.

Zmierzone (01.10.2026, CPU, miks testowy 6,74 s stereo 44,1 kHz: głos lektora + bas + akordy + bęben):

| Wariant | Czas | Pamięć | Wynik |
|---|---:|---:|---|
| `htdemucs --two-stems vocals` | 3,08 s | 1,12 GB | vocals.wav, no_vocals.wav |
| `htdemucs_ft --two-stems vocals` | 8,65 s | 1,68 GB | jw.; SDR wokalu 9,0 dB (jak htdemucs na tak prostym miksie) |
| `htdemucs` (4 ścieżki) + `--mp3` | 3,34 s | — | vocals, drums, bass, other (MP3) |
| `htdemucs_6s` | 3,09 s | — | vocals, drums, bass, guitar, piano, other |
| `htdemucs --shifts 2` | 4,91 s | — | lepsza jakość kosztem czasu |

Czasy obejmują ładowanie modelu (ok. 2 s); na długich utworach separacja trwa ułamek czasu nagrania
(htdemucs na CPU — kilka razy szybciej niż czas rzeczywisty).

Kiedy sięgać:
- wokal osobno / podkład bez wokalu (karaoke, wersja instrumentalna, a cappella);
- stemy do remiksu, analizy, nauki gry (sam bas, sama perkusja);
- usunięcie muzyki spod mowy w nagraniu (wywiad z muzyką w tle → `vocals` to mowa);
- przygotowanie materiału do transkrypcji (mowa bez muzyki) lub do konwersji głosu.

Kiedy NIE — i czym:

| Zadanie | Program | Dlaczego |
|---|---|---|
| Szum tła w nagraniu mowy (wentylator, ulica) | `deep-filter` (skill `deepfilternet`) | to nie muzyka — DeepFilterNet jest do szumu |
| Inne modele separacji (MDX-Net, Roformer, UVR) | `audio-separator` (środowisko python-dzwiek) | większy wybór modeli, inne mocne strony |
| Transkrypcja | `whisperx` | separacja tylko pomaga przy głośnej muzyce |
| Zmiana barwy wokalu | `python-glos-konwersja` | po separacji |
| Mastering, głośność | `ffmpeg loudnorm`, `sox`, skill `audacity` | Demucs nie masteruje |

## 2. Ścieżki na serwerze

| Co | Gdzie |
|---|---|
| Nakładka | `/danaco-nexus/danaco-programs/bin/demucs` (ustawia `HF_HUB_CACHE=/danaco-nexus/danaco-programs/modele/muzyka/hf/hub`) |
| Program | `/danaco-nexus/danaco-programs/dzwiek/whisperx/srodowisko/bin/demucs` (środowisko whisperx: torch CPU) |
| Modele | `/danaco-nexus/danaco-programs/modele/muzyka/hf/hub/models--adefossez--HTDemucs`, `…--HTDemucs-ft`, `…--HTDemucs-6s` |
| Python z biblioteką (API) | `/danaco-nexus/danaco-programs/dzwiek/whisperx/srodowisko/bin/python` (`import demucs.api`) |

Bez nakładki (albo z innym `HF_HUB_CACHE`) Demucs próbuje pobrać wagi z `dl.fbaipublicfiles.com` do
`TORCH_HOME` — w piaskownicy bez sieci kończy się błędem, a na kontach bez prawa zapisu w `TORCH_HOME`
— `PermissionError`. Zawsze wywołuj `demucs` z `bin/`.

## 3. Pliki tymczasowe i cache

Wyniki trafiają do `-o KATALOG/<model>/<nazwa-utworu>/<ścieżka>.wav` (domyślnie `separated/` w katalogu
bieżącym) — pracuj w katalogu projektu albo `$TMPDIR`. WAV-y stemów są duże (4 ścieżki × rozmiar
oryginału w 16 bitach); do odsłuchu i wysyłki używaj `--mp3` lub `--flac`.

## 4. Modele — który wybrać

| Model | Ścieżki | Charakter | Kiedy |
|---|---|---|---|
| `htdemucs` (domyślny) | vocals, drums, bass, other | szybki, bardzo dobry | większość zadań, wsad |
| `htdemucs_ft` | jw. | „fine-tuned”: osobny model na każdą ścieżkę — ok. 3× wolniej, zwykle lepszy wokal na prawdziwych utworach | materiały do publikacji, a cappella |
| `htdemucs_6s` | + guitar, piano | eksperymentalny: gitara dobrze, fortepian słabiej (przecieki do other) | gdy potrzebne gitara/fortepian osobno |

`--two-stems vocals` (albo `drums`, `bass`, `other`, `guitar`, `piano` w 6s) daje dwie ścieżki: wybraną
i sumę reszty (`no_vocals`) — sumę liczy się z pozostałych stemów (`--other-method add`, domyślnie),
więc jest spójna z wybraną ścieżką.

## 5. Przepisy krok po kroku (sprawdzone 01.10.2026)

### Przepis 1. Wokal i podkład (karaoke, wersja instrumentalna)

```bash
demucs -n htdemucs --two-stems vocals -o rozdzielone piosenka.mp3
# rozdzielone/htdemucs/piosenka/vocals.wav, no_vocals.wav
```

Wejście: MP3, WAV, FLAC, M4A, OGG (dekoduje przez ffmpeg). Wynik: WAV 44,1 kHz stereo 16 bit.
Do publikacji przelicz to samo z `-n htdemucs_ft` i porównaj odsłuchem fragmenty z gęstym miksem.

### Przepis 2. Cztery albo sześć ścieżek

```bash
demucs -n htdemucs -o stemy utwor.wav                 # vocals, drums, bass, other
demucs -n htdemucs_6s -o stemy utwor.wav              # + guitar, piano
```

Sprawdzone: oba warianty ok. 3 s dla 6,7 s nagrania (z ładowaniem modelu). Suma wszystkich stemów
odtwarza miks (z dokładnością do niewielkiej różnicy) — można to sprawdzić `sox -m … suma.wav` i
porównaniem z oryginałem.

### Przepis 3. Format wyjścia i nazwy plików

```bash
demucs -n htdemucs --mp3 --mp3-bitrate 192 -o wyn utwor.wav        # MP3 (sprawdzone: 4 pliki .mp3)
demucs -n htdemucs --flac -o wyn utwor.wav                          # bezstratnie, mniejsze niż WAV
demucs -n htdemucs --int24 -o wyn utwor.wav                         # WAV 24 bit (dalsza obróbka)
demucs -n htdemucs --two-stems vocals --filename "{track}_{stem}.{ext}" -o wyn utwor.wav
# sprawdzone: wyn/htdemucs/utwor_vocals.wav, utwor_no_vocals.wav (płasko, bez podkatalogu utworu)
```

Zmienne w `--filename`: `{track}` (nazwa pliku wejściowego bez rozszerzenia), `{trackext}`, `{stem}`,
`{ext}`. `--clip-mode rescale` (domyślnie) chroni przed przesterowaniem stemów; `clamp` ucina szczyty.

### Przepis 4. Jakość kosztem czasu: `--shifts`, `--overlap`, `--segment`

```bash
demucs -n htdemucs --two-stems vocals --shifts 2 -o wyn utwor.wav     # sprawdzone: 4,91 s zamiast 3,08 s
demucs -n htdemucs_ft --two-stems vocals --shifts 3 --overlap 0.5 -o wyn utwor.wav   # najwyższa jakość
```

- `--shifts N` — N przesunięć wejścia i uśrednienie wyników (zwykle +0,2–0,5 dB SDR, mniej artefaktów);
  czas rośnie liniowo z N.
- `--overlap` (domyślnie 0,25) — nakładanie fragmentów; 0,5 mniej słyszalnych szwów kosztem czasu.
- `--segment` — długość fragmentu w sekundach (dla HTDemucs maks. ok. 7,8 s); mniejszy = mniej pamięci.
- `-j N` — równoległe zadania (więcej pamięci, szybciej na wielu rdzeniach).

### Przepis 5. Usunięcie muzyki spod mowy (wywiad, film z podkładem)

```bash
ffmpeg9 -y -i film.mp4 -vn -ac 2 -ar 44100 dzwiek.wav
demucs -n htdemucs_ft --two-stems vocals -o sep dzwiek.wav           # vocals = mowa, no_vocals = muzyka/efekty
deep-filter sep/htdemucs_ft/dzwiek/vocals.wav -o czyste/             # opcjonalnie: resztki szumu (skill deepfilternet)
ffmpeg9 -y -i film.mp4 -i czyste/vocals.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k film-bez-muzyki.mp4
```

Demucs traktuje mowę jak wokal — działa dobrze, gdy muzyka jest wyraźnie muzyką (instrumenty, rytm).
Przy efektach dźwiękowych (oklaski, ulica) część zostaje w `vocals` — wtedy dodatkowo `deep-filter`.
Do transkrypcji nagrań z głośną muzyką ten łańcuch poprawia skuteczność `whisperx`.

### Przepis 6. Nowy podkład pod oryginalny wokal (remiks, wersja reklamowa)

```bash
demucs -n htdemucs_ft --two-stems vocals -o sep piosenka.mp3
ffmpeg9 -y -i sep/htdemucs_ft/piosenka/vocals.wav -i nowy_podklad.wav -filter_complex \
  "[1]volume=0.7[p];[0][p]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1" -ar 44100 remiks.wav
```

Tempo i tonacja nowego podkładu muszą pasować do wokalu: tempo zmierzysz `aubio tempo` (skill `aubio`),
wyrównasz `rubberband -T`. Duck (ściszanie podkładu pod wokalem) — `sidechaincompress` w ffmpeg9.

### Przepis 7. Ocena jakości separacji (SDR), gdy znasz źródło

```python
import soundfile as sf, numpy as np                     # python środowiska glos albo whisperx
ref, sr = sf.read('glos_oryginal.wav'); est, _ = sf.read('wyn/htdemucs/miks/vocals.wav')
k = min(len(ref), len(est)); s, e = ref[:k], est[:k]
print('SDR %.1f dB' % (10 * np.log10(np.sum(s**2) / np.sum((s - e)**2))))
```

Sprawdzone na miksie testowym (lektor + bas + akordy + bęben): SDR wokalu 9,0 dB dla htdemucs
i htdemucs_ft (miks był znormalizowany do −1 dB, więc wartość jest zaniżona — skala sygnałów różni się
od oryginału). Orientacyjnie: > 8 dB bardzo dobra separacja, 5–8 dB dobra z drobnymi przeciekami,
< 4 dB słyszalne artefakty. Bez źródła oceniasz odsłuchem i spektrogramem
(`sox vocals.wav -n spectrogram -o v.png`: w ścieżce wokalu nie powinno być pionowych prążków perkusji).

### Przepis 8. API Pythona (wsad w jednym procesie)

```python
import demucs.api                                        # python: /danaco-nexus/danaco-programs/dzwiek/whisperx/srodowisko/bin/python
s = demucs.api.Separator(model="htdemucs", segment=7, shifts=0, jobs=4)
orig, stems = s.separate_audio_file("miks.wav")          # słownik: drums, bass, other, vocals (tensory)
for name, src in stems.items():
    demucs.api.save_audio(src, f"wyn_{name}.wav", samplerate=s.samplerate)
```

Sprawdzone: 4 stemy w 2,5 s łącznie z ładowaniem modelu, `samplerate` 44100. Uruchamiaj z
`HF_HUB_CACHE=/danaco-nexus/danaco-programs/modele/muzyka/hf/hub` (nakładka `demucs` ustawia to tylko dla polecenia,
nie dla własnego Pythona). Model ładuje się raz — dla wielu plików szybciej niż wielokrotne `demucs`.

### Przepis 9. Wsad katalogu utworów

```bash
mkdir -p stemy
demucs -n htdemucs --two-stems vocals --mp3 -o stemy muzyka/*.mp3 2>&1 | tee demucs.log
grep -c "Separated tracks" demucs.log                    # jedno „Separated…” na całe wywołanie
ls stemy/htdemucs/*/vocals.mp3 | wc -l                   # tyle ile utworów
```

Jedno wywołanie z wieloma plikami ładuje model raz. Przy setkach utworów uruchamiaj w tle z `nice -n 10`
i dziennikiem; zerknij na pierwsze wyniki, zanim zostawisz całość.

### Przepis 10. Długie nagrania i pamięć

Demucs dzieli wejście na fragmenty (`--segment`) — pamięć nie rośnie z długością utworu, ale czas tak.
Godzinny koncert: `htdemucs` kilkanaście minut na CPU, `htdemucs_ft` ok. trzy razy dłużej. Pamięć ok.
1,1–1,7 GB na proces (pomiar wyżej); przy `-j 8` więcej. Na współdzielonym serwerze: `nice -n 10`,
`-j 4`, jeden duży proces zamiast kilku równoległych.

### Przepis 11. Stemy dla realizatora (DAW): format, nazwy, wyrównanie

```bash
demucs -n htdemucs_ft --int24 --filename "{track}_{stem}.{ext}" -o stemy-daw sesja.wav
cd stemy-daw/htdemucs_ft && for f in *.wav; do sox --i -D "$f"; done | sort -u     # ta sama długość każdego stemu
```

Dobre praktyki przekazania stemów: 24 bit WAV (zapas do dalszej obróbki), ta sama częstotliwość co
oryginał, ten sam punkt startu (Demucs zachowuje wyrównanie — stemy zaczynają się od zera), nazwy
`Utwor_vocals.wav`, w notatce: model, `--shifts`, tempo (`aubio tempo`) i tonacja. Nie normalizuj
stemów osobno — zmieniłbyś proporcje miksu.

### Przepis 12. Karaoke: podkład i tekst

```bash
demucs -n htdemucs_ft --two-stems vocals -o sep piosenka.mp3
whisperx sep/htdemucs_ft/piosenka/vocals.wav --language pl --model turbo --compute_type int8 \
  --model_cache_only True -o tekst -f srt                 # tekst z czystego wokalu — dokładniej niż z miksu
ffmpeg9 -y -f lavfi -i color=c=black:s=1280x720:r=25 -i sep/htdemucs_ft/piosenka/no_vocals.wav \
  -vf "subtitles=tekst/vocals.srt:force_style='FontName=DejaVu Sans,FontSize=36,Alignment=10'" \
  -shortest -c:v libx264 -crf 23 -c:a aac karaoke.mp4
```

Transkrypcja z odseparowanego wokalu jest wyraźnie lepsza niż z pełnego miksu (muzyka nie myli modelu).
Tekst piosenki sprawdź ręcznie — śpiew, rymy i powtórzenia bywają rozpoznane z błędami.

### Przepis 13. Rytm i analiza z wydzielonej perkusji

```bash
demucs -n htdemucs --two-stems drums -o sep utwor.wav
aubio tempo sep/htdemucs/utwor/drums.wav                   # tempo z czystej perkusji — stabilniejsze
aubio onset sep/htdemucs/utwor/drums.wav > uderzenia.txt   # momenty uderzeń, np. do cięć montażu w rytm
```

Analiza rytmu na samej perkusji daje mniej fałszywych uderzeń (wokal i instrumenty melodyczne nie
mylą detektora) — przydatne przy montażu wideo do muzyki (skill `aubio`).

### Przepis 14. Gdy Demucs nie wystarcza — inne modele

Na serwerze jest też `audio-separator` (środowisko python-dzwiek) z modelem MelBandRoformer
(`/danaco-nexus/danaco-programs/modele/dzwiek/melbandroformer/MelBandRoformer.ckpt`) — modele Roformer często dają
czystszy wokal niż HTDemucs (wyższe SDR w rankingach), ale są wolniejsze i mają tylko dwie ścieżki.
Domyślny katalog modeli `audio-separator` to `/tmp/audio-separator-models` — wskazuj
`--model_file_dir /danaco-nexus/danaco-programs/modele/dzwiek/melbandroformer -m MelBandRoformer.ckpt`, żeby nie
pobierał niczego z sieci. Porównaj obie separacje odsłuchem na najtrudniejszym fragmencie (gęsty refren).

### Przepis 15. Kontrola spójności: suma stemów = oryginał

```bash
cd wyn/htdemucs/utwor
sox -m -v 1 vocals.wav -v 1 drums.wav -v 1 bass.wav -v 1 other.wav suma.wav
sox -m -v 1 suma.wav -v -1 ../../../utwor.wav roznica.wav           # oryginał odjęty od sumy
sox roznica.wav -n stat 2>&1 | grep 'RMS     amplitude'
```

Sprawdzone na miksie testowym: RMS oryginału 0,131, RMS różnicy 0,0074 — różnica ok. −25 dB poniżej
sygnału, czyli stemy po zsumowaniu odtwarzają miks niemal w całości (resztę stanowi przetwarzanie
modelu). Duża różnica oznacza problem z plikami (inna częstotliwość, przycięcie, normalizacja stemów
osobno) — sprawdź przed wysłaniem stemów realizatorowi.

### Przepis 16. Tylko fragment (oszczędność czasu i próby ustawień)

```bash
ffmpeg9 -y -ss 2 -t 3 -i utwor.wav fragment.wav            # najtrudniejsze 3–20 s (refren, gęsty miks)
demucs -n htdemucs_ft --two-stems vocals -o frag fragment.wav
```

Sprawdzone: fragment rozdzielony do `frag/htdemucs_ft/fragment/vocals.wav` i `no_vocals.wav`. Na fragmencie
porównujesz modele i ustawienia (`htdemucs` vs `htdemucs_ft`, `--shifts 0/2/3`) w kilka sekund, a dopiero
wybrany wariant uruchamiasz na całości. Fragment wycinaj z WAV-a (dokładne granice); z MP3 `-ss` przed
`-i` bywa niedokładne o kilkadziesiąt ms — nieistotne przy próbach.

### Przepis 17. Typowe zastosowania w agencji — wiedza praktyczna

- **Reklama z muzyką z biblioteki**: separacja nie jest potrzebna — biblioteki (skill `biblioteki-zasobow`,
  `stock-szukaj`) dają wersje instrumentalne; separacja tylko dla własnych nagrań klienta.
- **Film z wywiadem nagranym przy muzyce w tle**: przepis 5; jeśli muzyka jest cicha, wystarczy sam
  `deep-filter`.
- **Wersja językowa filmu** (nowy lektor, ta sama muzyka i efekty): `--two-stems vocals` daje
  `no_vocals` = muzyka i efekty, pod które podkładasz nowego lektora (`piper`, `kokoro`, `python-lektor-chatterbox`).
- **Podcast z dżinglem**: dżingiel jest osobnym plikiem — nie separuj, tylko wytnij i wstaw ponownie.
- **Nauka gry, transkrypcja nut**: `htdemucs_6s` (gitara, fortepian) + `aubio notes` / narzędzia MIDI.

## 6. Integracja z innymi programami serwera

- `ffmpeg9` — wydobycie dźwięku z wideo, ponowne złożenie, miks, normalizacja, karaoke.
- `whisperx` — transkrypcja z odseparowanego wokalu (lepsza niż z miksu).
- `deep-filter` — szum tła w mowie po separacji.
- `aubio`, `rubberband` — tempo, uderzenia, dopasowanie podkładu.
- `audio-separator` (python-dzwiek) — modele MDX/Roformer.
- `python-glos-konwersja` — zmiana barwy wokalu po separacji.
- `sox`, `audiowaveform` — kontrola (statystyki, spektrogram, przebieg).
- `piper`, `kokoro`, `python-lektor-chatterbox` — nowy lektor na `no_vocals` w wersjach językowych filmu.
- `audacity` (skill) — przepisy wsadowe dalszej obróbki stemów (fade, korektor, kompresja).

## 7. Wydajność

- Ładowanie modelu ok. 2 s; `htdemucs` kilka razy szybciej niż czas rzeczywisty, `htdemucs_ft` ok. 3×
  wolniej od `htdemucs`, `--shifts N` mnoży czas.
- Pamięć: 1,1 GB (htdemucs), 1,7 GB (htdemucs_ft) na proces; `-j` zwiększa.
- Wiele utworów — jedno wywołanie albo API w jednym procesie (model ładowany raz).
- Szacunek do planowania: 3-minutowy utwór — `htdemucs` ok. 30–60 s, `htdemucs_ft` 1,5–3 min,
  z `--shifts 3` odpowiednio ×3 (zależnie od obciążenia serwera; zmierz na fragmencie).

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Próba pobierania z `dl.fbaipublicfiles.com`, `PermissionError` w TORCH_HOME | brak `HF_HUB_CACHE` (wywołanie spoza nakładki) | `demucs` z `/danaco-nexus/danaco-programs/bin` albo `HF_HUB_CACHE=/danaco-nexus/danaco-programs/modele/muzyka/hf/hub` |
| W wokalu słychać werble i talerze | trudny miks, szybki model | `htdemucs_ft`, `--shifts 2–3` |
| Fortepian w `other`, nie w `piano` | ograniczenie `htdemucs_6s` | akceptuj albo inny model |
| Brak pliku MP3/FLAC | brak opcji formatu | `--mp3`/`--flac` |
| Stemy po zsumowaniu głośniejsze od oryginału | normalizacja stemów osobno | nie normalizuj; `--clip-mode rescale` |
| Bardzo długi czas na godzinnym nagraniu | `htdemucs_ft` + shifts | `htdemucs` bez shifts do podglądu, wybrane fragmenty dokładniej |
| `audio-separator` pobiera modele do /tmp | domyślny katalog modeli | `--model_file_dir` z dysku (przepis 14) |
| Suma stemów wyraźnie różni się od oryginału | normalizacja albo zmiana częstotliwości stemów | kontrola z przepisu 15; stemy bez dodatkowej obróbki |
| Własny skrypt z `demucs.api` próbuje pobierać | `HF_HUB_CACHE` ustawia tylko nakładka polecenia | ustaw zmienną w skrypcie albo przed `python` (przepis 8) |
| Wejście M4A/AAC nie wczytuje się | brak dekodera w ścieżce | `ffmpeg9 -i in.m4a in.wav` przed separacją |

## 9. Checklista

- [ ] Prawo do użycia utworu (separacja nie zmienia praw autorskich ani praw do wykonania).
- [ ] Model dobrany: `htdemucs` próby i wsad, `htdemucs_ft` do publikacji, `htdemucs_6s` dla gitary/fortepianu.
- [ ] Format wyjścia do celu (WAV 24 bit dla DAW, MP3 do odsłuchu).
- [ ] Odsłuch najtrudniejszego fragmentu (refren) i spektrogram wokalu.
- [ ] Przy mowie z muzyką: separacja → deep-filter → transkrypcja/montaż.
- [ ] Ustawienia (model, shifts) wybrane na fragmencie (przepis 16), dopiero potem całość.
- [ ] Suma stemów sprawdzona względem oryginału (przepis 15) przed przekazaniem do DAW.
- [ ] W notatce dla odbiorcy: model, opcje, tempo, częstotliwość, głębia bitowa.

## 10. Ścieżka nauki

Zasada: separacja to kompromis — zawsze odsłuchaj wynik na najtrudniejszym fragmencie, zanim
przetworzysz całość, i porównaj przynajmniej dwa ustawienia (szybkie i dokładne). Liczby z pomiarów
w tym skillu pochodzą z prostego miksu testowego; prawdziwe utwory z gęstą aranżacją wypadają gorzej
i to na nich różnica między `htdemucs` a `htdemucs_ft` jest słyszalna.

1. Przepis 1 i 3 — wokal i podkład, formaty wyjścia i nazwy plików.
2. Przepis 4 i 7 — jakość i jej pomiar.
3. Przepisy 5, 12, 13 — zastosowania: mowa spod muzyki, karaoke, rytm.
4. Przepisy 8–11, 14 — wsad, API, przekazanie stemów, inne modele.

## 11. Licencja

Demucs — MIT; wagi HTDemucs — użycie komercyjne dozwolone. Separacja cudzego utworu nie daje prawa do
publikacji wokalu ani podkładu — potrzebna licencja właściciela nagrania i utworu (wydawca, ZAiKS itp.).
