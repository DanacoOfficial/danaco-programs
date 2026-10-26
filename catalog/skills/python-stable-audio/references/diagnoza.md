---
skill: python-stable-audio
danaco-id: danaco-id-0528
program: python-stable-audio
plik: references/diagnoza.md
temat: "Diagnoza: objaw, przyczyna, naprawa przy generowaniu, ocenie, pętli, przeróbce i masteringu"
---

# Diagnoza

## Kiedy czytać ten plik

Czytaj, gdy program zwraca błąd, wynik brzmi źle albo miara odbiega od progu z `references/kryteria-jakosci.md`.

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `LocalEntryNotFoundError` przy starcie modelu | wywołanie z pominięciem nakładki (`stable-audio`, własny `python`), inny `HF_HUB_CACHE` | wołaj `python-stable-audio`; nakładka ustawia `HF_HUB_CACHE` na modele muzyki |
| model „medium” nie znaleziony | domyślny `--model` to `medium`, którego na dysku nie ma | `--model small-music` albo `small-sfx` |
| generowanie trwa wiele minut | domyślne `--duration` 120 s albo przeciążony serwer | krótki `--duration`; sprawdź obciążenie; przez kolejkę ciężkich prób |
| `No module named 'flash_attn'` | ostrzeżenie, nie błąd | ignoruj; pasek postępu idzie na stderr |
| `soxi` ostrzega o nagłówku WAV | WAV 32-bit float bez rozszerzonego nagłówka | przekoduj `ffmpeg -c:a pcm_s24le` albo `dostawa.sh` (zapis 24-bit) |
| wynik jest szumem, bez muzyki | opis zbyt ogólny albo cfg > 1 | konkretny opis po angielsku, cfg 1, inne ziarno |
| dźwięk „wodny”, świergot w wysokich tonach | artefakt dyfuzji, najczęściej przy ambientowych padach | inne ziarno; opis z instrumentem o ostrym ataku (piano, pluck); filtr dolnoprzepustowy 12–14 kHz (`sox … lowpass 13000`) |
| mamrotanie przypominające głos | w opisie „vocal”, „choir”, „singing”, „voice” | usuń te słowa; piosenka: `acestep-ace-synth` |
| tempo inne niż zamówione | model nie liczy BPM | zmierz `tempo_bpm`; zmień słowa o rytmie („four on the floor”, „slow ballad”); `rubberband-r3` na gotowym pliku (do 5–6%) |
| `tempo_bpm` zmierzone dwa razy większe lub mniejsze | błąd oktawy detektora tempa | podziel lub pomnóż przez 2; sprawdź po rytmie uderzeń, nie po liczbie |
| `tempo_bpm` = 0 | brak pulsu (pad, ambient) albo plik krótszy niż 1 s | oczekiwane dla materiału bez rytmu |
| klik na szwie pętli | surowy wycinek, bez zszycia | `scripts/petla.py`; zamówienie o 3 s więcej |
| pętla „zaczyna od nowa” | w nagraniu jest wejście lub wybrzmienie | opis bez „intro”, „outro”, „build”; start wybrany przez `petla.py` |
| koniec dżingla urwany | opis bez zakończenia | „ends on a final chord”; wygaszenie `dostawa.sh … dzingiel` |
| efekt ma ciszę z przodu i dodatkowe zdarzenia | model dopełnia plik do zadanej długości | `--duration` bliżej długości zdarzenia; przytnięcie `dostawa.sh … efekt-ui` |
| trzask na początku efektu | pierwsza próbka różna od zera | `dostawa.sh … efekt-ui` (wejście 2 ms, składowa stała) |
| `--init-audio` nie zmienia stylu | poziom szumu za niski | 0,7 dla nowego stylu z tym samym rytmem; 0,9 prawie nowy utwór |
| `--init-audio` gubi rytm źródła | poziom szumu za wysoki | 0,5–0,6; ten sam rytm zostaje do ok. 0,7 |
| przedłużenie ma słyszalny szew | granica okna nie na początku taktu albo inny opis | okno od początku taktu; ten sam opis co w źródle; `roznica.py` pokaże, czy źródło poza oknem zostało |
| przeróbka zmienia całe nagranie przy wypełnieniu | źródło było kodowane stratnie | źródło jako WAV bez kodowania |
| `dostawa.sh` NIEZGODNY: głośność poza celem | materiał bardzo dynamiczny lub rzadki; limiter nie dociąga bez przekroczenia sufitu | wybierz wariant o mniejszej dynamice albo cel własny `LUFS,SUFIT` o 1–2 LU niższy |
| `dostawa.sh` NIEZGODNY: trzask na brzegu pliku | efekt przycięty w głośnym miejscu | wydłuż ciszę przed i po (generuj dłuższy plik), powtórz |
| `podklad-pod-mowe.py`: podkład krótszy niż lektor | zbyt krótki podkład | zapętl (`petla.py`) albo przedłuż (`--inpaint-audio`) |
| `podklad-pod-mowe.py`: odstęp poniżej 12 dB | podkład ma energię w paśmie mowy | rzadszy podkład w opisie; `--odstep 18`; wariant z mniejszym `mowa_proc` |
| Audiobox PQ niski przy dobrym CLAP | artefakty dyfuzji lub przester | inne ziarno; sprawdź `obciete` i `krawedz_hz` |
| CLAP niski przy dobrym PQ | opis nie pasuje do dźwięku | zmień opis albo cel oceny (CLAP porównuje z tekstem, który podajesz) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-stable-audio` · danaco-id-0528 · plik `references/diagnoza.md`
