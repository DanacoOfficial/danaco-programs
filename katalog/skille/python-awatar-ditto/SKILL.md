---
name: python-awatar-ditto
description: "python-awatar-ditto: Ditto na ONNX Runtime (CPU) robi mówiącą głowę ze zdjęcia albo filmu twarzy i nagrania głosu: ruch ust, mimika i kołysanie głowy zsynchronizowane z dźwiękiem, wynik MP4 z dźwiękiem w rozdzielczości zdjęcia. Używaj, gdy zlecenie brzmi: awatar prezentera ze zdjęcia, ożyw portret głosem lektora, mówiąca głowa do wideo szkoleniowego lub wizytówki. Wyłącznie za zgodą osoby z wizerunku. Nowy lektor na istniejącym filmie to python-awatar-musetalk lub -wav2lip, ruch z nagrania wzorcowego to python-awatar-liveportrait."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie python-awatar-ditto (środowisko FasterLivePortrait, ONNX Runtime 1.23.2, CPU); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1155
  program: python-awatar-ditto
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "0.4"
---

# python-awatar-ditto — mówiąca głowa ze zdjęcia i głosu

Ditto bierze jedno zdjęcie twarzy (albo film z twarzą) i nagranie głosu, a zwraca film, na którym ta osoba mówi
nagrany tekst: usta, mimika i drobne ruchy głowy wynikają z dźwięku. Na tym serwerze to najlepsza jakość
mówiącej głowy ze zdjęcia; liczy na CPU kilkadziesiąt sekund na sekundę nagrania.

**Zgoda.** Animuj wyłącznie twarz osoby, która wyraziła zgodę na takie użycie wizerunku i głosu. Przed
oddaniem wyniku zapisz w notatce zlecenia, kto wyraził zgodę i na co.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-awatar-ditto` = interpreter Pythona 3.10 środowiska FasterLivePortrait (ONNX Runtime 1.23.2, tylko CPU) |
| program | `/danaco-nexus/danaco-programs/wideo/awatary/ditto/program/inference.py` (tylko do odczytu) |
| modele | `/danaco-nexus/danaco-programs/modele/wideo/ditto-onnx` (HuBERT, LMDM, dekoder, detektory twarzy) |
| konfiguracja CPU | `ditto_cfg/v0.4_hubert_cfg_onnx_cpu.pkl`; warianty `trt` i `pytorch` wymagają GPU |
| przykład | `program/example/image.png` (1432×1432) i `audio.wav` (23,6 s, 24 kHz) |
| wynik | MP4 H.264 25 kl/s z dźwiękiem AAC, rozdzielczość zdjęcia wejściowego |
| ffmpeg | program wywołuje `ffmpeg` z PATH do dołożenia dźwięku |

Opcje `inference.py`: `--data_root`, `--cfg_pkl`, `--audio_path`, `--source_path`, `--output_path`. Nie ma
opcji długości, rozdzielczości ani sterowania ruchem głowy; jakość zależy od zdjęcia i dźwięku.

## Koncepcja przed wykonaniem

Awatar jest dobry, gdy widz zapomina o technice i słucha treści. Zanim uruchomisz program, ustal:

1. **Kto mówi i po co** — rola (prowadzący lekcję, głos marki, przedstawiciel działu), widz, miejsce
   wyświetlenia (ekran 16:9, pion w mediach społecznościowych, mały znaczek w rogu).
2. **Jedna myśl na ujęcie** — dłuższą wypowiedź tnij na ujęcia 5–15 s, każde z jednym zdaniem przewodnim;
   to też ogranicza koszt i błędy.
3. **Kadr i tło zdjęcia** — zdjęcie to scenografia całego filmu: światło, tło, ubiór, miejsce, w którym
   postać mogłaby naprawdę stać. Dobierz je do roli, nie do tego, co akurat leży w katalogu.
4. **Test koncepcji** — 3 zdania scenariusza i jedno zdjęcie rzut oka: czy postać wygląda na kogoś, kto
   mógłby to powiedzieć? Jeśli nie, zmień zdjęcie, nie parametry.

Banały do ominięcia: nieruchomy prezenter na neutralnym tle bez żadnego powiązania z treścią; wypowiedź
ciągnąca się minutę bez cięcia; głos o innej energii niż twarz (uśmiech przy poważnym komunikacie).

## Szybki start

```bash
bash $SKILL_DIR/scripts/ditto.sh portret.png lektor.wav wynik.mp4
bash $SKILL_DIR/scripts/kontrola-wyniku.sh wynik.mp4 lektor.wav
```

Skrypt `ditto.sh` ustawia modele i konfigurację, zamienia ścieżkę wyniku na bezwzględną, uruchamia program
z `nice -n 10` i `timeout`, a po zakończeniu usuwa plik pośredni `*.tmp.mp4`. Skrypt kontroli porównuje
długość wideo z długością dźwięku i sprawdza obecność obu ścieżek.

## Zasady jakości

- **Zdjęcie**: twarz en face lub lekko skośnie, oczy otwarte, usta zamknięte lub w neutralnym uśmiechu,
  równe światło, bez okularów przeciwsłonecznych i włosów zakrywających usta. Rozdzielczość 512–1500 px po
  dłuższym boku; wynik ma rozmiar zdjęcia, a koszt rośnie z liczbą pikseli.
- **Dźwięk**: czysty głos bez muzyki i pogłosu; WAV mono 16–24 kHz. Każdy rodzaj pliku czytany przez librosa
  działa, ale WAV eliminuje niespodzianki z kodekami. Normalizuj głośność przed animacją.
- **Długość**: ujęcia do 15 s. Czas pracy to ok. 45 s na sekundę nagrania plus kilkanaście sekund startu.
- **Obejrzyj wynik w całości** na rozmiarze docelowym: sprawdź usta przy głoskach p, b, m, drgania brody,
  migotanie krawędzi twarzy i zgodność długości z dźwiękiem.

## Pułapki

- `--output_path` bez katalogu (`wynik.mp4`) kończy się `FileNotFoundError`; podawaj ścieżkę bezwzględną.
  Skrypt `ditto.sh` robi to sam.
- Obok wyniku zostaje `wynik.mp4.tmp.mp4` (obraz bez dźwięku); usuń go, żeby nie pomylić z wynikiem.
- ONNX Runtime ignoruje `OMP_NUM_THREADS` i `taskset`: proces uruchamia kilkaset wątków na wszystkich
  rdzeniach (zmierzone: 11 minut czasu procesora w 32 s). Chroń serwer krótkim materiałem i `nice -n 10`,
  nie uruchamiaj dwóch przebiegów naraz.
- Zdjęcie bez wykrytej twarzy kończy się błędem detektora; skadruj twarz większą i prostszą.
- Rozszerzenie Cython `blend` zbudowano przy instalacji; komunikaty kompilacji przy pracy nie powinny się
  pojawiać. Gdy się pojawią, środowisko jest uszkodzone i przebieg trzeba zgłosić.
- Ścieżki z polskimi znakami i spacjami podawaj w cudzysłowie; skrypt je obsługuje.

## Kiedy inny program

| Zadanie | Program |
|---|---|
| nowy lektor na istniejącym filmie z poruszającą się twarzą | `python-awatar-musetalk` (szybki) lub `python-awatar-latentsync` (dokładny) |
| ruch i mimika z nagrania wzorcowego, bez dźwięku | `python-awatar-liveportrait`, `python-awatar-fasterlp` |
| mówiąca głowa z większym ruchem głowy, szybsza | `python-awatar-sadtalker` |
| głos do animacji | `piper`, `python-lektor-chatterbox`, `python-lektor-voxcpm` |
| montaż, napisy, nałożenie na tło | `ffmpeg` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/zdjecie-i-dzwiek.md` | dobór i przygotowanie zdjęcia oraz nagrania przed animacją |
| `references/potok-lektor-do-filmu.md` | od scenariusza przez lektora i animację do gotowego filmu z napisami |
| `scripts/ditto.sh` | uruchomienie animacji z poprawnymi ścieżkami i sprzątaniem |
| `scripts/kontrola-wyniku.sh` | sprawdzenie długości, rozdzielczości i ścieżek wyniku |

## Przepisy

### Środowisko i modele na miejscu

```bash przepis
python-awatar-ditto -c "import onnxruntime, librosa; print('ort', onnxruntime.__version__)"
M=/danaco-nexus/danaco-programs/modele/wideo/ditto-onnx
test -s $M/lmdm_v0.4_hubert.onnx && test -s $M/ditto_cfg/v0.4_hubert_cfg_onnx_cpu.pkl && echo modele-ok
# oczekiwane: ort 1.23.2
# oczekiwane: modele-ok
```

### Pomoc programu

```bash przepis
python-awatar-ditto /danaco-nexus/danaco-programs/wideo/awatary/ditto/program/inference.py --help
# oczekiwane: --source_path
```

### Krótka animacja z przykładowego zdjęcia (0,6 s dźwięku)

```bash przepis
E=/danaco-nexus/danaco-programs/wideo/awatary/ditto/program/example
python3 - "$E/audio.wav" <<'EOF'
import sys, wave
src = wave.open(sys.argv[1])
dst = wave.open("lektor.wav", "wb")
dst.setparams(src.getparams())
dst.writeframes(src.readframes(int(src.getframerate() * 0.6)))
dst.close()
EOF
cp $E/image.png portret.png
bash $SKILL_DIR/scripts/ditto.sh portret.png lektor.wav wynik.mp4 >/dev/null 2>&1
bash $SKILL_DIR/scripts/kontrola-wyniku.sh wynik.mp4 lektor.wav
# oczekiwane: zgodne
# limit: 600
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-awatar-ditto` · danaco-id-1155 · plik `SKILL.md`
