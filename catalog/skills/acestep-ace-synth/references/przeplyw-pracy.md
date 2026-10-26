---
skill: acestep-ace-synth
danaco-id: danaco-id-0477
program: acestep-ace-synth
plik: references/przeplyw-pracy.md
temat: "Przepływ pracy od zlecenia do utworu w celu dostawy, decyzje na rozwidleniach i integracje"
---

# Przepływ pracy: od zlecenia do utworu w celu dostawy

## Kiedy czytać ten plik

Czytaj, gdy planujesz kolejność kroków, wybierasz model lub silnik albo łączysz utwór z lektorem i filmem.

Siedem kroków. Pierwsze trzy kosztują minuty pracy głowy, następne generowanie. Kolejność jest ważna: pełny utwór robisz
dopiero z wybranego wariantu, bo koszt rośnie z długością.

| Krok | Co robisz | Wynik | Budżet |
|---|---|---|---|
| 1. Koncepcja | `koncepcja-brzmienia.md`: rdzeń, złoża, trzy kierunki, test | `karta-brzmienia.yaml` | bez serwera |
| 2. Caption i tekst | `tagi-i-tekst.md`: opis po angielsku, `bpm`, `keyscale`, tekst z sekcjami | plik `warianty.tsv` | bez serwera |
| 3. Warianty krótkie | `scripts/seria-wariantow.sh warianty.tsv w` — 10–20 s, po jednym wariancie na kierunek, potem drugie ziarno wybranego | `w/*.wav`, `w/czasy.tsv` | patrz `pomiary.md` |
| 4. Miary | `scripts/ocena-wariantow.sh w/` — Audiobox, LUFS, true peak, widmo, cisza na końcu | `miary.tsv` | ok. pół minuty |
| 5. Odsłuch przez miary | tabela progów w `kryteria-jakosci.md` odsiewa; resztę oceniasz sam z liczb i opisu kierunku | wybór jednego wariantu z uzasadnieniem | |
| 6. Pełny utwór | te same ziarna i opis, `duration` docelowe, model `turbo` albo `xl-turbo`; poprawki odcinków repaintem | `utwor.wav` | patrz `pomiary.md` |
| 7. Mastering | `scripts/dostawa.sh utwor.wav siec` albo `film` | `utwor-master.wav`, ZGODNY | kilka sekund |

## Decyzje na rozwidleniach

- **Czy w ogóle ACE-Step?** Wokal, piosenka, utwór z formą (zwrotka, refren, wybrzmienie): tak. Instrumentalne tło, pętla,
  efekt: `python-stable-audio` — w pomiarze na tych samych opisach dał lepszą ocenę (`pomiary.md`) i generuje szybciej. Dokładna,
  powtarzalna melodia: nuty (`musescore`, `lilypond`, `sfizz_render`).
- **Ile wariantów.** Minimum trzy kierunki po jednym ziarnie. Gdy żaden nie przechodzi progów z `kryteria-jakosci.md`, wracasz do
  koncepcji (krok 1), nie dokładasz ziaren. Gdy przechodzi jeden, dokładasz mu 2 ziarna (ten sam opis, `seed` i `lm_seed` równe sobie).
- **Model DiT.** `acestep-v15-turbo` (8 kroków) do wariantów i zwykle do finału. Warianty `xl-*` i `sft` wolniejsze; sprawdź je
  na jednym wariancie, zanim zdecydujesz, że warto (`turbo` ma 8 kroków, pozostałe zwykle 50, więc czas rośnie wielokrotnie).
- **Etap LM.** `1.7B` domyślnie; `4B` tylko gdy kody wychodzą niespójne z opisem (zmiana tempa, gatunku). Zawsze `use_cot_caption: false`.
- **Poprawka zamiast powtórki.** Jeden zły takt lub wers pełnego utworu to repaint tego odcinka (SKILL.md), nie nowe losowanie całości.

## Pełny utwór: co się zmienia po przejściu z wariantu

1. Tekst rozszerzasz do `[verse]` i `[chorus]` w proporcji do długości (30–60 s na zwrotkę z refrenem).
2. Sprawdzasz, że struktura z karty brzmienia ma swoje miejsce: narastanie nie zaczyna się od pierwszej sekundy.
3. Dłuższy plik liczy się dłużej niż wariant krótki, a DiT i VAE rosną z długością: plan czasu z `czasy.tsv`.
4. Zakończenie: `cisza_konca_s` w `miary.tsv`. W pomiarze model kończył muzykę po 5–6 s przy `duration` 8 s, zostawiając 1,5–2,8 s ciszy; zadawaj `duration` z zapasem, obcinaj ciszę (`sox … trim`) albo poprawiaj koniec repaintem lub fade'em `ffmpeg`.

## Integracje

| Zadanie wokół utworu | Program |
|---|---|
| lektor lub dubbing pod muzykę | `python-lektor-voxcpm`; podkład pod głos: `-22 LUFS`, `scripts/dostawa.sh utwor.wav podklad` |
| film z tą muzyką, montaż na takty | `hyperframes`, `ffmpeg`; początki taktów: `python-dzwiek` (beat_this) |
| pętle, tła, efekty | `python-stable-audio` |
| usługa HTTP, seria zamówień bez ponownego ładowania modeli | `acestep-ace-server` |
| opis istniejącego nagrania (tempo, tonacja, tekst) | `acestep-ace-understand` |
| głośność gotowego pliku bez kodu | `ffmpeg-normalize` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `acestep-ace-synth` · danaco-id-0477 · plik `references/przeplyw-pracy.md`
