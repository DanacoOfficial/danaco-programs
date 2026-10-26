---
skill: python-stable-audio
danaco-id: danaco-id-0528
program: python-stable-audio
plik: references/integracje.md
temat: "Współpraca z innymi programami serwera: piosenka, lektor, film, głośność, odszumianie, dźwięki deterministyczne i gotowe nagrania"
---

# Integracje: potok z innymi programami

## Kiedy czytać ten plik

Czytaj, gdy dźwięk z modelu ma trafić do filmu, miksu z lektorem, aplikacji albo gdy zadanie wychodzi poza muzykę
instrumentalną i efekty. Ta paczka odsyła do innych i nie powtarza ich przepisów.

## Które narzędzie do jakiego dźwięku

| Potrzeba | Program | Dlaczego |
|---|---|---|
| podkład instrumentalny, pętla, dżingiel, efekt z opisu | `python-stable-audio` | w pomiarze 10.10.2026 PQ 8,22–8,40 i CE 7,73–7,86 wobec 7,60–7,83 i 4,11–6,11 u ACE-Step na tych samych opisach instrumentalnych |
| piosenka z wokalem i tekstem, utwór z formą (wstęp, zwrotka, refren) | `acestep-ace-synth` (paczka wiodąca, ocena i mastering z tego samego wzoru) | Stable Audio nie śpiewa; „vocals” daje mamrotanie bez słów |
| lektor, mowa | `python-lektor-voxcpm`; szkic: `piper` | podkład pod lektora wycenia się razem z lektorem |
| dokładna melodia, nuty, instrumenty z partytury | `fluidsynth`, `sfizz_render`, `musescore`, `lilypond` | model nie gwarantuje nut |
| dźwięk identyczny przy każdym użyciu (dzwonek marki, sygnał systemowy) | `python-dawdreamer`, `csound` | model daje wariacje, nie powtórki |
| gotowy nagrany efekt (prawdziwe drzwi, tłum, krok) | `freesound` | prawdziwe nagranie bywa lepsze niż syntezowane |
| zmiana tempa i wysokości gotowego pliku | `rubberband-r3` | gdy opis nie dał oczekiwanego tempa |

## Z lektorem

1. Zleć lektora `python-lektor-voxcpm` (opis głosu, warianty, ocena, dostawa) i poznaj długość nagrania.
2. Podkład zamów o długości lektor + 4 s (2 s wejścia i 2 s wybrzmienia) albo o długości pętli; opis „sparse, quiet, soft piano,
   airy pad, no melody” z koncepcją z `references/koncepcja-brzmienia.md`.
3. Miks i miejsce na głos: `scripts/podklad-pod-mowe.py` (odstęp mowa–podkład mierzony). Lektor w paczce lektora jest
   masterowany do −16 LUFS (sieć); podkład sam do −16 LUFS (`podklad`) służy tylko jako plik wejściowy miksu.
4. Rozbudowany miks wielu ścieżek w filmie (ducking na wielu ścieżkach, efekty na torze) prowadzi `hyperframes-audio` i `ffmpeg`.

## Z filmem

- Tempo jest rytmem montażu: cięcia na początki taktów. Takt = 4 × 60 / tempo (zmierzone `tempo_bpm`, nie zamówione).
  Początki taktów gotowego pliku wyznacza `python-dzwiek` (przepis beat_this w jego paczce); montaż prowadzą `hyperframes`
  i `ffmpeg`.
- Długość pod scenę: zamów podkład o długości całkowitej wielokrotności taktu, potem przytnij do sceny `ffmpeg` z wygaszeniem
  1–2 s. Dopasowanie długości bez ponownego generowania: `rubberband-r3`, zmiana tempa o najwyżej 5–6%, bo powyżej słychać
  artefakty.
- Częstotliwość: wideo 48 kHz (`dostawa.py … --sr 48000`).

## Ocena

| Zadanie | Program | Uwaga |
|---|---|---|
| estetyka (CE, CU, PC, PQ) | `audiobox-aesthetics` | porównuj warianty tego samego zastosowania; między muzyką a efektem średnie nie są porównywalne |
| zgodność z opisem | `scripts/clap.py` (model CLAP w tym samym środowisku) | 0,3–0,6 dobra zgodność, poniżej 0,2 słaba |
| głośność, true peak, widmo, tempo, szew | `scripts/miary.py` (środowisko `python-dzwiek`) | jedno wywołanie, tabela TSV |

## Głośność i czystość

- Mastering do celu: `scripts/dostawa.sh` (limiter z kontrolą true peak). Głośność wsadowa bez kodu: `ffmpeg-normalize`
  (`-t -14 -ar 44100`), ale bez kontroli true peak po limiterze i bez przycinania ciszy.
- Odszumianie: dźwięki z modelu zwykle nie mają szumu tła; jeśli w opisie jest „vinyl crackle”, „tape hiss”, to szum jest
  zamierzony. Szum niezamierzony na efektach (szum cyfrowy w ciszy) usuwa `deep-filter`; zwykle lepiej przyciąć ciszę.
- Rozdzielanie ścieżek gotowego miksu (osobno perkusja, bas) robią `demucs` i `audio-separator`; służy do przeróbki, gdy
  trzeba wyciąć jedną warstwę z wygenerowanego podkładu.

## Obraz i interfejs

Efekty interfejsu pasują do ruchu elementu: dźwięk potwierdzenia trwa krócej niż animacja, a kierunek wysokości zgadza się
z kierunkiem ruchu (w górę: otwarcie, w dół: zamknięcie). Animacje prowadzi `hyperframes` (GSAP), dźwięk jest osobnym
plikiem odtwarzanym przez aplikację.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-stable-audio` · danaco-id-0528 · plik `references/integracje.md`
