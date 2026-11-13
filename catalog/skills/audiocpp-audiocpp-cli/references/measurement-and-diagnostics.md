---
skill: audiocpp-audiocpp-cli
danaco-id: danaco-id-0484
program: audiocpp-audiocpp_cli
plik: references/measurement-and-diagnostics.md
temat: "Pomiar wydajności audiocpp-model_perf, odczyt metryk RTF, przypadki pomiarowe, planowanie zasobów CPU i pamięci, diagnostyka wiszących zadań"
---

# Pomiar wydajności, metryki i diagnostyka

## Kiedy czytać ten plik

Czytaj go, gdy mierzysz wydajność modelu narzędziem `audiocpp-model_perf`, gdy czytasz metryki `--metrics`, gdy planujesz zasoby CPU i pamięci przed długim
zadaniem albo gdy zadanie wisi lub kończy się błędem uprawnień. Generowanie muzyki opisuje `references/minimax-music3-music.md`.

## Odczyt metryk

Opcja `--metrics` wypisuje po zakończeniu czas ładowania, czas generowania, długość dźwięku i RTF (czas obliczeń podzielony przez długość nagrania).

| Wskaźnik | Znaczenie |
|---|---|
| `metrics.wall_ms` | czas ścienny w milisekundach |
| `metrics.audio_duration_ms` | długość wygenerowanego dźwięku w milisekundach |
| `metrics.rtf` | czas obliczeń podzielony przez długość dźwięku |
| `metrics.x_realtime` | odwrotność RTF |
| `metrics.sample_rate`, `metrics.channels` | parametry wyniku |

RTF 20 oznacza 20 s liczenia na sekundę dźwięku, więc 30-sekundowy podkład to wtedy 10 minut. RTF poniżej 1 oznacza szybciej niż czas rzeczywisty. Pomiar
MiniMax Music 3 na tym serwerze dał RTF 32,8.

## Narzędzie audiocpp-model_perf

Narzędzie deweloperskie z tego samego pakietu uruchamia przypadki z `tests/perf/model_perf_cases.json` i dla każdego mierzy przebieg zimny i ciepły. Plik
zawiera 21 przypadków: ace_step, qwen3_tts, chatterbox, miocodec, miotts, voxcpm2, seed_vc, vevo2, kokoro_tts, omnivoice, pocket_tts, moss_tts_nano, qwen3_asr,
parakeet_tdt, qwen3_forced_aligner, citrinet_asr, silero_vad, marblenet_vad, sortformer_diar, htdemucs i mel_band_roformer.

```bash
cd /danaco-nexus/danaco-programs/audio/audio-cpp/src
audiocpp-model_perf --backend cpu --threads 8 --id PRZYPADEK --summary-out "$TMPDIR/perf/summary.json"
```

Ścieżki przypadków są względne, więc polecenie uruchamiaj z katalogu źródeł. Wiersze wyniku mają postać `<id> cold_avg_ms=... cold_rtf=... warm_avg_ms=... warm_rtf=...`,
a na końcu `summary_json=<ścieżka>`.

| Opcja | Działanie |
|---|---|
| `--backend` | backend; domyślnie cuda, na tym serwerze zawsze `cpu` |
| `--threads N` | liczba wątków |
| `--device N` | numer urządzenia |
| `--id PRZYPADEK` | wybór przypadku |
| `--perf-cases PLIK` | własny plik przypadków wydajnościowych |
| `--request-cases PLIK` | własny plik przypadków żądań |
| `--summary-out PLIK` | plik podsumowania w formacie JSON |

Bez `--summary-out` narzędzie pisze do `build/logs/perf` w katalogu programu, który jest tylko do odczytu, więc kończy się `Permission denied`. Zawsze podawaj
`--summary-out "$TMPDIR/perf/summary.json"`; katalog zostanie utworzony.

### Test startu bez pomiaru

Identyfikator przypadku, który nie istnieje, nie uruchamia żadnego modelu i zapisuje podsumowanie z pustą listą przypadków:

```bash
audiocpp-model_perf --backend cpu --id brak-przypadku --summary-out "$TMPDIR/perf/summary.json"
```

Zawartość podsumowania: `{"backend":"cpu","device":0,"threads":1,"cases":[]}`. Przypadki z istniejącymi identyfikatorami wymagają wag swojej rodziny; na tym serwerze
ich nie ma, więc pełny pomiar zakończy się błędami ładowania.

## Planowanie zasobów

1. `uptime` pokazuje obciążenie; przy wartości powyżej 20 odłóż zadanie albo zmniejsz liczbę wątków.
2. `free -g` pokazuje wolną pamięć; pakiet MiniMax Music 3 to około 9 GB wag, a szczyt pamięci w pomiarze wyniósł 8,76 GB.
3. `nproc` podaje liczbę wątków (na serwerze 32); nie zajmuj wszystkich.
4. `ps -eo pid,ni,pcpu,rss,etime,cmd --sort=-pcpu | head -5` pokazuje, kto teraz liczy.

Powyżej liczby wolnych rdzeni zysk z kolejnych wątków spada; przy obciążonym serwerze używaj 8–12 wątków.

## Diagnostyka

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| proces wisi godzinami | duży model na CPU | krótszy fragment, `timeout`, tło, mniej kroków |
| `Permission denied` na `build/logs/perf` | domyślny katalog wyniku | `--summary-out` w `$TMPDIR` |
| zadanie zabija się z braku pamięci | zbyt mało wolnej pamięci | sprawdź `free -g`, odłóż zadanie |
| bardzo wolny start | pierwsze czytanie wag z dysku | kolejne uruchomienia są szybsze dzięki pamięci podręcznej |
| błąd ładowania przypadku pomiarowego | brak wag rodziny | pomiar tylko dla rodzin z wagami na dysku |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `audiocpp-audiocpp-cli` · danaco-id-0484 · plik `references/measurement-and-diagnostics.md`
