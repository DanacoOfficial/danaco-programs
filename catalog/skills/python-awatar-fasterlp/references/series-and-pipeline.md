---
skill: python-awatar-fasterlp
danaco-id: danaco-id-1157
program: python-awatar-fasterlp
plik: references/series-and-pipeline.md
temat: "FasterLivePortrait: seria zdjęć z szablonem ruchu, potok z lektorem i MuseTalkiem, diagnoza błędów uruchomienia"
---

# Seria zdjęć, potok z głosem i diagnoza

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy animacja ma objąć wiele zdjęć, gdy postać ma mówić własnym głosem albo gdy uruchomienie
kończy się błędem, którego nie opisuje główny plik.

## Seria zdjęć jednym szablonem

Po pierwszym przebiegu w katalogu wyników leży `<wzorzec>.pkl`. Podany zamiast filmu pomija analizę nagrania:

```bash
bash $SKILL_DIR/scripts/fasterlp.sh portret1.jpg wzorzec.mp4 wyniki
for z in portrety/*.jpg; do
  bash $SKILL_DIR/scripts/fasterlp.sh "$z" wyniki/wzorzec.mp4.pkl "wyniki/$(basename "$z" .jpg)"
done
```

Każdy przebieg uruchamiaj kolejno. Katalog wyników dla każdego zdjęcia oddzielaj, bo nazwy plików mogą się
powtarzać. Program ma też własne szablony `assets/examples/driving/d2.pkl` i `d8.pkl`.

## Potok z własnym głosem

1. Ruch z nagrania wzorcowego: `fasterlp.sh portret.jpg wzorzec.mp4 wyniki` daje `…-org.mp4`.
2. Lektor: `piper -q -m /danaco-nexus/danaco-programs/models/piper/pl_PL-gosia-medium.onnx -f lektor.wav`.
3. Usta pod lektora: `musetalk.sh` z paczki `python-awatar-musetalk`, film z kroku 1 i `lektor.wav`.

Nagranie wzorcowe powinno być co najmniej tak długie jak lektor; MuseTalk dłuższe nagranie odtwarza „tam i z
powrotem” na krótszym filmie, co widać jako powtórzenia ruchu.

## Przygotowanie materiału

```bash
ffmpeg -v error -y -i aktor.mov -t 5 -vf "fps=25,scale=-2:720" -c:v libx264 -an wzorzec.mp4
ffmpeg -v error -y -i portret.png -vf "scale='min(1280,iw)':-2" portret.jpg
```

Zdjęcie en face, dobrze oświetlone, bez zasłon; wzorzec z twarzą w podobnej skali i bez cięć. Zdjęcia większe niż
2000 px zmniejsz przed animacją: wklejanie na pełny kadr (`--paste_back`) wydłuża pracę.

## Diagnoza błędów

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Torch not compiled with CUDA enabled` | uruchomienie `run.py` bez nakładki | `fasterlp.sh` lub `uruchom-cpu.py` |
| `PortAudioError … PulseAudio_Initialize` | import `sounddevice` | nakładka ustawia `sys.modules["sounddevice"] = None` |
| `no face in …! exit!` przy dobrym zdjęciu | brak dowiązania `assets` | `ln -s …/program/assets .` w katalogu roboczym |
| `No such file or directory: './checkpoints/…'` | brak dowiązań `checkpoints` lub `configs` | jak wyżej |
| `module 'mediapipe' has no attribute 'solutions'` | konfiguracja `onnx_mp_infer.yaml` | `--cfg configs/onnx_infer.yaml` |
| wynik bez dźwięku | wzorzec bez ścieżki audio | użyj wersji `-audio.mp4`, jeśli powstała, albo dołóż dźwięk w `ffmpeg` |
| `PermissionError` przy `results/` | uruchomienie z katalogu programu | `fasterlp.sh` pracuje we własnym katalogu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-awatar-fasterlp` · danaco-id-1157 · plik `references/series-and-pipeline.md`
