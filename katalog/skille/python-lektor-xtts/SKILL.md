---
name: python-lektor-xtts
description: "Lektor po polsku modelem XTTS-v2 (coqui-tts 0.27.5) na CPU: 24 kHz, gotowe głosy modelu albo klon głosu z próbki 6–10 s, długi tekst składany zdanie po zdaniu w jeden plik z pauzami, powtarzalność przez ziarno. Z lektorów neuronowych na serwerze najlżejszy (4,3 GB pamięci) i najszybszy (17,8 s mowy w 86 s na 16 wątkach, czyli około 5 razy dłużej niż trwa nagranie) z najwyższą oceną jakości produkcji w pomiarze (Audiobox PQ 8,03 wobec 7,62 VoxCPM i 7,98 Chatterbox). Używaj, gdy lektor ma mówić po polsku głosem sklonowanym z próbki albo głosem z modelu, bez GPU i bez wysyłania tekstu poza serwer; głos z opisu słownego bez próbki i 48 kHz daje python-lektor-voxcpm, ekspresję ze znakiem wodnym python-lektor-chatterbox."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: polecenie python-lektor-xtts, CPU, ok. 4,5 GB RAM na proces; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1281
  program: python-lektor-xtts
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "XTTS-v2, coqui-tts 0.27.5"
---

# python-lektor-xtts

Środowisko Pythona z modelem XTTS-v2 (autoregresyjny GPT na kodach dźwięku i dekoder HiFi-GAN). Skrypt `scripts/lektor_xtts.py` dzieli tekst na zdania, każde syntetyzuje
osobno z tym samym głosem i ziarnem, wstawia pauzy (dwa razy dłuższe po akapicie) i zapisuje jeden plik WAV 24 kHz mono. Głos osoby trzeciej klonujesz wyłącznie za jej zgodą.

## Na tym serwerze

| Element | Wartość (zmierzone 10.10.2026, 16 wątków, serwer obciążony) |
|---|---|
| polecenie | `python-lektor-xtts` → `/danaco-nexus/danaco-programs/dzwiek/lektor/xtts/srodowisko/bin/python` |
| model | `/danaco-nexus/danaco-programs/modele/lektor/xtts-v2` (`model.pth` 1,9 GB, `dvae.pth`, `speakers_xtts.pth`, `config.json`, `vocab.json`) |
| wynik | WAV 24 000 Hz mono |
| pamięć | 4,3 GB szczytu |
| czas | wczytanie modelu 13 s; 17,8 s mowy w 86 s razem z wczytaniem (głos z modelu), 21,3 s mowy w 110 s (klon z próbki) |
| gotowe głosy | 58 w `speakers_xtts.pth`, domyślny `Claribel Dervla` |

## Kiedy co innego

| Zadanie | Program |
|---|---|
| nowy głos z opisu słownego bez próbki, 48 kHz | `python-lektor-voxcpm` |
| lektor z ekspresją i znakiem wodnym | `python-lektor-chatterbox` |
| szybki szkic, setki komunikatów | `python-lektor-lekkie`, `piper` |
| zmiana barwy gotowego nagrania | `python-lektor-openvoice` |
| ocena jakości i treści nagrania | `audiobox-aesthetics`, `whisperx` |

## Wywołanie

```bash
python-lektor-xtts SCIEZKA/scripts/lektor_xtts.py TEKST.txt WYNIK.wav [--glos NAZWA | --probka PROBKA.wav] [--jezyk pl] [--temperatura 0.65] [--ziarno 7] [--pauza 0.35] [--watki 8]
```

| Opcja | Znaczenie | Domyślnie |
|---|---|---|
| `--glos` | nazwa głosu z modelu | `Claribel Dervla` |
| `--probka` | klon z nagrania 6–10 s (czysta mowa jednej osoby, bez muzyki); zastępuje `--glos` | brak |
| `--jezyk` | kod języka (`pl`, `en`, `de` i inne obsługiwane przez XTTS) | `pl` |
| `--temperatura` | losowość prozodii; niżej = równiej, wyżej = żywiej | 0,65 |
| `--ziarno` | ziarno startowe; numer zdania jest do niego dodawany | 7 |
| `--pauza` | pauza między zdaniami w sekundach | 0,35 |
| `--watki` | wątki CPU | 8 |

Postęp i czas piszesz na stderr; skrypt nie tworzy mapy segmentów.

## Zasady i pułapki

1. **Zdania do 200 znaków.** Dłuższe skrypt tnie po przecinkach i średnikach; bardzo długie zdania bez interpunkcji skracaj ręcznie.
2. **Pojedyncze słowa bywają przekręcone lub opuszczone.** W pomiarze rozpoznanie wykazało opuszczone „W” i „tylko” (odsetek błędnych słów 0,059 na 34 słowach, tyle samo co VoxCPM i Chatterbox); do materiału oddawanego odsłuchaj albo sprawdź `whisperx`.
3. **Próbka decyduje o jakości klonu.** Szum i pogłos w próbce przenoszą się do wyniku; w pomiarze klon z próbki o PQ 7,24 dał nagranie o PQ 7,77. Próbkę odszum `deep-filter`.
4. **24 kHz** to mniej pasma niż 48 kHz z VoxCPM; do wideo w wysokiej jakości dźwięku wybierz VoxCPM.
5. **Jedno wywołanie = jedno wczytanie modelu** (13 s), więc cały rozdział książki podawaj jednym plikiem tekstowym, nie zdanie po zdaniu osobnymi wywołaniami.
6. Zmienne `HF_HUB_OFFLINE` i `TRANSFORMERS_OFFLINE` są ustawione globalnie; model czytany jest z dysku, sieć nie jest potrzebna.

## Przepisy

### Środowisko i pliki modelu

```bash przepis
python-lektor-xtts -c 'import TTS; print("coqui-tts", TTS.__version__)' 2>/dev/null
for f in model.pth dvae.pth speakers_xtts.pth config.json vocab.json; do test -s "/danaco-nexus/danaco-programs/modele/lektor/xtts-v2/$f" || echo "brak $f"; done; echo pliki-sprawdzone
# oczekiwane: coqui-tts 0.27
# oczekiwane: pliki-sprawdzone
```

### Lektor głosem z modelu

```bash przepis
printf 'Dzień dobry, witamy w naszym sklepie.\n' > tekst.txt
nice -n 10 python-lektor-xtts $SKILL_DIR/scripts/lektor_xtts.py tekst.txt lektor.wav --watki 8 2> log.txt
tail -1 log.txt
python-lektor-xtts -c 'import soundfile as sf; i = sf.info("lektor.wav"); print("probkowanie", i.samplerate, "kanaly", i.channels, "dluzsze-niz-1s", i.duration > 1)'
# limit: 900
# oczekiwane: zapisano lektor.wav
# oczekiwane: probkowanie 24000 kanaly 1 dluzsze-niz-1s True
```

### Klon głosu z próbki

Próbką jest tu głos syntezatora `espeak-ng`; w praktyce `--probka` wskazuje nagranie prawdziwego głosu.

```bash przepis
espeak-ng -v pl -s 140 -w probka.wav 'Dzień dobry, witamy w naszym sklepie ogrodniczym. W tym tygodniu mamy duże zniżki.'
printf 'Zapraszamy codziennie rano.\n' > tekst.txt
nice -n 10 python-lektor-xtts $SKILL_DIR/scripts/lektor_xtts.py tekst.txt klon.wav --probka probka.wav --watki 8 2> log.txt
tail -1 log.txt
# limit: 900
# oczekiwane: zapisano klon.wav
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/lektor_xtts.py` | wywołanie lektora (tekst na zdania, głos z modelu albo klon, pauzy, ziarno) |
| `references/porownanie-lektorow.md` | gdy wybierasz między XTTS, VoxCPM i Chatterbox: czas, pamięć, ocena Audiobox, błędy słów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lektor-xtts` · danaco-id-1281 · plik `SKILL.md`
