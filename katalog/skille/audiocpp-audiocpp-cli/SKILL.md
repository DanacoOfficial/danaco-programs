---
name: audiocpp-audiocpp-cli
description: "audiocpp-audiocpp_cli: polecenie silnika audio.cpp (ggml, wagi GGUF, tylko CPU) do zadań dźwiękowych wybieranych opcją task: generowanie muzyki z opisu i tekstu (gen, model MiniMax Music 3), rozpoznawanie mowy (asr), wykrywanie mowy (vad), diaryzacja, separacja ścieżek, synteza i klonowanie głosu, konwersja głosu, MIDI, a także opis pakietu bez uruchamiania modelu (inspect) i pomiar wydajności (audiocpp-model_perf). Użyj, gdy pada: wygeneruj muzykę z opisu na CPU modelem MiniMax Music 3, opisz pakiet wag audio.cpp, zmierz RTF modelu dźwięku. Zawsze z backend cpu. Szybsza muzyka z polskim tekstem to acestep-cpp, lektor to lektor-audio8, transkrypcja to whisperx, separacja to demucs, a serwer HTTP i konwersja wag mają osobne skille."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program audio.cpp: licencja projektu w src/LICENSE (zgodna z MIT); wagi każdego modelu mają własną licencję (docs/model_licenses.md)"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dzwiek, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0484
  program: audiocpp-audiocpp_cli
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "dev"
---

# audiocpp-audiocpp_cli

Skill opisuje polecenie `audiocpp-audiocpp_cli`, czyli wiersz poleceń silnika audio.cpp: jeden program do wielu zadań dźwiękowych na modelach zapisanych w GGUF.
Na serwerze danaco-nexus program działa wyłącznie na CPU. Serwer HTTP tego samego silnika opisuje skill `audiocpp-audiocpp-server`, a konwerter i inspektor wag
skill `audiocpp-audiocpp-gguf`.

## Do czego służy

audio.cpp to silnik w C++ na bibliotece ggml (tej samej co llama.cpp), który uruchamia modele dźwięku w GGUF: ponad 70 rodzin, których specyfikacje leżą w
`src/model_specs/*.json`, a opisy w `src/docs/models/`. Polecenie `audiocpp-audiocpp_cli` ma jeden wspólny interfejs dla wszystkich zadań, wybieranych opcją `--task`.

Zastosowania na tym serwerze:

- muzyka z opisu i tekstu modelem MiniMax Music 3 (`--task gen --family minimax_music3`), gdy potrzebna jest właśnie jego barwa,
- opis pakietu wag bez uruchamiania modelu (`--inspect`), który pokazuje komponenty, pliki i kwantyzację,
- rozpoznawanie mowy, wykrywanie mowy, diaryzacja, separacja, synteza i konwersja głosu, MIDI, gdy na dysku pojawią się wagi odpowiedniej rodziny,
- pomiar wydajności modeli narzędziem `audiocpp-model_perf` z tego samego pakietu,
- porównanie modeli mowy w jednym narzędziu.

Na dysku są dziś wagi MiniMax Music 3 (`gen`) oraz trzy pakiety lektora z nakładkami `lektor-audio8`, `lektor-moss-nano`, `lektor-omnivoice` (skill `lektor-audiocpp`).
Inne zadania (asr, sep, vad) wymagają wag, których na serwerze nie ma.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Dlaczego |
|---|---|---|
| muzyka z opisu modelem MiniMax Music 3 | `audiocpp-audiocpp_cli` | jedyny sposób uruchomienia tego modelu |
| piosenka z tekstem po polsku, szybko | `acestep-cpp` | sprawdzona, szybsza na CPU, wagi na dysku |
| lektor, czytanie tekstu | `lektor-audio8`, `lektor-moss-nano`, `lektor-omnivoice`, `piper` | gotowe głosy |
| transkrypcja mowy | `whisperx` | model na dysku, znaczniki czasu słów |
| rozdzielenie wokalu i podkładu | `demucs`, `audio-separator` | gotowe modele |
| konwersja głosu | `python-glos-konwersja` | seed-vc |
| odszumianie mowy | `deep-filter` | zadanie bez modelu GGUF |
| serwer HTTP modeli dźwięku | `audiocpp-audiocpp_server` | trzyma modele w pamięci |
| podgląd lub kwantyzacja GGUF | `audiocpp-audiocpp_gguf` | inspektor i konwerter wag |
| modele językowe GGUF | narzędzia llama.cpp | audio.cpp dotyczy dźwięku |

Zasada rozstrzygania: `audiocpp-audiocpp_cli` wybieraj, gdy zadanie wymaga modelu, którego nie obsługuje inny program na serwerze, albo gdy potrzebny jest
opis pakietu lub pomiar. Do zwykłej muzyki z polskim tekstem, lektora i transkrypcji istnieją szybsze, sprawdzone programy.

### Czego program nie robi na tym serwerze

- Nie korzysta z GPU: kompilacja ma tylko backend CPU, a domyślnym backendem jest CUDA, więc `--backend cpu` jest obowiązkowe.
- Nie ma wag innych rodzin niż MiniMax Music 3 i pakiety lektora; zadania asr, sep, vad kończą się błędem ładowania.
- Nie generuje muzyki w czasie zbliżonym do rzeczywistego: pomiar to RTF około 33.
- Nie pobiera modeli: bez menedżera modeli w kompilacji wagi trzeba dostarczyć.

## Instalacja i ścieżki na serwerze

| Co | Gdzie |
|---|---|
| Polecenia pakietu | `/danaco/programy/bin/audiocpp-audiocpp_cli`, `audiocpp-audiocpp_server`, `audiocpp-audiocpp_gguf`, `audiocpp-model_perf` (binaria, nie czytaj ich `cat`) |
| Źródła i dokumentacja | `/danaco/programy/dzwiek/audio-cpp/src` (`docs/usage.md`, `docs/music_generation.md`, `docs/asr.md`, `docs/tts.md`, `docs/gguf.md`, `docs/models/<rodzina>.md`) |
| Specyfikacje rodzin | `/danaco/programy/dzwiek/audio-cpp/src/model_specs/<rodzina>.json` |
| Przypadki pomiarowe | `/danaco/programy/dzwiek/audio-cpp/src/tests/perf/model_perf_cases.json` (21 przypadków) |
| Pakiet MiniMax Music 3 | `/danaco/programy/modele/muzyka/minimax-music3-gguf/` |
| Licencje modeli | `src/docs/model_licenses.md` |

Zawartość pakietu MiniMax Music 3: `language_model_q4_k.gguf` (7,2 GB), `transformer_q4_k.gguf` (1,4 GB), `rvq_depth_decoder_q4_k.gguf` (406 MB), `vocoder.gguf` (217 MB),
`condition_encoder.gguf` (101 MB), `config.json` oraz katalog `tokenizer/`.

Katalog programu i modeli jest tylko do odczytu. Wyniki zapisuj w katalogu projektu albo w `$TMPDIR`.

## Zasady uruchamiania

1. **Zawsze `--backend cpu`.** Program domyślnie zakłada CUDA i kończy się błędem inicjalizacji.
2. **Najpierw `--inspect`.** Opis pakietu trwa ułamek sekundy i zapobiega zajęciu CPU na kilkanaście minut ze złym pakietem.
3. **Długie zadania w tle.** `nohup`, `nice -n 10`, `timeout`, dziennik do pliku; skrypt `scripts/generuj-muzyke-w-tle.sh` robi to jednym poleceniem.
4. **Krótka próba przed docelową długością.** Zacznij od `duration_sec=5`.
5. **Tekst piosenki jest obowiązkowy.** Podkład bez śpiewu to `--lyrics '[Instrumental]'`.
6. **Pliki q4_k podawaj jawnie.** Domyślny zestaw szuka plików q4_0, których na dysku nie ma.
7. **Zapisuj parametry wraz z wynikiem.** Opis, tekst, `--seed`, długość, kwantyzacja; ten sam seed daje powtarzalny wynik.
8. **Sprawdź obciążenie przed startem.** Nie uruchamiaj dużego modelu równolegle z innym.
9. **Licencja wag przed użyciem komercyjnym.** `docs/model_licenses.md`.
10. **Nie wystawiaj niczego na zewnątrz.** Program jest lokalny; usługi sieciowe tego silnika opisuje skill serwera.

## Zadania i opcje

| Zadanie `--task` | Znaczenie |
|---|---|
| `vad` | wykrywanie mowy |
| `asr` | rozpoznawanie mowy |
| `diar` | diaryzacja: kto mówi kiedy |
| `sep` | separacja ścieżek |
| `gen` | muzyka lub dźwięk z opisu |
| `tts` | synteza mowy |
| `clon` | klonowanie głosu |
| `vc` | konwersja głosu |
| `s2s` | mowa na mowę |
| `align` | wyrównanie tekstu z mową |
| `vdes` | opis głosu |
| `spk` | rozpoznanie mówcy |
| `svc` | konwersja głosu śpiewu |
| `midi` | zadania MIDI |

Każde zadanie wymaga `--family <rodzina>` i `--model <katalog>`.

| Opcja | Działanie |
|---|---|
| `--backend cpu` | backend obliczeń |
| `--threads N` | liczba wątków |
| `--seed N` | ziarno losowania |
| `--max-tokens N` | limit tokenów |
| `--temperature`, `--top-k`, `--top-p` | próbkowanie |
| `--num-inference-steps N` | liczba kroków modelu dyfuzyjnego |
| `--guidance-scale X` | siła prowadzenia |
| `--out PLIK` | plik wynikowy |
| `--out-format` | `pcm16`, `pcm24` lub `float32` |
| `--metrics` | czas, długość dźwięku, RTF |
| `--inspect` | opis pakietu bez uruchamiania |
| `--request-option klucz=wartość` | opcja żądania, na przykład `duration_sec=5` |
| `--session-option rodzina.klucz=wartość` | opcja sesji modelu |
| `--model-spec-override` | plik lub katalog specyfikacji rodziny |
| `--version` | wersja programu |
| `--list-devices` | lista urządzeń |

Opcji spoza tabeli nie dopisuj z pamięci: sprawdź `--help`. Szczegóły zadań, opcji sesji i żądań: `references/zadania-i-opcje.md`.

## Przepisy

Przepisy uruchamiane nie ładują modeli i trwają ułamki sekundy. Przepisy bez uruchomienia opisują zadania na CPU, które trwają minuty.

### Przepis 1: tryb sprzętowy programu

```bash przepis
audiocpp-audiocpp_cli --version 2>&1 | grep -o 'CPU' | sort -u
# oczekiwane: CPU
```

### Przepis 2: lista urządzeń

```bash przepis
audiocpp-audiocpp_cli --list-devices 2>&1 | grep -o 'CPU:0' | sort -u
# oczekiwane: CPU:0
```

### Przepis 3: pomoc zawiera opcję zadania

```bash przepis
audiocpp-audiocpp_cli --help 2>&1 | grep -o -e '--task' | sort -u
# oczekiwane: --task
```

### Przepis 4: pomoc zawiera opcję inspekcji

```bash przepis
audiocpp-audiocpp_cli --help 2>&1 | grep -o -e '--inspect' | sort -u
# oczekiwane: --inspect
```

### Przepis 5: opis pakietu MiniMax Music 3 bez uruchamiania modelu

```bash przepis
M=/danaco/programy/modele/muzyka/minimax-music3-gguf
audiocpp-audiocpp_cli --task gen --family minimax_music3 --model "$M" --backend cpu --inspect > /dev/null 2>&1
echo "kod=$?"
# oczekiwane: kod=0
```

### Przepis 6: model nieistniejącej rodziny kończy się błędem

```bash przepis
audiocpp-audiocpp_cli --task gen --family nie_ma_takiej_rodziny --model /danaco/cache/brak --backend cpu --inspect > /dev/null 2>&1
echo "kod=$?"
# oczekiwane: kod=1
```

### Przepis 7: pomiar wydajności bez przypadku

Brak przypadku o podanym identyfikatorze zapisuje pusty zestaw wyników.

```bash przepis
cd /danaco/programy/dzwiek/audio-cpp/src
audiocpp-model_perf --backend cpu --id brak-przypadku --summary-out "$TMPDIR/perf/summary.json" > /dev/null 2>&1
grep -o '"cases":\[\]' "$TMPDIR/perf/summary.json"
# oczekiwane: "cases":[]
```

### Przepis 8: muzyka z opisu w tle

Trwa kilkanaście minut na CPU, więc nie jest uruchamiany w teście.

```bash przepis-bez-uruchomienia
# powód: generowanie 5 s muzyki zajmuje około 164 s CPU i do 9 GB pamięci; nie uruchamiaj w ramach testu paczki
M=/danaco/programy/modele/muzyka/minimax-music3-gguf
nohup nice -n 10 timeout 3600 audiocpp-audiocpp_cli --task gen --family minimax_music3 --model $M \
  --backend cpu --threads 12 \
  --text 'spokojny fortepian, wolne tempo' --lyrics '[Instrumental]' \
  --request-option duration_sec=5 --seed 7 \
  --session-option minimax_music3.language_model_gguf=language_model_q4_k.gguf \
  --session-option minimax_music3.rvq_depth_decoder_gguf=rvq_depth_decoder_q4_k.gguf \
  --session-option minimax_music3.flow_transformer_gguf=transformer_q4_k.gguf \
  --metrics --out muzyka.wav > gen.log 2>&1 &
```

### Przepis 9: ta sama muzyka skryptem z paczki

```bash przepis-bez-uruchomienia
# powód: uruchamia generowanie muzyki na CPU, które trwa minuty
sh "$SKILL_DIR/scripts/generuj-muzyke-w-tle.sh" 'spokojny fortepian, wolne tempo' 5 7 muzyka.wav
```

### Przepis 10: kontrola wyniku

```bash przepis-bez-uruchomienia
# powód: wymaga pliku muzyka.wav z poprzedniego przepisu
sox --i muzyka.wav
ffmpeg -hide_banner -i muzyka.wav -af volumedetect -f null - 2>&1 | grep -E 'mean_volume|max_volume'
```

## Scenariusze zleceń

### A. Krótka próba muzyki

1. Sprawdź obciążenie (`uptime`) i wolną pamięć (`free -g`).
2. Opisz pakiet (`--inspect`), aby potwierdzić komplet wag.
3. Uruchom skrypt `scripts/generuj-muzyke-w-tle.sh` z opisem, 5 s i ziarnem.
4. Odczytaj `--metrics` z dziennika i sprawdź plik (`sox --i`, `volumedetect`).
5. Dopiero potem planuj dłuższy utwór, mnożąc RTF z próby przez długość docelową.

### B. Utwór o docelowej długości

1. Wykonaj scenariusz A i zanotuj RTF.
2. Oszacuj czas: długość razy RTF, plus ładowanie wag.
3. Uruchom w tle z limitem czasu zwiększonym odpowiednio.
4. Po zakończeniu przytnij ciszę, znormalizuj głośność do -14 LUFS i zapisz parametry obok pliku.

### C. Opis nieznanego pakietu wag

1. Ustal rodzinę z dokumentacji (`docs/models/<rodzina>.md`).
2. Uruchom `--inspect` z tą rodziną; brak specyfikacji w GGUF naprawia `--model-spec-override`.
3. Zanotuj komponenty, pliki i kwantyzację.
4. Do głębszego podglądu pliku użyj `audiocpp-audiocpp_gguf --inspect`.

### D. Pomiar wydajności modelu

1. Przejdź do katalogu źródeł, bo ścieżki przypadków są względne.
2. Uruchom `audiocpp-model_perf` z `--summary-out` w `$TMPDIR`.
3. Odczytaj wiersze z RTF zimnym i ciepłym; RTF poniżej 1 oznacza szybciej niż czas rzeczywisty.

## Najczęstsze pułapki

1. **Brak `--backend cpu`.** Błąd inicjalizacji CUDA lub brak urządzenia.
2. **Domyślne pliki q4_0.** Komunikat `language_model_gguf file does not exist`; podaj trzy opcje sesji z plikami q4_k.
3. **Brak tekstu piosenki.** Komunikat `requires lyrics`.
4. **Wielogodzinne wiszenie.** Duży model na CPU; krótszy fragment, `timeout`, tło.
5. **Pomiar bez `--summary-out`.** Zapis do katalogu programu kończy się `Permission denied`.
6. **Równoległe duże modele.** Oba zwalniają więcej niż dwukrotnie i mogą wyczerpać pamięć.
7. **Niezapisane parametry.** Wynik bez opisu, seedu i długości jest nieodtwarzalny.
8. **Polski tekst piosenki.** Model śpiewa go słabo; użyj `acestep-cpp`.
9. **Pakiet MiniMax Music 3 w serwerze.** Serwer nie przyjmuje pakietu z wieloma plikami wag; generuj przez to polecenie.
10. **Przesterowanie wyniku.** `max_volume: 0.0 dB` oznacza konieczność normalizacji z limitem szczytu.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| błąd inicjalizacji CUDA | domyślny backend | `--backend cpu` |
| `language_model_gguf file does not exist … q4_0.gguf` | pakiet ma pliki q4_k | trzy opcje `--session-option` z przepisu 8 |
| `requires lyrics` | brak tekstu | `--lyrics '[Instrumental]'` |
| `model spec not found for family` | GGUF bez wbudowanej specyfikacji | `--model-spec-override` z plikiem rodziny |
| `missing model package file 'dit_base_config'` | wagi w innym układzie niż pakiet audio.cpp | program dedykowany, na przykład `acestep-cpp` |
| `Permission denied` na `build/logs/perf` | domyślny katalog wyniku pomiaru | `--summary-out "$TMPDIR/perf/summary.json"` |
| ostrzeżenie `ignored option` przy `--inspect` | `--inspect` ignoruje backend | to nie błąd |
| wynik bardzo cichy | model zwraca niski poziom | normalizacja `loudnorm` |
| wynik bez śpiewu zamówionego tekstu | słabe trzymanie tekstu | zmień seed, skróć tekst albo `acestep-cpp` |

## Weryfikacja wyniku

1. `--inspect` kończy się kodem 0 i pokazuje komplet komponentów pakietu.
2. Plik wynikowy istnieje i ma oczekiwane parametry (`sox --i`: częstotliwość, kanały, długość zgodna z `duration_sec`).
3. Głośność bez przesterowania (`volumedetect`, szczyt poniżej 0 dB).
4. Brak długich dziur ciszy (`silencedetect`).
5. Odsłuch wersji MP3 przez człowieka.
6. W raporcie: opis, tekst, seed, długość, kwantyzacja, RTF i szczyt pamięci.

## Łączenie z innymi programami

1. `acestep-cpp` zastępuje to polecenie przy muzyce z polskim tekstem.
2. `sox` i `ffmpeg` obrabiają wynik: przycięcie ciszy, fade, normalizacja do -14 LUFS, konwersja do MP3 lub Opus.
3. `audiowaveform` tworzy obraz przebiegu.
4. `demucs` rozdziela utwór na wokal i podkład.
5. `whisperx` sprawdza, czy wygenerowany śpiew zawiera zamówiony tekst.
6. `audiocpp-audiocpp_gguf` opisuje pliki GGUF i konwertuje wagi.
7. `audiocpp-audiocpp_server` udostępnia modele przez HTTP.

## Listy kontrolne

### Przed uruchomieniem

- [ ] `--backend cpu` w poleceniu.
- [ ] Obciążenie serwera i wolna pamięć sprawdzone.
- [ ] `--inspect` potwierdził komplet wag.
- [ ] Limit czasu i niski priorytet ustawione.

### Po zakończeniu

- [ ] Wynik w katalogu projektu lub `$TMPDIR`.
- [ ] Parametry zapisane obok pliku.
- [ ] Wynik sprawdzony narzędziami i odsłuchem.
- [ ] Licencja modelu sprawdzona przed użyciem komercyjnym.

## Wzór raportu

| Pole | Treść |
|---|---|
| Zadanie | `--task` i rodzina |
| Model | katalog pakietu, kwantyzacja |
| Parametry | opis, tekst, seed, długość, wątki |
| Metryki | czas ścienny, długość dźwięku, RTF, szczyt pamięci |
| Wynik | ścieżka pliku i jego parametry |
| Uwagi | ograniczenia, licencja wag |

## Rozstrzyganie niejasności w zleceniu

- „Wygeneruj muzykę”: ustal, czy ma być tekst po polsku (wtedy `acestep-cpp`) i czy konieczny jest model MiniMax Music 3.
- „Zrób lektora”: wskaż skill `lektor-audiocpp` lub programy lektora.
- „Przepisz nagranie”: `whisperx`.
- „Rozdziel ścieżki”: `demucs`.
- „Sprawdź model”: `--inspect`, a dla pliku `audiocpp-audiocpp_gguf --inspect`.

## Najczęstsze pytania

**Czy mogę użyć karty graficznej?**
Nie na tym serwerze; kompilacja ma tylko backend CPU.

**Ile trwa pięć sekund muzyki?**
Pomiar: 163,8 s, czyli RTF 32,8; szczyt pamięci 8,76 GB.

**Czy ten sam seed daje ten sam wynik?**
Przy tych samych parametrach tak; zapisuj seed z plikiem.

**Dlaczego `--inspect` ostrzega o ignorowanej opcji?**
Inspekcja nie używa backendu; to nie błąd.

**Czy wygenerowaną muzykę wolno użyć komercyjnie?**
Zależy od licencji modelu; sprawdź `docs/model_licenses.md`.

## Słownik pojęć

- **GGUF:** format pliku wag modelu używany przez ggml.
- **Rodzina modeli:** typ architektury modelu, opisany specyfikacją w `model_specs`.
- **RTF:** czas obliczeń podzielony przez długość nagrania; poniżej 1 oznacza szybciej niż czas rzeczywisty.
- **Kwantyzacja:** zmniejszenie precyzji wag (q8_0, q4_k) dla mniejszego pliku.
- **Opcja sesji:** parametr modelu ładowanego raz na sesję.
- **Opcja żądania:** parametr pojedynczego zadania, na przykład długość.

## Granice zastosowania

Polecenie jest rozsądnym narzędziem do krótkich prób i opisu pakietów na CPU. Do produkcyjnej muzyki na zamówienie, gdy liczy się czas, wybierz `acestep-cpp`.
Model MiniMax Music 3 daje inną barwę, ale generuje wielokrotnie wolniej niż w czasie rzeczywistym, więc plan zlecenia musi uwzględnić czas obliczeń.

## Kolejność działań przy zleceniu

1. Ustal zadanie: muzyka, opis pakietu, pomiar wydajności albo inne zadanie dźwiękowe.
2. Ustal, czy na dysku są wagi potrzebnej rodziny; jeśli nie, zgłoś to zamawiającemu.
3. Sprawdź, czy szybszy program nie załatwi zadania (`acestep-cpp`, `whisperx`, `demucs`, lektor).
4. Sprawdź obciążenie i pamięć serwera.
5. Opisz pakiet przez `--inspect`.
6. Wykonaj krótką próbę w tle i odczytaj metryki.
7. Oszacuj czas zadania docelowego według RTF z próby.
8. Uruchom zadanie docelowe w tle z limitem czasu i dziennikiem.
9. Sprawdź wynik narzędziami i przekaż do odsłuchu.
10. Zapisz parametry i opisz je w raporcie.

## Praca z dziennikiem zadania w tle

Zadanie uruchomione w tle zapisuje komunikaty do pliku `PLIK.log`. Postęp sprawdzasz bez blokowania:

| Potrzeba | Sposób |
|---|---|
| podgląd ostatnich wierszy | `tail -n 20 PLIK.log` |
| sprawdzenie, czy proces żyje | `ps -p PID -o pid,etime,pcpu,rss` |
| odczyt metryk po zakończeniu | wiersze `metrics.*` w dzienniku |
| przerwanie zadania | tylko na polecenie właściciela; zadania z limitem czasu kończą się same |

Zadania w tle nie zatrzymuj z własnej inicjatywy. Limit czasu ustawiony w poleceniu (`timeout`) kończy proces, gdy zadanie przekroczy przewidywany czas; po
takim zakończeniu plik wynikowy może nie istnieć, a w dzienniku brakuje wierszy `metrics.*`.

## Typowe zlecenia i sposób ich wykonania

| Zlecenie | Sposób | Uwaga |
|---|---|---|
| "wygeneruj 10 s podkładu fortepianowego" | scenariusz A, potem B z 10 s | czas około 5–6 minut |
| "sprawdź, czy pakiet wag jest kompletny" | przepis 5 | ułamek sekundy |
| "ile potrwa 30 s muzyki" | próba 5 s, RTF razy 30 | około 16–17 minut |
| "zmierz model X" | scenariusz D | wymaga wag rodziny X |
| "daj utwór z polskim tekstem" | wskaż `acestep-cpp` | ten program śpiewa polski słabo |
| "zamień nagranie na tekst" | wskaż `whisperx` | to polecenie nie ma wag asr |

## Dane wejściowe i prywatność

- Opisy i teksty piosenek przekazane programowi zostają na serwerze: program nie korzysta z sieci i niczego nie wysyła na zewnątrz.
- Dziennik zadania zawiera opis i tekst piosenki; usuń go, gdy tekst jest poufny.
- Wygenerowane pliki i dzienniki trzymaj w katalogu projektu lub w `$TMPDIR`, a nie w katalogu programu.
- Nie umieszczaj w opisie danych osobowych ani cudzych utworów chronionych prawem autorskim.

## Zasady oddawania wyniku

1. Oddaj plik wynikowy wraz z parametrami (opis, tekst, seed, długość, kwantyzacja, liczba wątków).
2. Podaj zmierzone RTF i czas, aby zamawiający mógł zaplanować kolejne zlecenia.
3. Podaj poziom głośności i informację, czy wykonano normalizację.
4. Wskaż licencję modelu i ograniczenia użycia komercyjnego.
5. Zaznacz, że ocena artystyczna należy do człowieka; narzędzia mierzą tylko parametry techniczne.

## Jak program wypada na tle sąsiednich narzędzi

| Cecha | `audiocpp-audiocpp_cli` (MiniMax Music 3) | `acestep-cpp` |
|---|---|---|
| polski tekst piosenki | słabo | lepiej |
| szybkość na CPU | RTF około 33 | szybszy, sprawdzony |
| zakres zadań | wiele zadań dźwiękowych, wagi tylko do muzyki | muzyka |
| wagi na dysku | tak, MiniMax Music 3 | tak, ACE-Step |
| barwa | inna | inna |
| opis pakietu `--inspect` | tak | nie dotyczy |

Wybór zależy od zlecenia: gdy ważna jest szybkość i polski tekst, wybierz `acestep-cpp`; gdy zamawiający chce właśnie brzmienia MiniMax Music 3 albo potrzebny jest
opis pakietu lub pomiar, wybierz to polecenie.

## Granice odpowiedzialności wykonawcy

- Wykonawca odpowiada za parametry techniczne wyniku i za rzetelny raport z pomiarów.
- Wykonawca nie obiecuje jakości artystycznej: to ocena zamawiającego po odsłuchu.
- Wykonawca nie zastępuje licencji: odpowiedzialność za użycie wyniku zgodnie z licencją modelu ponosi zamawiający.
- Wykonawca zgłasza zamawiającemu, że czas obliczeń na CPU jest długi, zanim uruchomi zadanie docelowe.

## Pliki paczki

- `references/zadania-i-opcje.md`: sięgnij po nią, gdy dobierasz zadanie i rodzinę, opcje sesji i żądania albo diagnozujesz błędy specyfikacji i pakietu.
- `references/muzyka-minimax-music3.md`: sięgnij po nią, gdy generujesz muzykę, układasz tekst z sekcjami, planujesz czas według RTF i obrabiasz wynik.
- `references/pomiar-i-diagnostyka.md`: sięgnij po nią, gdy mierzysz wydajność narzędziem `audiocpp-model_perf`, planujesz zasoby serwera lub czytasz metryki.
- `scripts/generuj-muzyke-w-tle.sh`: uruchom go, żeby wystartować generowanie muzyki w tle z niskim priorytetem, limitem czasu i dziennikiem.

## Licencja programu

audio.cpp jest wydawany na licencji projektu (plik `src/LICENSE`, zgodna z MIT), ggml na licencji MIT. Każdy model ma własną licencję w `src/docs/model_licenses.md`;
wygenerowana muzyka podlega warunkom licencji modelu, a część modeli zabrania użycia komercyjnego albo wymaga oznaczenia treści jako wygenerowanej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `audiocpp-audiocpp-cli` · danaco-id-0484 · plik `SKILL.md`
