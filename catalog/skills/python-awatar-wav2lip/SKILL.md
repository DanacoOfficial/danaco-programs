---
name: python-awatar-wav2lip
description: "python-awatar-wav2lip: Wav2Lip na PyTorch (CPU) synchronizuje usta na filmie albo zdjęciu twarzy z nagraniem głosu, bardzo szybko (zdjęcie i 0,6 s nagrania w ok. 6 s), z wagami wav2lip_gan i wav2lip. Używaj do szybkiego dubbingu roboczego, prototypu, sprawdzenia zgrania tekstu z ujęciem i mówiącego zdjęcia bez ruchu głowy, gdy liczy się czas, a nie ostrość ust. Usta ostrzejsze to python-awatar-musetalk (szybki) lub python-awatar-latentsync (dokładny), ruch głowy z głosu to python-awatar-ditto. Wyłącznie za zgodą osoby z wizerunku."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie python-awatar-wav2lip (środowisko MuseTalk, torch 2.2 CPU, librosa 0.9.2); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1162
  program: python-awatar-wav2lip
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "1.0"
---

# python-awatar-wav2lip — najszybsza synchronizacja ust

Wav2Lip dopasowuje ruch ust na filmie albo zdjęciu do nagrania głosu: wycina obszar twarzy, rysuje usta modelem
konwolucyjnym na niskiej rozdzielczości (96 px) i wkleja z powrotem. Jest wielokrotnie szybszy od MuseTalka i
LatentSyncu, ale usta są miększe, a ruch głowy pochodzi z oryginału (przy zdjęciu głowa stoi w miejscu).

**Zgoda.** Zmieniasz to, co widoczna osoba mówi. Pracuj wyłącznie na materiale, do którego osoba wyraziła zgodę,
także na zmianę treści wypowiedzi.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-awatar-wav2lip` = Python 3.10 środowiska MuseTalk (torch 2.2.2 CPU) z librosa 0.9.2 (kod wymaga starego API) |
| program | `/danaco-nexus/danaco-programs/video/awatary/wav2lip/program/inference.py` |
| wagi | `/danaco-nexus/danaco-programs/models/wideo/wav2lip/wav2lip_gan.pth` (ostrzejsze usta) i `wav2lip.pth` (stabilniejsze); detektor `s3fd.pth` |
| opcje | `--face`, `--audio`, `--outfile`, `--checkpoint_path`, `--static`, `--fps`, `--pads`, `--resize_factor`, `--crop`, `--box`, `--rotate`, `--nosmooth`, `--wav2lip_batch_size` |
| wynik | MP4 z dźwiękiem w rozdzielczości wejścia (zdjęcie 1432×1432 → 1432×1432, 25 kl/s) |

Program zapisuje pliki pośrednie do `./temp` w bieżącym katalogu; skrypt `scripts/wav2lip.sh` tworzy własny
katalog roboczy z `temp`, uruchamia przebieg z `nice` i `timeout` i sprząta.

## Koncepcja przed wykonaniem

1. **Cel wersji.** Wav2Lip to narzędzie do iteracji: ocena, czy tekst mieści się w ujęciu, czy rytm mowy pasuje do
   twarzy, czy ujęcie w ogóle nadaje się do dubbingu. Wersję końcową oddaj programem ostrzejszym tam, gdzie widać usta
   z bliska.
2. **Ujęcia z widocznymi ustami.** Pas twarzy w kadrze, bez dłoni i mikrofonu; plan ogólny nie wymaga zmian.
3. **Zdjęcie.** Zdjęcie daje nieruchomą głowę; do ruchu użyj `python-awatar-ditto` albo najpierw ożyw twarz
   `python-awatar-liveportrait`.
4. **Test koncepcji:** pierwsza próba na 2–3 s ujęcia kosztuje kilka sekund; zawsze ją zrób.

Banały do ominięcia: oddawanie wersji roboczej jako końcowej na zbliżeniu; dubbing ujęć bez widocznych ust;
lektor w innym tempie niż oryginalne ujęcie.

## Szybki start

```bash
bash $SKILL_DIR/scripts/wav2lip.sh film.mp4 lektor.wav wynik.mp4
bash $SKILL_DIR/scripts/kontrola-wyniku.sh wynik.mp4 lektor.wav
```

## Czas

Zmierzone 10.10.2026: zdjęcie 1432×1432 z 0,6 s nagrania — 6 s łącznie. Koszt rośnie z liczbą klatek i rozmiarem
twarzy; film 10 s w 720p to rząd minut. Detekcja twarzy na każdej klatce jest najwolniejszym etapem filmu.

## Pułapki

- `Face not detected` oznacza ujęcie bez wyraźnej twarzy w jednej z klatek; przytnij film do klatek z twarzą,
  dodaj `--pads` albo użyj `--box`.
- `--nosmooth` wyłącza wygładzanie detekcji; skrypt go włącza, bo wygładzanie rozmywa usta przy szybkim ruchu głowy.
  Gdy twarz drży, usuń `--nosmooth` z polecenia.
- Wynik jest miękki: `wav2lip_gan.pth` daje ostrzejsze usta, `wav2lip.pth` mniej artefaktów przy trudnym świetle.
- Zdjęcie bez `--static` jest traktowane jako film z jednej klatki; skrypt podaje je jako `--face` i działa poprawnie.
- Katalog `temp` musi istnieć w bieżącym katalogu; bez niego program kończy się błędem zapisu.
- Biblioteka librosa 0.9.2 pochodzi z osobnego katalogu bibliotek programu; nie instaluj innej wersji.

## Kiedy inny program

| Zadanie | Program |
|---|---|
| ostrzejsze usta, wsad wielu zadań | `python-awatar-musetalk` |
| najwyższa jakość krótkiego ujęcia | `python-awatar-latentsync` |
| mówiąca głowa z ruchem z głosu | `python-awatar-ditto`, `python-awatar-sadtalker` |
| głos | `piper`, `python-lektor-chatterbox`, `python-lektor-voxcpm` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/mouth-and-framing.md` | opcje kadru i wygładzania, wybór wag, naprawa typowych usterek, porównanie z MuseTalkiem |
| `scripts/wav2lip.sh` | uruchomienie z katalogiem roboczym i sprzątaniem |
| `scripts/kontrola-wyniku.sh` | sprawdzenie długości i ścieżek wyniku względem nagrania |

## Przepisy

### Środowisko i wagi na miejscu

```bash przepis
python-awatar-wav2lip -c "import torch, librosa; print('librosa', librosa.__version__)"
test -s /danaco-nexus/danaco-programs/models/wideo/wav2lip/wav2lip_gan.pth && echo wagi-ok
# oczekiwane: librosa 0.9.2
# oczekiwane: wagi-ok
```

### Opcje programu

```bash przepis
python-awatar-wav2lip /danaco-nexus/danaco-programs/video/awatary/wav2lip/program/inference.py --help | grep -E 'nosmooth|pads|resize_factor'
# oczekiwane: --nosmooth
# oczekiwane: --pads
```

### Zdjęcie mówiące 0,6 s nagrania

```bash przepis
E=/danaco-nexus/danaco-programs/video/awatary/ditto/program/example
python3 - "$E/audio.wav" <<'EOF'
import sys, wave
src = wave.open(sys.argv[1])
dst = wave.open("lektor.wav", "wb")
dst.setparams(src.getparams())
dst.writeframes(src.readframes(int(src.getframerate() * 0.6)))
dst.close()
EOF
cp $E/image.png portret.png
bash $SKILL_DIR/scripts/wav2lip.sh portret.png lektor.wav wynik.mp4 >/dev/null 2>&1
bash $SKILL_DIR/scripts/kontrola-wyniku.sh wynik.mp4 lektor.wav
# oczekiwane: zgodne
# limit: 300
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-awatar-wav2lip` · danaco-id-1162 · plik `SKILL.md`
