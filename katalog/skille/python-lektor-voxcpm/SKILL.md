---
name: python-lektor-voxcpm
description: "Lektor 48 kHz w 30 językach z polskim modelem VoxCPM2 (2B) na CPU, w trzech trybach: nowy głos z opisu w nawiasie bez żadnej próbki (Voice Design, np. „(Spokojny męski głos)Dzień dobry.”), klon z próbki z kontrolą stylu i klon z próbki i jej transkrypcji dla najwyższej wierności; powtarzalność przez ziarno, skrypt paczki składa długi tekst zdanie po zdaniu w jeden plik z mapą segmentów. Używaj zawsze, gdy pada: lektor po polsku bez próbki głosu, wymyśl głos lektora do filmu, głos opisany słowami (wiek, płeć, emocja, tempo), klon głosu w 48 kHz, audiobook albo długi tekst jednym głosem. Szybki szkic daje python-lektor-lekkie albo piper, lektor z ekspresją i znakiem wodnym python-lektor-chatterbox, zmianę barwy gotowego nagrania python-glos-konwersja."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (ok. 11 GB RAM na proces); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0526
  program: python-lektor-voxcpm
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "VoxCPM2 (2B)"
---

# python-lektor-voxcpm

Środowisko Pythona z modelem VoxCPM2 (OpenBMB, autoregresja z dyfuzją, wbudowana superrozdzielczość AudioVAE).
Jedyny lektor na serwerze, który tworzy nowy głos z opisu słownego bez próbki; klonuje też głos z próbki
(nawet 16 kHz) i zawsze oddaje 48 kHz. Język rozpoznaje sam z treści. Głos osoby trzeciej klonujesz wyłącznie
za jej zgodą.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-lektor-voxcpm` → `/danaco-nexus/danaco-programs/dzwiek/lektor/voxcpm/srodowisko/bin/python` |
| model | `/danaco-nexus/danaco-programs/modele/lektor/voxcpm2` (`model.safetensors`, `audiovae.pth`, `config.json`, `tokenizer.json`) |
| wynik | WAV 48 000 Hz mono |
| zasoby | ok. 11 GB RSS na proces; CPU, `bfloat16` |
| czas | wolny serwer: model 7–23 s, RTF 2–2,5; obciążenie ok. 70 i 4 wątki: model + 2 zdania (2,9 s audio) w 2 min |

## Kiedy co innego

| Zadanie | Program |
|---|---|
| szybki szkic, setki komunikatów | `python-lektor-lekkie`, `piper` |
| lektor z ekspresją (`exaggeration`) i znakiem wodnym | `python-lektor-chatterbox` |
| lekki lektor z klonem głosu, 1 GB RAM | `lektor-moss-nano`; 44,1 kHz z `--seed` — `lektor-audio8` |
| ponad 600 języków | `lektor-omnivoice` |
| zmiana barwy gotowego nagrania | `python-glos-konwersja` |
| odszumienie próbki przed klonem | `deep-filter` |

## API

```python
from voxcpm import VoxCPM
m = VoxCPM.from_pretrained('/danaco-nexus/danaco-programs/modele/lektor/voxcpm2', load_denoiser=False,
                           local_files_only=True, device='cpu', optimize=False)
wav = m.generate(text='(Starszy mężczyzna, spokojny, ciepły głos)Witamy w serwisie.', cfg_value=2.0, inference_timesteps=10)
# klon: reference_wav_path='probka.wav'; najwierniej: także prompt_wav_path='probka.wav', prompt_text='transkrypcja próbki'
# zapis: soundfile.write('wynik.wav', wav, m.tts_model.sample_rate)  → 48 000 Hz
```

| Parametr | Znaczenie |
|---|---|
| opis w nawiasie na początku `text` | Voice Design: płeć, wiek, barwa, emocja, tempo; z próbką zmienia tylko styl |
| `cfg_value` | trzymanie się opisu i próbki (2,0 sprawdzone) |
| `inference_timesteps` | kroki dyfuzji; 10 to kompromis, 20 nie poprawiło zrozumiałości, a wydłużyło czas o ok. 30% |
| `reference_wav_path` | klon z próbki ze sterowaniem stylu |
| `prompt_wav_path` + `prompt_text` | klon najwyższej wierności (ten sam plik co `reference_wav_path`) |
| `generate_streaming(...)` | fragmenty do odtwarzania na żywo; pierwszy po 0,5 s, całość wolniej |

`local_files_only=True` i ścieżka lokalna, inaczej `from_pretrained` sięga do sieci. `load_denoiser=False`,
bo modelu odszumiacza nie ma na dysku.

## Przepisy

### Środowisko i pliki modelu

```bash przepis
python-lektor-voxcpm -c 'import voxcpm; print("voxcpm-ok")' 2>/dev/null
for f in model.safetensors audiovae.pth config.json; do test -s "/danaco-nexus/danaco-programs/modele/lektor/voxcpm2/$f" || echo "brak $f"; done; echo pliki-sprawdzone
# oczekiwane: voxcpm-ok
# oczekiwane: pliki-sprawdzone
```

### Długi tekst głosem z opisu: jeden plik i mapa segmentów

`scripts/lektor_voxcpm.py` dzieli tekst na zdania (pusta linia = nowy akapit i dłuższa pauza), dokleja opis
głosu do każdego zdania, przed każdym ustawia to samo ziarno i zapisuje obok `.segmenty.tsv` (nr, początek, koniec, tekst).

```bash przepis
# limit: 900
# opcja-spoza-pomocy: --opis — pomoc skryptu scripts/lektor_voxcpm.py (argparse)
# opcja-spoza-pomocy: --seed — pomoc skryptu scripts/lektor_voxcpm.py (argparse)
printf 'Dzień dobry, witamy w serwisie.\n\nZapraszamy ponownie.\n' > tekst.txt
OMP_NUM_THREADS=4 python-lektor-voxcpm "$SKILL_DIR/scripts/lektor_voxcpm.py" tekst.txt lektor.wav --opis "(Spokojny męski głos)" --seed 7 2> log.txt
grep -o 'zapisano lektor.wav' log.txt
echo "czestotliwosc=$(soxi -r lektor.wav) segmentow=$(wc -l < lektor.segmenty.tsv)"
# oczekiwane: zapisano lektor.wav
# oczekiwane: czestotliwosc=48000 segmentow=2
```

Opcje skryptu: `--opis`, `--probka`, `--transkrypt` (klon najwyższej wierności), `--seed`, `--kroki`, `--cfg`,
`--pauza`. Skrypt ostrzega, gdy tekst zawiera cyfry. Zdanie źle przeczytane popraw samo — zmień jego tekst
albo ziarno i podmień fragment według czasów z `.segmenty.tsv`.

### Liczby słownie przed syntezą

```bash przepis
python-lektor-chatterbox -c "from num2words import num2words as n
print(n(1234, lang='pl')); print(n(2026, lang='pl', to='ordinal'))" 2>/dev/null
# oczekiwane: tysiąc dwieście trzydzieści cztery
# oczekiwane: dwa tysiące dwudziesty szósty
```

Cyfry VoxCPM czyta niepewnie: zdanie „W 2026 roku biuro rozliczyło 1234 faktury na kwotę 56,78 zł.” w trzech
przebiegach dało „1936”, „1034”, „1024” i „56,68”; to samo słownie — bezbłędnie. Wbudowane `normalize=True`
zamienia polskie liczby na angielskie („twenty twenty six”) — nie używaj. `num2words` (w środowisku
`python-lektor-chatterbox`) zwraca mianownik; odmianę („w dwa tysiące dwudziestym szóstym roku”) popraw ręcznie.
Skróty („zł”, „ul.”, „nr”) rozwijaj.

### Klon głosu z próbki i transkrypcji

```bash przepis-bez-uruchomienia
# powód: wymaga próbki głosu osoby, która zgodziła się na klon
# opcja-spoza-pomocy: --probka — pomoc skryptu scripts/lektor_voxcpm.py (argparse)
# opcja-spoza-pomocy: --transkrypt — pomoc skryptu scripts/lektor_voxcpm.py (argparse)
nice -n 19 timeout 3600 python-lektor-voxcpm "$SKILL_DIR/scripts/lektor_voxcpm.py" tekst.txt klon.wav \
  --probka probka.wav --transkrypt "Dokładny transkrypt tego, co mówi próbka." --seed 7
```

## Procedura dla zlecenia

1. Tekst: liczby, daty, kwoty i skróty słownie w poprawnym przypadku.
2. Głos: opis w nawiasie (bez próbki) albo próbka za zgodą (najpierw `deep-filter`), najlepiej z transkrypcją.
3. Sprawdź `free -h` (ok. 11 GB na proces) i `cat /proc/loadavg`; jeden proces, `nice`, `timeout`.
4. Synteza skryptem z jednym ziarnem; model wczytywany raz na cały tekst.
5. Kontrola: `soxi` (48 kHz), transkrypcja `whisperx` porównana z tekstem, odsłuch; złe zdania powtórz z innym ziarnem.
6. Głośność: surowy wynik ok. −25 LUFS → `ffmpeg-normalize -t -16 -ar 48000` (sieć) albo −23 (emisja).

## Pułapki

- Bez ziarna każde wywołanie daje inną wersję (długość tego samego zdania 7,2 / 9,4 / 8,2 s); z `torch.manual_seed` przed `generate()` wynik jest identyczny.
- Opis głosu musi stać na samym początku tekstu i być doklejony do każdego zdania, inaczej barwa dryfuje.
- Pasek postępu leci na stderr; pierwszy start po przerwie wczytuje model wyraźnie dłużej.
- Kilka procesów naraz wyczerpuje pamięć — 11 GB RSS każdy.

## Pliki paczki

- `scripts/lektor_voxcpm.py` — `lektor_voxcpm.py TEKST.txt WYNIK.wav [--opis] [--probka [--transkrypt]] [--seed] [--kroki] [--cfg] [--pauza]`: długi tekst zdanie po zdaniu w jeden WAV 48 kHz i plik `.segmenty.tsv`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lektor-voxcpm` · danaco-id-0526 · plik `SKILL.md`
