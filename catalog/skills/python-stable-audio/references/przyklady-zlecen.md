---
skill: python-stable-audio
danaco-id: danaco-id-0528
program: python-stable-audio
plik: references/przyklady-zlecen.md
temat: "Rozpracowane przykłady zleceń: podkład pod lektora, pętla do aplikacji, rodzina efektów interfejsu — od koncepcji do pliku z liczbami"
---

# Rozpracowane przykłady zleceń

## Kiedy czytać ten plik

Czytaj, gdy chcesz zobaczyć całą pętlę na realnym zleceniu: koncepcja, opis, miary, decyzja, mastering. Liczby pochodzą z
pomiarów 11.10.2026 na tym serwerze (ziarno 1, surowe wyniki `small-music` i `small-sfx`, 8 kroków, cfg 1).

## Przykład 1. Podkład pod lektora filmu instruktażowego

**Zlecenie:** film instruktażowy 2,5 min z lektorem; muzyka ma być prawie niezauważona, ale nie jak winda.

**Koncepcja.** Rdzeń: „spokojna pewność”. Podkład nie ma melodii, która konkuruje ze zdaniem, ma za to ruch harmoniczny,
który podtrzymuje uwagę. Banał do ominięcia: „relaxing background music”. Opis wzorcowy: `corporate underscore for narration,
soft felt piano, light airy pad, sparse, 70 BPM, quiet, leaves room for a voice`.

**Pułapka zmierzona na tym serwerze.** Dwa surowe podkłady 8 s pod to samo zdanie lektora (2,6 s) i miks `podklad-pod-mowe.py`:

| Podkład | CE | PQ | CLAP do kierunku | `mowa_proc` | Miks: odstęp mowa–podkład | Miks: LUFS / TP |
|---|---|---|---|---|---|---|
| ogólny „relaxing background music” | 7,83 | 8,43 | 0,295 | 66,9% | 15,5 dB | −16,0 / −1,24 |
| lo-fi z Rhodes i szczotkami | 7,08 | 7,04 | 0,597 | 45,7% | 14,2 dB | −16,0 / −2,23 |

Ocena estetyki wskazałaby podkład ogólny. Odrzucasz go przez `mowa_proc` powyżej progu 55% (energia w paśmie 250 Hz–4 kHz,
w którym siedzi mowa) i słabe dopasowanie do kierunku. Skrypt miksu **sam dopasowuje poziom** i oba miksy przechodzą próg
12 dB (ZGODNY), ale podkład z dużą energią w paśmie mowy musi zostać ściszony mocniej, więc w pauzach lektora brzmi ubogo.

**Decyzja:** generujesz kierunek z wzorcowego opisu pod lektora (`sparse`, `quiet`, 70 BPM), mierzysz `mowa_proc` ≤ 40%
i dopiero wtedy miksujesz: `python-dzwiek scripts/podklad-pod-mowe.py podklad.wav lektor.wav miks.wav`, cel −16 LUFS.
Podkład krótszy niż lektor z wybrzmieniem zapętlasz najpierw `petla.py`.

**Czego uczy przykład:** (1) wyższa ocena Audiobox nie wybiera podkładu pod mowę; (2) odstęp mowa–podkład mierzysz w oknach
z mową po masteringu, nie oceniasz na słuch; (3) opis wzorcowy pod lektora nie był w tej sesji generowany, więc jego
`mowa_proc` zmierz sam.

## Przykład 2. Pętla do ekranu oczekiwania aplikacji

**Zlecenie:** ekran oczekiwania aplikacji do rezerwacji; dźwięk ma obniżać napięcie, grać w pętli kilkadziesiąt razy w minucie
i nie męczyć.

**Koncepcja.** Rdzeń: „oddech w kolejce” — tekstura bez melodii, którą da się zanucić. Złoże: kolejka to czekanie, czekanie to
puls bez celu: lo-fi, miękkie Rhodes, szczotki, trzask winylu jako ciepło. Banał do ominięcia: „chill ambient” z padem bez rytmu,
który po trzech powtórzeniach brzmi jak awaria. Tempo 80 BPM: takt 3 s, pętla 2 takty = 6 s.

**Opis:** `lo-fi hip hop, mellow Rhodes piano, soft vinyl crackle, brushed drums, warm, relaxed, 80 BPM, A minor, spacious mix`,
8 s (6 s pętli + zapas), ziarno 1.

**Miary surowego pliku** (`ocena-wariantow.sh`): CE 7,08, CU 7,77, PQ 7,04 (spadek z powodu zamierzonego trzasku winylu),
CLAP 0,583, tempo 81 BPM (zamówione 80), głośność −20,6 LUFS, `cisza_konca_s` 0,65: model **wyciszył ostatnie 0,65 s**,
więc plik ma wybrzmienie, którego pętla nie może mieć; `szew_poziom_db` 60 dB potwierdza różnicę poziomu na styku.

**Decyzja:** wariant przechodzi (CLAP ≥ 0,3, tempo w ±5%). Surowy plik nie nadaje się do zapętlenia: wycinek 8 s daje
skok na szwie 2,8 przy fadzie końcowym i 60 dB różnicy poziomu.

**Zszycie** (`petla.py --bpm 80 --takty 2`): start wybrany w głośnej części (0,13 s), długość 6,000 s, skok na szwie
**przed 50,3, po 0,8**, różnica poziomu 1,4 dB, tempo 80 BPM. Pętlę jednotaktową (3 s, `--takty 1`) skrypt też zszył
(skok 18,9 → 1,5), ale różnica poziomu 7,5 dB na styku przekracza próg ±2 dB: jeden takt tej muzyki ma zbyt różne
początek i koniec, więc dwa takty są właściwą długością.

**Dostawa:** `dostawa.sh petla.wav siec petla-siec.wav ogg` (−14 LUFS, Ogg Vorbis, bo MP3 dodaje ciszę na początku i
psuje pętlę).

**Czego uczy przykład:** (1) ocena Audiobox nie widzi szwu ani wybrzmienia: `cisza_konca_s` i szew mierzysz osobno;
(2) PQ poniżej 7,5 przy zamierzonym szumie jest dopuszczalne i porównujesz je tylko z wariantami o tej samej fakturze;
(3) długość pętli wynika ze zmierzonego tempa i z tego, czy pętla „oddycha” równo na styku, nie z samej arytmetyki taktów.

## Przykład 3. Dwa dźwięki interfejsu: kliknięcie i powiadomienie

**Zlecenie:** aplikacja do rezerwacji; kliknięcie przycisku i dzwonek potwierdzenia, jedna rodzina barwy (szkło i metal, bez
pogłosu).

**Opisy (`small-sfx`, 2 s, ziarno 1):** `soft UI button click, short, clean, dry` oraz `notification chime, two ascending bell
tones, clean, short`.

| Surowy plik | CE | PQ | CLAP | LUFS | `cisza_konca_s` | `gory_proc` | Po `dostawa.sh efekt-ui` |
|---|---|---|---|---|---|---|---|
| kliknięcie | 3,92 | 7,99 | 0,303 | −28,5 | 0,45 | 1,5 | 1,62 s, szczyt −3 dBFS, TP −2,99, ogon zero |
| dzwonek | 4,14 | 7,71 | 0,181 | −21,9 | 1,20 | 95,0 | 1,02 s, TP −2,89, ogon 0,05 s |

**Ocena.** CE (zawartość) jest niskie z natury krótkich dźwięków, więc nie służy do wyboru; PQ 7,7–8,0 mówi o czystości.
Dzwonek ma CLAP 0,181, poniżej progu 0,2: model dał dzwoneczek, ale bez wyraźnego „dwóch rosnących tonów”; przy takim wyniku
generujesz kolejne ziarna, zamiast poprawiać plik. Surowe pliki mają ciszę na końcu (0,45 i 1,2 s) i nie nadają się do
natychmiastowej odpowiedzi interfejsu; `dostawa.sh` przycina je do 1,6 s i 1,0 s, ale to nadal za długo dla kliknięcia
(kryterium: efekt interfejsu do 2 s, zwykle 0,15–0,4 s), więc kliknięcie zamawiasz od razu na 1 s i tniesz do zdarzenia.

**Czego uczy przykład:** (1) efekt oceniasz CLAP, ogonem i szczytem, nie CE; (2) dźwięk interfejsu zawsze przechodzi
przycięcie i kontrolę brzegów próbek; (3) rodzinę dźwięków spinasz wspólną barwą w opisie, a nie obróbką po fakcie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-stable-audio` · danaco-id-0528 · plik `references/przyklady-zlecen.md`
