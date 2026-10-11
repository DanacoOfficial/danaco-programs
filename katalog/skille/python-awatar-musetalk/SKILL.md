---
name: python-awatar-musetalk
description: "python-awatar-musetalk: MuseTalk 1.5 (CPU, Python 3.10, torch 2.2) synchronizuje usta na filmie albo zdjęciu twarzy z nowym nagraniem lektora: dubbing prezentera na inny język, poprawka tekstu bez ponownego nagrania, mówiąca głowa ze zdjęcia czytająca tekst z Pipera lub lektorów neuronowych, wsad wielu zadań w jednym YAML. Zmierzone: film 2 s ok. 100 s, zdjęcie z 3 s mowy ok. 70 s. Używaj przy zleceniach: zsynchronizuj usta z lektorem, dubbing wideo, niech zdjęcie mówi tym nagraniem. Najostrzejsze usta to python-awatar-latentsync. Wyłącznie za zgodą osoby z wizerunku."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie python-awatar-musetalk (środowisko MuseTalk, torch CPU); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1160
  program: python-awatar-musetalk
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "1.5"
---

# python-awatar-musetalk — usta pod nowy lektor (film albo zdjęcie)

MuseTalk wykrywa twarz na każdej klatce, a model UNet z cechami dźwięku (Whisper) przerysowuje dolną część
twarzy tak, by ruch ust odpowiadał nagraniu. Reszta kadru zostaje z oryginału. Wynik trwa tyle, ile nagranie:
gdy nagranie jest dłuższe niż film, klatki odtwarzane są „tam i z powrotem”.

**Zgoda.** Zmieniasz to, co widoczna osoba mówi. Pracuj wyłącznie na materiale, do którego osoba wyraziła zgodę,
także na zmianę treści wypowiedzi.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-awatar-musetalk` = Python 3.10 środowiska MuseTalk (torch 2.2.2+cpu, mmpose 1.3.2, diffusers 0.30.2) |
| program | `/danaco-nexus/danaco-programs/wideo/awatary/musetalk/program` (tylko do odczytu; uruchamianie z tego katalogu) |
| modele | `program/models` → `/danaco-nexus/danaco-programs/modele/wideo/musetalk` (`musetalkV15`, `sd-vae`, `whisper`, `dwpose`, `face-parse-bisent`) |
| detektor twarzy | `s3fd-619a316812.pth` w `/danaco-nexus/danaco-cache/models/torch/hub/checkpoints` (pobierany przy pierwszym użyciu) |
| wejście | film (`.mp4 .mov .avi .mkv`), zdjęcie (`.jpg .png .bmp .tif`) albo katalog klatek `0.png, 1.png…`; nagranie dowolne dla librosa |
| wynik | `wyniki/v15/<nazwa>.mp4`, rozdzielczość wejścia, dźwięk z nagrania |

Program wymaga: uruchomienia z katalogu programu (`-m scripts.inference`, ścieżki modeli względne), pliku
zadania YAML ze ścieżkami bezwzględnymi bez spacji i `--result_dir` poza katalogiem programu. `scripts/musetalk.sh`
robi to wszystko dla jednego zadania, `scripts/wsad.sh` dla wielu.

## Koncepcja przed wykonaniem

1. **Dźwięk zatwierdzony przed animacją.** Tempo, pauzy i intonację lektora ustal wcześniej; zmiana nagrania po
   przebiegu to kolejne minuty. Dubbing na inny język wymaga, by tekst mieścił się w czasie ujęcia.
2. **Wybór ujęć.** Usta pod lektora przerabiasz w ujęciach, w których widać twarz; plan ogólny i ujęcia z
   zasłoniętymi ustami zostaw bez zmian.
3. **Zdjęcie czy film.** Zdjęcie daje głowę nieruchomą (poruszają się tylko usta i żuchwa); jeśli postać ma
   także ruszać głową, najpierw ożyw ją programem `python-awatar-liveportrait` lub `python-awatar-fasterlp`,
   potem usta pod lektora.
4. **Test koncepcji:** 2–3 s ujęcia (ok. 35–60 s), obejrzane na rozmiarze docelowym; dopiero potem pełna długość.

Banały do ominięcia: dubbing wszystkich ujęć tym samym programem bez sprawdzenia, gdzie usta są widoczne;
lektor o innej energii niż mimika; ujęcie profilowe lub z ręką przy twarzy.

## Szybki start

```bash
bash $SKILL_DIR/scripts/musetalk.sh film.mp4 lektor.wav wynik.mp4
printf 'a.mp4\tgłos1.wav\twyniki-a.mp4\nb.mp4\tgłos2.wav\twyniki-b.mp4\n' > lista.tsv
bash $SKILL_DIR/scripts/wsad.sh lista.tsv wyniki
bash $SKILL_DIR/scripts/kontrola-wyniku.sh wynik.mp4 lektor.wav
```

Program kończy się kodem 0 nawet po błędzie zadania (np. zła ścieżka): `Error occurred during processing` trafia
tylko do dziennika. Oba skrypty paczki sprawdzają dziennik i istnienie pliku wyniku.

## Czas

| Wejście | Pomiar |
|---|---|
| zdjęcie + 0,6 s nagrania (10.10.2026) | 35 s łącznie, w tym ładowanie modeli |
| 2 zadania po 0,6 s w jednym przebiegu | 63 s |
| film 2 s (50 klatek) + zdjęcie z 2 s | 148 s (29.09.2026) |
| zdjęcie z 3 s mowy | 72 s |

Szacunek: film ok. 31 s pracy na 1 s materiału, zdjęcie ok. 19 s na 1 s nagrania, plus 15–40 s startu.
Landmarki twarzy (ok. 0,5 s na klatkę filmu) pomija `--saved_coord` / `--use_saved_coord` przy kolejnych wersjach
tego samego filmu. Szczegóły: `references/dlugie-materialy.md`.

## Pułapki

- `No module named 'scripts'`: uruchomienie spoza katalogu programu; skrypty paczki robią `cd`.
- `Permission denied: 'wyniki'` przy `--result_dir` w katalogu programu lub bez opcji (`./results`).
- Błąd zadania nie zmienia kodu wyjścia; sprawdzaj istnienie wyniku i `grep 'Error occurred'` w dzienniku.
- `result_name` jednego zadania przenosi się na następne i nadpisuje wynik; w YAML podawaj nazwę w każdym zadaniu
  (skrypt `wsad.sh` to robi).
- W v15 `bbox_shift` jest ignorowany (kod ustawia 0); działa tylko w v1.
- Plik `<film>.pkl` ze współrzędnymi twarzy trafia katalog wyżej niż `--result_dir`.
- Ścieżki ze spacją rozbijają polecenia ffmpeg składane w programie.
- Po błędzie zostają puste katalogi w `wyniki/v15`; skrypty paczki sprzątają swój katalog roboczy.

## Kiedy inny program

| Zadanie | Program |
|---|---|
| najostrzejsze usta w krótkim ujęciu | `python-awatar-latentsync` |
| szybka synchronizacja bez ruchu głowy | `python-awatar-wav2lip` |
| mówiąca głowa ze zdjęcia, ruch z dźwięku | `python-awatar-ditto`, `python-awatar-sadtalker` |
| ruch głowy z nagrania wzorcowego | `python-awatar-liveportrait`, `python-awatar-fasterlp` |
| lektor | `piper`, `python-lektor-chatterbox`, `python-lektor-voxcpm` |
| napisy, transkrypcja oryginału | `whisperx` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/zadania-i-opcje.md` | plik YAML zadania, opcje programu, wersja v1, ponowne użycie landmarków |
| `references/dlugie-materialy.md` | dzielenie dłuższego filmu na ujęcia, szacowanie czasu, łączenie wyników, potok dubbingu |
| `scripts/musetalk.sh` | jedno zadanie z kontrolą wyniku |
| `scripts/wsad.sh` | wiele zadań w jednym przebiegu, własne nazwy wyników |
| `scripts/kontrola-wyniku.sh` | porównanie długości i ścieżek wyniku z nagraniem |

## Przepisy

### Środowisko i modele na miejscu

```bash przepis
python-awatar-musetalk -c "import torch, mmpose; print('torch', torch.__version__)"
test -s /danaco-nexus/danaco-programs/wideo/awatary/musetalk/program/models/musetalkV15/unet.pth && echo model-ok
# oczekiwane: torch 2.2.2
# oczekiwane: model-ok
```

### Opcje programu

```bash przepis
cd /danaco-nexus/danaco-programs/wideo/awatary/musetalk/program && python-awatar-musetalk -m scripts.inference --help | grep -E 'inference_config|use_saved_coord'
# oczekiwane: --inference_config
# oczekiwane: --use_saved_coord
```

### Mówiące zdjęcie z 0,6 s nagrania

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
bash $SKILL_DIR/scripts/musetalk.sh portret.png lektor.wav wynik.mp4 >/dev/null 2>&1
bash $SKILL_DIR/scripts/kontrola-wyniku.sh wynik.mp4 lektor.wav
# oczekiwane: zgodne
# limit: 400
```

### Błąd zadania przy kodzie wyjścia 0 jest wykrywany

```bash przepis
cp /danaco-nexus/danaco-programs/wideo/awatary/ditto/program/example/audio.wav lektor.wav
(bash $SKILL_DIR/scripts/musetalk.sh brak.mp4 lektor.wav wynik.mp4 2>&1 || true) | tail -1
# oczekiwane: brak pliku wejściowego
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-awatar-musetalk` · danaco-id-1160 · plik `SKILL.md`
