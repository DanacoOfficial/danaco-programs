---
name: kokoro
description: "Kokoro 0.9.4 (model 82M, CPU, offline) na serwerze Danaco — szybki lektor do pliku WAV 24 kHz po angielsku (USA i UK, 28 głosów), hiszpańsku, francusku, włosku, portugalsku, hindi, japońsku i chińsku (54 głosy łącznie), BEZ polskiego. Polecenie kokoro (głos, język, prędkość, tekst z pliku) oraz API Pythona KPipeline: podział na akapity z pauzami, mieszanie głosów (własna barwa marki), nadpisywanie wymowy nazw własnych składnią [Słowo](/fonemy/), znaczniki czasu słów i napisy SRT zsynchronizowane z lektorem, wsad wielu tekstów w jednym procesie. Użyj, gdy pada „lektor po angielsku”, „voice-over EN do filmu”, „angielska wersja nagrania”, „napisy do lektora”, „wymowa nazwy firmy po angielsku”, „szybka próbka głosu”. Lektor po polsku: piper, python-lektor-lekkie, python-lektor-voxcpm, python-lektor-chatterbox (klon głosu)."
license: Kokoro-82M — Apache-2.0 (wagi i kod); głosy z pakietu modelu — Apache-2.0; misaki (fonemizacja) — Apache-2.0; espeak-ng (języki inne niż angielski) — GPL-3.0. Użycie komercyjne dozwolone.
---

# kokoro — szybki lektor wielojęzyczny (bez polskiego)

## 1. Do czego służy, kiedy sięgać, a kiedy nie

Kokoro to mały (82 mln parametrów) model syntezy mowy: tekst → fonemy (biblioteka misaki; dla języków
innych niż angielski przez espeak-ng) → dźwięk 24 kHz mono. Jest szybki na CPU i brzmi naturalnie po
angielsku. Na serwerze: **Kokoro 0.9.4** w środowisku `dzwiek/glos`, wagi i 54 głosy w
`/danaco-nexus/danaco-programs/modele/lektor/kokoro-82m`, podpięte w pamięci Hugging Face jako `hexgrad/Kokoro-82M` —
działa bez sieci (`HF_HUB_OFFLINE=1`).

Zmierzone (01.10.2026, CPU, obciążony serwer): zdanie angielskie 4,25 s dźwięku → **3,8 s** całego
polecenia (z ładowaniem modelu), szczyt pamięci 1,3 GB; w API po załadowaniu (0,7 s) dwa akapity 7,2 s
dźwięku w 1,2 s — kilka razy szybciej niż czas rzeczywisty.

Kiedy sięgać:
- lektor po angielsku do filmu, prezentacji, reklamy, aplikacji;
- wersje językowe krótkich komunikatów (hiszpański, francuski, włoski, portugalski…);
- napisy zsynchronizowane z lektorem (znaczniki czasu słów — przepis 6);
- szybkie próbki głosu, prototyp dialogu, dźwięki interfejsu z mową.

Kiedy NIE — i czym:

| Zadanie | Program | Dlaczego |
|---|---|---|
| Lektor **po polsku** | `piper` (głosy pl_PL: darkman, gosia, mc_speech), `python-lektor-lekkie` | Kokoro nie ma polskiego — polski tekst czyta z angielskim akcentem i błędną wymową |
| Polski lektor wysokiej jakości, ekspresja | `python-lektor-voxcpm`, `python-lektor-f5` | lepsza prozodia, wolniejsze |
| Głos konkretnej osoby (klon z próbki) | `python-lektor-chatterbox`, `python-lektor-voxcpm` | Kokoro nie klonuje głosu |
| Zmiana barwy istniejącego nagrania | `python-glos-konwersja` (Seed-VC) | konwersja głosu |
| Najwyższa jakość, wiele języków, nowy głos z opisu | `python-lektor-voxcpm` | 48 kHz, wolniejszy (RTF ~2 na CPU) |
| Transkrypcja nagrania | `whisperx` | odwrotny kierunek |

## 2. Ścieżki na serwerze

| Co | Gdzie |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/bin/kokoro` → skrypt w `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/kokoro` |
| Python z biblioteką (API) | `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python` (kokoro, misaki, torch CPU, soundfile, numpy) |
| Model i głosy | `/danaco-nexus/danaco-programs/modele/lektor/kokoro-82m/` (`kokoro-v1_0.pth`, `config.json`, `voices/*.pt` — 54 pliki) |
| Pamięć HF | `hexgrad/Kokoro-82M` w `/danaco-nexus/danaco-cache/huggingface` wskazuje na pliki powyżej |
| Fonemizacja nieangielska | espeak-ng (skill `espeak-ng`) |

Środowisko `dzwiek/glos` deklaruje Pythona < 3.13 w metadanych kokoro/misaki, ale działa na 3.13
(sprawdzone syntezą w kilku językach — konflikt tylko metadanych, raport środowisk 01.10.2026).

## 3. Pliki tymczasowe i cache

- Wynik (`-o`) zapisuj w katalogu projektu albo w `$TMPDIR`; nic w `~`.
- Program nie pobiera niczego z sieci; gdy widzisz próbę pobrania — sprawdź, czy `HF_HUB_OFFLINE=1`
  i `HF_HOME=/danaco-nexus/danaco-cache/huggingface` są ustawione (są w `/etc/environment`).
- Komunikaty `torch.nn.utils.weight_norm is deprecated`, `dropout option adds dropout after all but last
  recurrent layer`, `Defaulting repo_id to hexgrad/Kokoro-82M` są nieszkodliwe — filtruj je w dziennikach.

## 4. Polecenie `kokoro` — opcje

```bash
kokoro -m af_heart -t 'Welcome to our studio.' -o lektor.wav
kokoro -m bf_emma -i skrypt.txt -o lektor-gb.wav -s 0.95        # tekst z pliku, nieco wolniej
echo 'Hello from the server.' | kokoro -m am_michael -o hej.wav  # tekst ze stdin
kokoro -m ff_siwis -l f -t 'Bienvenue au studio.' -o fr.wav      # język jawnie
```

| Opcja | Znaczenie |
|---|---|
| `-m, --voice` | głos (tabela niżej); wymagany w praktyce |
| `-l, --language` | `a` angielski USA, `b` angielski UK, `e` hiszpański, `f` francuski, `h` hindi, `i` włoski, `p` portugalski (BR), `j` japoński, `z` chiński; domyślnie z prefiksu głosu |
| `-t, --text` / `-i, --input-file` | tekst w argumencie / z pliku (domyślnie stdin) |
| `-o, --output-file` | plik WAV (wymagany) |
| `-s, --speed` | prędkość (1.0 normalna; 0.9 spokojniej, 1.1 żwawiej) |
| `--debug` | szczegółowy dziennik |

## 5. Głosy (54) — wybór

Prefiks: pierwsza litera = język (`a` USA, `b` UK, `e` es, `f` fr, `h` hi, `i` it, `j` ja, `p` pt-BR, `z` zh),
druga = płeć (`f` kobieta, `m` mężczyzna).

| Język | Kobiece | Męskie |
|---|---|---|
| angielski USA | `af_heart` (najlepszy na start), `af_bella`, `af_nicole`, `af_sarah`, `af_sky`, `af_nova`, `af_alloy`, `af_aoede`, `af_jessica`, `af_kore`, `af_river` | `am_michael`, `am_adam`, `am_echo`, `am_eric`, `am_fenrir`, `am_liam`, `am_onyx`, `am_puck`, `am_santa` |
| angielski UK | `bf_emma`, `bf_isabella`, `bf_alice`, `bf_lily` | `bm_george`, `bm_daniel`, `bm_fable`, `bm_lewis` |
| hiszpański | `ef_dora` | `em_alex`, `em_santa` |
| francuski | `ff_siwis` | — |
| włoski | `if_sara` | `im_nicola` |
| portugalski (BR) | `pf_dora` | `pm_alex`, `pm_santa` |
| hindi | `hf_alpha`, `hf_beta` | `hm_omega`, `hm_psi` |
| japoński | `jf_alpha`, `jf_gongitsune`, `jf_nezumi`, `jf_tebukuro` | `jm_kumo` |
| chiński | `zf_xiaobei`, `zf_xiaoni`, `zf_xiaoxiao`, `zf_xiaoyi` | `zm_yunjian`, `zm_yunxi`, `zm_yunxia`, `zm_yunyang` |

Dobór: reklama i produkt — `af_heart`, `af_bella`, `am_michael`; narracja spokojna — `bf_emma`,
`bm_george`; komunikat techniczny — `am_adam`. Zawsze zrób 2–3 próbki jednego zdania i daj
użytkownikowi do wyboru (MP3).

## 6. Przepisy krok po kroku (sprawdzone 01.10.2026)

### Przepis 1. Lektor z pliku tekstowego

```bash
cat > skrypt.txt <<'EOF'
Welcome to Danaco. We design fast websites and clear brands.
Call us today and get a free project review.
EOF
kokoro -m af_heart -i skrypt.txt -o lektor.wav
sox --i lektor.wav            # 1 kanał, 24000 Hz
```

### Przepis 2. Inne języki

```bash
kokoro -m ff_siwis -l f -t 'Bienvenue dans notre studio, nous vous présentons nos produits.' -o fr.wav   # 3,3 s → 3,7 s dźwięku
kokoro -m pf_dora  -l p -t 'Bem-vindo ao nosso estúdio.' -o pt.wav                                         # 3,1 s → 2,0 s
kokoro -m if_sara  -l i -t 'Benvenuti nel nostro studio.' -o it.wav                                        # 3,2 s → 2,5 s
```

Czas pojedynczego polecenia (ok. 3 s) to głównie ładowanie modelu — przy wielu tekstach użyj API
(przepis 7). Jakość nieangielskich głosów jest niższa niż angielskich (mniej danych treningowych) —
do materiałów premium porównaj z `python-lektor-voxcpm` albo klonem głosu.

### Przepis 3. Polski tekst — czego się spodziewać

`kokoro -m af_heart -t 'Dzień dobry, zapraszamy do naszego studia.'` tworzy plik (3,6 s), ale wymowa jest
angielska i niezrozumiała dla Polaka. Nie oddawaj takiego wyniku. Polski lektor: `piper -m
/danaco-nexus/danaco-programs/modele/piper/pl_PL-gosia-medium.onnx -f wynik.wav` (skill `piper`).

### Przepis 4. API: akapity z pauzami (python środowiska glos)

```python
import numpy as np, soundfile as sf
from kokoro import KPipeline
p = KPipeline(lang_code='a', repo_id='hexgrad/Kokoro-82M')        # 0,7 s
tekst = "Danaco builds websites.\n\nOur team answers within one business day. Call us today!"
czesci = []
for r in p(tekst, voice='af_heart', speed=1.0, split_pattern=r'\n+'):
    czesci += [r.audio.numpy(), np.zeros(int(24000 * 0.4), dtype=np.float32)]   # 0,4 s pauzy
sf.write('api.wav', np.concatenate(czesci), 24000)
```

Uruchomienie: `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python skrypt.py`. Każdy wynik `r` ma
`r.graphemes` (tekst fragmentu), `r.phonemes` (fonemy), `r.audio` (tensor float32 24 kHz), `r.tokens`
(słowa ze znacznikami czasu). Sprawdzone: 2 fragmenty, 7,17 s dźwięku, 1,2 s łącznie z ładowaniem.

### Przepis 5. Mieszanie głosów — własna barwa

```python
mix = 0.6 * p.load_voice('af_heart') + 0.4 * p.load_voice('am_michael')
for r in p(tekst, voice=mix): ...
```

Głos to tensor — średnia ważona daje barwę „pomiędzy” (sprawdzone: działa, brzmi naturalnie przy wagach
0,6/0,4). Mieszaj głosy tego samego języka; zapisz przepis (wagi) w projekcie, bo to część identyfikacji
dźwiękowej marki: `torch.save(mix, 'glos-marki.pt')` i potem `voice='glos-marki.pt'`.

### Przepis 6. Napisy SRT zsynchronizowane z lektorem

Kokoro podaje czas każdego słowa (`token.start_ts`, `token.end_ts`, sekundy od początku fragmentu):

```python
def ts(s):
    h, r = divmod(s, 3600); m, r = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(r):02d},{int(round((r - int(r)) * 1000)):03d}"
audio, srt, n, przesun = [], [], 1, 0.0
for r in p(tekst, voice='af_heart'):
    slowa = [t for t in r.tokens if t.start_ts is not None and t.text.strip() not in '.,!?']
    for i in range(0, len(slowa), 5):                      # napis co 5 słów
        g = slowa[i:i + 5]
        srt.append(f"{n}\n{ts(przesun + g[0].start_ts)} --> {ts(przesun + g[-1].end_ts)}\n{' '.join(t.text for t in g)}\n")
        n += 1
    audio.append(r.audio.numpy()); przesun += len(r.audio) / 24000
```

Wynik sprawdzony (3 napisy): `00:00:00,300 --> 00:00:02,425 Welcome to Danaco We design` … Napisy
wypalasz w filmie `ffmpeg -vf subtitles=lektor.srt` albo dołączasz jako ścieżkę (skill `napisy-srt`).
Lepiej dzielić napisy po znakach interpunkcyjnych niż co N słów — zachowaj w grupie słowa do kropki
i pilnuj maks. 42 znaków w wierszu.

### Przepis 7. Wymowa nazw własnych

Składnia misaki w tekście: `[Słowo](/fonemy IPA/)`:

```text
Welcome to [Danaco](/dənˈɑːkoʊ/). We design fast websites.
```

Sprawdzone: `r.phonemes` → `wˈɛlkəm tə dənˈɑːkoʊ. …` — nazwa czytana zgodnie z zapisem. Zanim zapiszesz
fonemy, wypisz, jak model czyta słowo domyślnie (`print(r.phonemes)`), i popraw tylko to, co źle brzmi.
Inne przydatne: liczby i skróty zapisuj słownie („twenty twenty-six”), adresy WWW — z kropką słownie
(„danaco dot pl”).

### Przepis 8. Wsad wielu tekstów w jednym procesie

```python
import json
teksty = json.load(open('komunikaty.json'))            # {"powitanie": "...", "pozegnanie": "..."}
for nazwa, t in teksty.items():
    audio = np.concatenate([r.audio.numpy() for r in p(t, voice='af_heart')])
    sf.write(f'wy/{nazwa}.wav', audio, 24000)
```

Model ładuje się raz (0,7 s), każdy komunikat to ułamek sekundy — 100 krótkich komunikatów w kilkanaście
sekund zamiast 100 × 3 s.

### Przepis 9. Do publikacji: MP3/Opus, głośność, 48 kHz

```bash
ffmpeg -y -i lektor.wav -af "loudnorm=I=-16:TP=-1.5:LRA=11" -ar 48000 lektor-48k.wav   # mowa: -16 LUFS
ffmpeg -y -i lektor-48k.wav -c:a libmp3lame -q:a 2 lektor.mp3
ffmpeg -y -i lektor-48k.wav -c:a libopus -b:a 48k lektor.opus
```

Wynik Kokoro jest mono 24 kHz — do wideo zwykle 48 kHz (`-ar 48000`) i stereo (`-ac 2`).

### Przepis 10. Lektor pod film

```bash
ffmpeg -y -i film.mp4 -i lektor-48k.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -shortest film-lektor.mp4
# z muzyką pod spodem (ściszoną) — sidechain: skill ffmpeg-9
```

Dopasowanie do długości ujęć: zmień `-s` (prędkość) zamiast rozciągać dźwięk; gdy brakuje kilku procent,
`rubberband -T 1.05` zachowa wysokość głosu.

### Przepis 11. Kontrola jakości przed oddaniem

```bash
whisperx lektor.wav --language en --model turbo --compute_type int8 --model_cache_only True -o kontrola -f txt
diff <(tr -s ' \n' ' ' < skrypt.txt) <(tr -s ' \n' ' ' < kontrola/lektor.txt)     # czy przeczytał wszystko
ffmpeg -hide_banner -i lektor.wav -af silencedetect=n=-45dB:d=0.8 -f null - 2>&1 | grep silence_   # zbyt długie pauzy
```

### Przepis 12. Dialog dwóch głosów (scenka, reklama radiowa)

```python
scenariusz = [('af_heart', 'Hi! Is this the Danaco studio?'),
              ('am_michael', 'Yes, how can I help you today?'),
              ('af_heart', 'I need a new website for my bakery.'),
              ('am_michael', 'Great. Let us start with a short call.')]
out = []
for glos, kwestia in scenariusz:
    out.append(np.concatenate([r.audio.numpy() for r in p(kwestia, voice=glos)]))
    out.append(np.zeros(int(24000 * 0.35), dtype=np.float32))     # 0,35 s między kwestiami
sf.write('dialog.wav', np.concatenate(out), 24000)
```

Sprawdzone: 4 kwestie, 29 słów, 12,15 s dźwięku w 1,6 s łącznie z ładowaniem. Głosy z tego samego
języka (`af_`/`am_`) mieszają się w jednym potoku `lang_code='a'`; dla `bf_`/`bm_` utwórz drugi potok
`KPipeline(lang_code='b', …)`. Pauzy między kwestiami 0,25–0,5 s brzmią naturalnie; na nakładanie się
głosów (przerywanie) — miks z przesunięciem w `sox -m` albo `ffmpeg amix`.

### Przepis 13. Planowanie długości nagrania

Zmierzone tempo: ok. **2,4–2,7 słowa na sekundę** przy `-s 1.0` (dialog 2,39; narracja 2,7), czyli
ok. 145–160 słów na minutę — typowe tempo lektora reklamowego. Szacunek przed syntezą:
`czas[s] ≈ liczba_słów / 2,5 + 0,4 × liczba_akapitów`. Spot 30 s mieści ok. 70–75 słów; 15 s — ok. 35.
Jeśli tekst jest za długi, skróć go (lepsza zrozumiałość) zamiast przyspieszać powyżej `-s 1.15`.

### Przepis 14. Pisanie tekstu pod lektora — dobre praktyki

- Zdania krótkie (do 20 słów), jedno przesłanie na zdanie; ważna informacja na końcu zdania.
- Liczby, daty, ceny, skróty i adresy zapisuj tak, jak mają zabrzmieć: „nineteen ninety-nine”,
  „twenty percent off”, „www dot danaco dot com”.
- Interpunkcja steruje pauzami: przecinek — krótka, kropka — dłuższa, pusty wiersz (z `split_pattern`)
  — pauza akapitowa, którą ustawiasz sam (przepis 4). Wielokropek daje zawieszenie głosu.
- Wykrzyknik podnosi energię, ale nadużyty brzmi sztucznie — jeden na komunikat.
- Unikaj nawiasów, ukośników i list wypunktowanych — model przeczyta je dosłownie lub pominie.
- Nazwy marek i produktów sprawdź w fonemach (przepis 7) i zapisz poprawki w słowniku projektu
  (plik z parami `słowo → [słowo](/IPA/)`), żeby kolejne nagrania brzmiały tak samo.
- Wersja językowa to nie tłumaczenie słowo w słowo: tekst angielski jest zwykle o 10–20% krótszy od
  polskiego — przelicz długość (przepis 13) przed nagraniem pod gotowy film.

### Przepis 15. Przegląd wymowy całego skryptu bez syntezy

`KPipeline(..., model=False)` ładuje tylko fonemizację (bez modelu dźwięku) — w ułamku sekundy
dostajesz słowo po słowie, jak zostanie przeczytane:

```python
from kokoro import KPipeline
p = KPipeline(lang_code='a', repo_id='hexgrad/Kokoro-82M', model=False)
for r in p(open('skrypt.txt').read(), voice=None):
    for t in r.tokens:
        print(t.text, '->', t.phonemes)
```

Sprawdzone na zdaniu z pułapkami: `Kubernetes -> kˌubəɹnˈɛTiz` (dobrze), `PostgreSQL -> pˈOstɡəɹɹ ˌɛskjˌuˈɛl`
(„postgre-es-kju-el” — firmowo czyta się „post-gres-kju-el”, warto poprawić), `SKU -> ˌɛskˌAjˈu`
(literowanie), `X9-42 -> ˈɛks nˈIn fˈɔɹTi tˈu` („ex nine forty two” — może miało być „nine dash
forty-two”), `Szczebrzeszyn -> ʃˈɛbəzˌɛszɪn` (polskie nazwy zniekształcone — zapisz fonemy ręcznie albo
użyj nazwy w brzmieniu angielskim). Taki przegląd rób dla każdego tekstu z nazwami własnymi, kodami
produktów i skrótami, zanim nagrasz całość — poprawki wpisz składnią z przepisu 7.

### Przepis 16. Kilka wersji do wyboru (A/B) w jednym przebiegu

```python
for glos in ('af_heart', 'af_bella', 'am_michael'):
    for v in (0.95, 1.05):
        a = np.concatenate([r.audio.numpy() for r in p(tekst, voice=glos, speed=v)])
        sf.write(f'probka_{glos}_{v}.wav', a, 24000)
```

Sześć próbek tego samego zdania (głos × tempo) zamień na MP3 i daj użytkownikowi do wyboru; nazwa pliku
zawiera parametry, więc wybór da się odtworzyć bez notatek.

## 7. Integracja z innymi programami serwera

- `piper`, `python-lektor-*` — lektor po polsku; `python-lektor-voxcpm` — 30 języków, głos z opisu.
- `ffmpeg`, `sox`, `ffmpeg-normalize` — głośność, formaty, montaż z filmem.
- `whisperx` — kontrola przeczytanego tekstu i znaczniki czasu.
- `rubberband` — dopasowanie długości bez zmiany wysokości.
- `deep-filter` — niepotrzebny (synteza jest czysta); przydaje się dla nagrań ludzkich.
- `audiowaveform` — obraz fali lektora do odtwarzacza na stronie; `audacity` (skill) — przepisy wsadowe obróbki.
- `python-tlumacz`, `argos-translate` — szkic tłumaczenia tekstu na angielski przed nagraniem (zawsze z redakcją człowieka).
- `remotion`, `hyperframes`, `manim` — animacje z lektorem; `napisy-srt` — obróbka napisów.

## 8. Wydajność

- Ładowanie modelu: 0,7 s w API, ok. 3 s w poleceniu (import torch). Synteza: kilka razy szybciej
  niż czas rzeczywisty na CPU.
- Pamięć: ok. 1,3 GB RSS na proces — nie uruchamiaj kilkunastu poleceń `kokoro` równolegle; jeden proces
  API z pętlą jest szybszy i oszczędniejszy.
- Długie teksty (rozdział, artykuł): dziel na akapity (`split_pattern`), zapisuj fragmenty i skleisz
  `ffmpeg -f concat` albo w Pythonie (`np.concatenate`).

## 9. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Polski tekst niezrozumiały | brak języka polskiego w modelu | `piper` / `python-lektor-*` |
| Nazwa firmy czytana dziwnie | domyślna fonemizacja | `[Nazwa](/IPA/)` (przepis 7) |
| Brak pliku wynikowego | nie podano `-o` | `-o plik.wav` |
| `LocalEntryNotFoundError` | brak dowiązań HF albo inny `HF_HOME` | `HF_HOME=/danaco-nexus/danaco-cache/huggingface`, `HF_HUB_OFFLINE=1` |
| Głos w innym języku brzmi „po angielsku” | `-l` niezgodny z głosem | `-l` zgodny z prefiksem głosu (`ff_` → `f`, `pf_` → `p`, `if_` → `i`) |
| Za szybko/za wolno | domyślna prędkość | `-s 0.9` … `1.1`; powyżej 1.15 spada zrozumiałość — skróć tekst |
| Szum „weight_norm is deprecated” w logu | ostrzeżenie torch | ignoruj / filtruj |
| Film i lektor rozjeżdżają się | 24 kHz vs 48 kHz, długość | `-ar 48000`, `-shortest`, przepis 10 |
| Głosy `bf_`/`bm_` brzmią „amerykańsko” | potok `lang_code='a'` | osobny `KPipeline(lang_code='b')` dla głosów brytyjskich |
| Kod produktu czytany jako liczby („ex nine forty two”) | domyślna normalizacja tekstu | zapisz słownie albo fonemami (przepisy 7 i 15) |
| Proces zajmuje 1,3 GB × N | wiele równoległych poleceń `kokoro` | jeden proces API z pętlą (przepis 8) |

## 10. Checklista

- [ ] Język tekstu obsługiwany (nie polski — po polsku piper albo python-lektor-*).
- [ ] Głos wybrany z 2–3 próbek, zapisany w projekcie (lub mieszanka `.pt`).
- [ ] Nazwy własne sprawdzone w `r.phonemes`, poprawione składnią `[…](/…/)`.
- [ ] Głośność −16 LUFS, 48 kHz dla wideo, MP3/Opus do odsłuchu.
- [ ] Transkrypcja kontrolna `whisperx` zgodna ze skryptem.
- [ ] Napisy SRT (jeśli potrzebne) z czasów słów.
- [ ] Długość nagrania przeliczona z liczby słów (ok. 2,5 słowa/s) przed nagraniem pod gotowe ujęcia.
- [ ] Próbki A/B (głos × tempo) zaakceptowane przez użytkownika przed nagraniem całości.

## 11. Ścieżka nauki

Zasada: najpierw przegląd wymowy (przepis 15) i próbki (przepis 16), dopiero potem nagranie całości —
poprawka po fakcie oznacza ponowną syntezę i montaż.

1. Przepisy 1–2 (polecenie, języki) i tabela głosów.
2. Przepis 4 (API) i 8 (wsad) — praca na wielu tekstach.
3. Przepisy 6–7 (napisy, wymowa) — jakość profesjonalna.
4. Przepisy 9–11 — oddanie do publikacji i kontrola.

## 12. Licencja

Kokoro-82M i głosy — Apache-2.0: użycie komercyjne dozwolone, bez wymogu oznaczania. Przy materiałach
publicznych warto zaznaczyć, że głos jest syntetyczny (dobre praktyki, a w reklamie i polityce —
coraz częściej wymóg prawny). Nie podszywaj się głosem pod realne osoby.
