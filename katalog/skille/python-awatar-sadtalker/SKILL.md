---
name: python-awatar-sadtalker
description: "python-awatar-sadtalker: SadTalker na PyTorch (CPU) robi ze zdjęcia twarzy i nagrania głosu mówiącą głowę z naturalnym ruchem głowy, mruganiem i mimiką, w rozdzielczości 256 lub 512 px (szybko, ok. 1 minuta na sekundę nagrania). Używaj do szybkiego awatara prezentera, wideo roboczego, prototypu i miniatur, gdy liczy się czas, a nie jakość zbliżenia. Najlepsza jakość mówiącej głowy to python-awatar-ditto, usta na istniejącym filmie to python-awatar-musetalk, ruch z nagrania wzorcowego to python-awatar-liveportrait. Wyłącznie za zgodą osoby z wizerunku."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie python-awatar-sadtalker (środowisko MuseTalk, torch 2.2 CPU); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1161
  program: python-awatar-sadtalker
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "0.0.2"
---

# python-awatar-sadtalker — szybka mówiąca głowa ze zdjęcia

SadTalker zamienia nagranie głosu na współczynniki ruchu twarzy 3D (usta, mruganie, ruch głowy), a potem
renderuje je na zdjęciu. Rozdzielczość jest niska (256 lub 512 px po stronie renderera), więc to program do
szybkich prób, wideo roboczego i małych kadrów. Wynik jest tego samego rzędu jakości co `python-awatar-ditto`
w małej skali, ale kilkakrotnie szybszy.

**Zgoda.** Animuj wyłącznie twarz osoby, która wyraziła zgodę na takie użycie wizerunku i głosu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-awatar-sadtalker` = Python 3.10 środowiska MuseTalk (torch 2.2.2 CPU) |
| program | `/danaco-nexus/danaco-programs/wideo/awatary/sadtalker/program/inference.py` (tylko do odczytu) |
| wagi | `program/checkpoints` (`SadTalker_V0.0.2_256.safetensors`, `…_512.safetensors`, mapowania), `program/gfpgan/weights` |
| opcje | `--size 256\|512`, `--preprocess crop\|extcrop\|resize\|full\|extfull`, `--still`, `--pose_style`, `--expression_scale`, `--enhancer gfpgan`, `--ref_eyeblink`, `--ref_pose`, `--cpu` |
| wynik | MP4 z dźwiękiem 256×256 (dla `--size 256`), 25 kl/s |

Program czyta wagi i konfigurację ścieżkami względnymi i kopiuje wynik do bieżącego katalogu. Skrypt
`scripts/sadtalker.sh` tworzy własny katalog roboczy z dowiązaniami `checkpoints`, `src`, `gfpgan`,
uruchamia program z `--cpu`, kopiuje wynik pod wskazaną nazwą i sprząta.

## Koncepcja przed wykonaniem

1. **Do czego awatar.** Miniatura, prowadzący w aplikacji, wersja robocza do akceptacji klienta: tu wystarczy
   256 px. Ujęcie na duży ekran: `python-awatar-ditto`.
2. **Charakter ruchu.** `--pose_style` (0–45) zmienia sposób poruszania głową, `--expression_scale` siłę
   mimiki; wybierz je pod rolę: spokojny lektor ma niższą ekspresję niż prowadzący program rozrywkowy.
3. **Kadr.** `--preprocess crop` kadruje twarz (najszybciej); `full` zachowuje całe zdjęcie i wymaga `--still`.
4. **Test koncepcji:** 1,5 s nagrania w 256 px (ok. 40 s), obejrzane przy docelowej wielkości.

Banały do ominięcia: przesadna ekspresja, zawsze ten sam styl ruchu głowy dla wszystkich postaci, rozciągnięcie
256 px na ekran pełnoekranowy.

## Szybki start

```bash
bash $SKILL_DIR/scripts/sadtalker.sh portret.png lektor.wav wynik.mp4
bash $SKILL_DIR/scripts/kontrola-wyniku.sh wynik.mp4 lektor.wav
ROZMIAR=512 LIMIT_S=3600 bash $SKILL_DIR/scripts/sadtalker.sh portret.png lektor.wav wynik512.mp4
bash $SKILL_DIR/scripts/sadtalker.sh portret.png lektor.wav styl3.mp4 --pose_style 3 --expression_scale 0.8
```

Opcje programu (`--pose_style`, `--expression_scale`, `--still`, `--enhancer`) podajesz za trzema argumentami skryptu.

## Czas

Zmierzone 10.10.2026: 0,6 s nagrania w 256 px — 36 s łącznie (renderer twarzy ok. 3,5 s na porcję klatek);
wcześniejszy pomiar: 1,5 s w 256 px — ok. 2,3 s na klatkę. Rozmiar 512 liczy się kilkakrotnie dłużej. Pierwszy
przebieg na nowym zdjęciu rób na 1–2 s nagrania.

## Pułapki

- Uruchomienie z katalogu programu kończy się `PermissionError`; skrypt paczki pracuje we własnym katalogu.
- Wynik trafia do `wyniki/<data>.mp4` oraz kopii obok; skrypt bierze najnowszy plik MP4 z katalogu wyników.
- Nazwa wyniku zawiera `##` (np. `portret##k.mp4`) w podkatalogu pośrednim; nie używaj jej do dalszej obróbki,
  użyj pliku końcowego z `sadtalker.sh`.
- `--size 256` generuje 256×255 i zapisuje 256×256; ostrzeżenie o `macro_block_size` jest nieszkodliwe.
- Czas rośnie z długością nagrania; ujęcia do 15 s.
- Zdjęcie z szeroko otwartymi ustami lub profilem daje zniekształcenia; en face, usta zamknięte.
- Biblioteki zgłaszają wiele ostrzeżeń o przestarzałych funkcjach; liczy się kod wyjścia i plik wyniku.

## Kiedy inny program

| Zadanie | Program |
|---|---|
| najlepsza jakość mówiącej głowy | `python-awatar-ditto` |
| usta pod lektora na filmie | `python-awatar-musetalk`, `python-awatar-latentsync`, `python-awatar-wav2lip` |
| ruch z nagrania wzorcowego | `python-awatar-liveportrait`, `python-awatar-fasterlp` |
| głos | `piper`, `python-lektor-chatterbox`, `python-lektor-voxcpm` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/styl-ruchu.md` | dobór `--pose_style`, `--expression_scale`, `--preprocess`, `--enhancer` i referencji ruchu |
| `scripts/sadtalker.sh` | uruchomienie we własnym katalogu roboczym z dowiązaniami |
| `scripts/kontrola-wyniku.sh` | sprawdzenie długości i ścieżek wyniku względem nagrania |

## Przepisy

### Środowisko i wagi na miejscu

```bash przepis
python-awatar-sadtalker -c "import torch, cv2; print('torch', torch.__version__)"
test -s /danaco-nexus/danaco-programs/wideo/awatary/sadtalker/program/checkpoints/SadTalker_V0.0.2_256.safetensors && echo wagi-ok
# oczekiwane: torch 2.2
# oczekiwane: wagi-ok
```

### Opcje programu

```bash przepis
python-awatar-sadtalker /danaco-nexus/danaco-programs/wideo/awatary/sadtalker/program/inference.py --help | grep -E 'pose_style|expression_scale|preprocess'
# oczekiwane: --pose_style
# oczekiwane: --preprocess
```

### Mówiąca głowa z 0,6 s nagrania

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
bash $SKILL_DIR/scripts/sadtalker.sh portret.png lektor.wav wynik.mp4 >/dev/null 2>&1
bash $SKILL_DIR/scripts/kontrola-wyniku.sh wynik.mp4 lektor.wav
# oczekiwane: zgodne
# limit: 400
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-awatar-sadtalker` · danaco-id-1161 · plik `SKILL.md`
