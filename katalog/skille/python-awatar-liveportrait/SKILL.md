---
name: python-awatar-liveportrait
description: "python-awatar-liveportrait: LivePortrait na PyTorch (CPU) przenosi mimikę, mruganie i ruch głowy z krótkiego nagrania wzorcowego na zdjęcie portretu albo film z twarzą: ożywiony portret, postać marki poruszająca się jak aktor, ta sama animacja na serii zdjęć (szablon .pkl). Używaj, gdy zlecenie brzmi: ożyw zdjęcie, przenieś mimikę z filmu, animowany portret bez dźwięku. Mówiąca głowa sterowana głosem to python-awatar-ditto lub -sadtalker, szybsza wersja ONNX to python-awatar-fasterlp. Wyłącznie za zgodą osoby z wizerunku."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie python-awatar-liveportrait (środowisko FasterLivePortrait, torch CPU); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1159
  program: python-awatar-liveportrait
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "1.0"
---

# python-awatar-liveportrait — ożywianie portretu ruchem z nagrania

LivePortrait bierze zdjęcie twarzy i krótkie nagranie wzorcowe (inna osoba lub ta sama), wyciąga z nagrania
ruch głowy, mimikę i mruganie, a zdjęcie wykonuje ten ruch. Wynik ma długość nagrania wzorcowego i nie ma
dźwięku z lektora. To narzędzie do portretów, które mają „żyć”: uśmiech, skinienie, spojrzenie w bok.

**Zgoda.** Animuj wyłącznie twarz osoby, która wyraziła zgodę na takie użycie wizerunku. Materiały z katalogu
`assets/examples` programu służą tylko do prób.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-awatar-liveportrait` = Python 3.10 środowiska FasterLivePortrait (torch 2.14 CPU, ONNX Runtime) |
| program | `/danaco-nexus/danaco-programs/wideo/awatary/liveportrait/program/inference.py` |
| modele | `program/pretrained_weights` (w katalogu programu, tylko do odczytu) |
| przykłady | `program/assets/examples/source/*.jpg`, `program/assets/examples/driving/*.mp4` i gotowe szablony `*.pkl` |
| wymuszenie CPU | `--flag-force-cpu --no-flag-use-half-precision` (bez nich program zakłada GPU) |
| wynik | `<zdjęcie>--<wzorzec>.mp4` (1280×1280 dla zdjęcia 1432×1432) i `..._concat.mp4` (źródło, wzorzec i wynik obok siebie) |

Pozostałe opcje: `--driving-option expression-friendly|pose-friendly`, `--flag-stitching`,
`--flag-pasteback`, `--flag-do-crop`, `--flag-crop-driving-video`, `--flag-normalize-lip`.

## Koncepcja przed wykonaniem

1. **Co ma wyrazić ruch.** Wybierz jedną emocję lub gest: ciepłe powitanie, zamyślenie, rozbawienie.
   Wzorzec to aktor tej emocji, nie przypadkowy film z biblioteki.
2. **Dopasowanie postaci i ruchu.** Starsza osoba na portrecie historycznym porusza się wolniej niż
   przedstawiciel działu obsługi; dobierz wzorzec o energii zbliżonej do postaci.
3. **Pętla.** Jeśli animacja ma się zapętlać (strona WWW, ekran powitalny), nagranie wzorcowe zaczyna się
   i kończy w tej samej pozie.
4. **Test koncepcji:** 1 s wzorca na jednym zdjęciu (ok. 35 s), oglądane w `_concat.mp4`, zanim
   zdecydujesz o serii.

Banały do ominięcia: przesadne kręcenie głową, które łamie charakter portretu; ten sam wzorzec dla wszystkich
postaci; wynik w pełnej rozdzielczości bez sprawdzenia kadru twarzy.

## Szybki start

```bash
bash $SKILL_DIR/scripts/liveportrait.sh portret.jpg wzorzec.mp4 wyniki
bash $SKILL_DIR/scripts/kontrola-wyniku.sh wyniki/portret--wzorzec.mp4 wzorzec.mp4
```

Skrypt `liveportrait.sh` używa `nice -n 10` i `timeout`. Szablon ruchu `<wzorzec>.pkl` powstaje obok nagrania
wzorcowego i można go podać zamiast filmu przy kolejnych zdjęciach, co oszczędza analizę wzorca.

## Czas

Zmierzone 10.10.2026 przy obciążonym serwerze: 25 klatek (1 s) w 34 s łącznie, 183 klatki (7,3 s) w 7 min 15 s.
Przybliżenie: 2–2,5 s na klatkę wzorca plus ok. 10 s startu. Zdjęcie jest kadrowane do kwadratu twarzy, więc
rozmiar zdjęcia ma mały wpływ na czas, a duży na rozmiar wyniku.

## Pułapki

- Bez `--flag-force-cpu` program próbuje użyć GPU. Skrypt paczki zawsze podaje oba przełączniki CPU.
- Szablon `<wzorzec>.pkl` powstaje w katalogu nagrania wzorcowego, nie w katalogu wyników; trzymaj wzorzec we
  własnym zapisywalnym katalogu.
- Wynik nie ma dźwięku z lektora. Gdy nagranie wzorcowe ma dźwięk, ścieżka audio zostaje wzorcowa; własny głos
  dołóż przez `ffmpeg` albo dopasuj usta programem `python-awatar-musetalk`.
- ONNX Runtime zajmuje wszystkie rdzenie niezależnie od `OMP_NUM_THREADS`; jeden przebieg naraz, wzorzec do 5 s.
- `--flag-eye-retargeting` i `--flag-lip-retargeting` autorzy oznaczają jako nierekomendowane.
- Zdjęcie bez wykrytej twarzy kończy się błędem; kadr z twarzą en face i bez zasłon.

## Kiedy inny program

| Zadanie | Program |
|---|---|
| głos steruje twarzą | `python-awatar-ditto`, `python-awatar-sadtalker` |
| ten sam przepływ szybciej (ONNX) | `python-awatar-fasterlp` |
| usta pod nowy lektor na filmie | `python-awatar-musetalk`, `python-awatar-latentsync`, `python-awatar-wav2lip` |
| montaż i nałożenie głosu | `ffmpeg` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/wzorzec-ruchu.md` | dobór i przygotowanie nagrania wzorcowego, szablony `.pkl`, opcje jakości |
| `scripts/liveportrait.sh` | uruchomienie animacji z opcjami CPU, nice i timeout |
| `scripts/kontrola-wyniku.sh` | sprawdzenie długości i rozdzielczości wyniku względem wzorca |

## Przepisy

### Środowisko na miejscu

```bash przepis
python-awatar-liveportrait -c "import onnxruntime, torch; print('torch', torch.__version__)"
test -d /danaco-nexus/danaco-programs/wideo/awatary/liveportrait/program/pretrained_weights && echo wagi-ok
# oczekiwane: torch 2.
# oczekiwane: wagi-ok
```

### Opcje programu

```bash przepis
python-awatar-liveportrait /danaco-nexus/danaco-programs/wideo/awatary/liveportrait/program/inference.py --help | grep -E 'flag-force-cpu|driving-option'
# oczekiwane: --flag-force-cpu
# oczekiwane: --driving-option
```

### Animacja zdjęcia ruchem z 0,6 s nagrania wzorcowego

```bash przepis
P=/danaco-nexus/danaco-programs/wideo/awatary
cp $P/ditto/program/example/image.png portret.png
ffmpeg -v error -y -i $P/liveportrait/program/assets/examples/driving/d12.mp4 -t 0.6 wzorzec.mp4
bash $SKILL_DIR/scripts/liveportrait.sh portret.png wzorzec.mp4 wyniki >/dev/null 2>&1
bash $SKILL_DIR/scripts/kontrola-wyniku.sh wyniki/portret--wzorzec.mp4 wzorzec.mp4
# oczekiwane: zgodne
# limit: 600
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-awatar-liveportrait` · danaco-id-1159 · plik `SKILL.md`
