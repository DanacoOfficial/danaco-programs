---
skill: aubio
danaco-id: danaco-id-0482
program: aubio
plik: references/subcommand-options.md
temat: "Podkomendy aubio i aubiocut: opcje, format wyjścia, dobór metody onsetu i wysokości dźwięku, różnice między nowym a starszym interfejsem"
---

# Podkomendy aubio: opcje i dobór metod

## Kiedy czytać ten plik

Czytaj go, gdy wynik analizy trzeba dostroić (za dużo lub za mało wykryć, niestabilna wysokość dźwięku, próg ciszy),
gdy nie wiadomo, którą metodę wybrać, albo gdy przechodzisz między `aubio <podkomenda>` a starszym `aubiocut`, które mają
różne nazwy flag. Opis wynika z prób na materiale syntetycznym z 28 września 2026 (aubio 0.4.9) i z prób na muzyce z
2 października 2026.

## Spis treści

1. Dwa interfejsy jednego silnika
2. Opcje wspólne
3. onset
4. tempo i beat
5. pitch
6. notes
7. quiet
8. mfcc i melbands
9. aubiocut
10. Dobór metody w praktyce

## 1. Dwa interfejsy jednego silnika

Program `aubio` to jedno polecenie z podkomendami (`onset`, `pitch`, `beat`, `tempo`, `notes`, `mfcc`, `melbands`, `quiet`,
`cut`) napisane w Pythonie nad biblioteką `libaubio`. Obok niego zainstalowane są starsze osobne programy: `aubioonset`,
`aubiopitch`, `aubiotrack`, `aubioquiet`, `aubionotes`, `aubiocut` i `aubiomfcc`. Liczą tym samym silnikiem, więc dają te same
wyniki dla tych samych parametrów, ale mają własną składnię flag. Ten skill opisuje nowszy interfejs `aubio <podkomenda>`;
wyjątkiem jest cięcie plików, które robi wyłącznie `aubiocut`.

Podkomenda `aubio cut` służy tylko do wykrywania punktów cięcia (te same dane co `aubio onset`). Zapis wycinków do plików
wykonuje `aubiocut` z flagą `-c`.

## 2. Opcje wspólne

| Opcja | Znaczenie |
|---|---|
| `-i`, `--input PLIK` | plik wejściowy; plik można też podać jako argument pozycyjny |
| `-r`, `--samplerate` | wymuszenie innej częstotliwości próbkowania niż natywna pliku |
| `-H`, `--hopsize` | krok okna analizy; mniejszy daje więcej punktów danych i wolniejszą pracę |
| `-B`, `--bufsize` | rozmiar okna analizy |
| `-T`, `--time-format` | jednostka znaczników czasu: `samples`, `ms`, `seconds` (domyślnie sekundy) |

Wejściem jest plik czytany przez bibliotekę audio; WAV działa zawsze. Dla innych formatów najpierw zamień plik na WAV
programem do konwersji dźwięku (na przykład `sox` lub `ffmpeg`).

## 3. onset

Wykrywa początki dźwięków. Wynik to znaczniki czasu w sekundach, po jednym w wierszu.

| Opcja | Znaczenie |
|---|---|
| `-m`, `--method` | metoda: `default`, `energy`, `hfc`, `complex`, `phase`, `specdiff`, `kl`, `mkl`, `specflux` |
| `-t`, `--threshold` | czułość; niższy próg daje więcej wykryć, także fałszywych |
| `-s`, `--silence` | próg ciszy w dB, poniżej którego nic nie jest wykrywane |
| `-M`, `--minioi` | minimalny odstęp między wykryciami; filtr przeciw drganiom |

Na materiale z ośmioma kliknięciami co 0,5 s metoda domyślna dała osiem znaczników (od 0,000000 do 3,493401), a `hfc`
z progiem 0,3 te same osiem zdarzeń z minimalnie innymi czasami (0,492109 zamiast 0,492336). Metoda wpływa więc na
precyzję znacznika, nie tylko na liczbę wykryć.

## 4. tempo i beat

`aubio tempo` wypisuje jedną liczbę, na przykład `120.74 bpm (uncertain)`. Napis `(uncertain)` informuje o niskiej pewności
estymacji, szczególnie na krótkim materiale; liczbę traktuj wtedy jako przybliżoną i analizuj cały utwór, nie fragment.

`aubio beat` wypisuje znaczniki uderzeń. Algorytm śledzenia potrzebuje kilku pierwszych cykli na „rozpędzenie się”: w pliku
czterosekundowym pierwszy znacznik pojawił się dopiero po około 1,5 s i było ich pięć z ośmiu możliwych. To faza rozruchu,
a nie pominięcie danych. Na pełnym utworze efekt ma proporcjonalnie mniejsze znaczenie.

## 5. pitch

Wypisuje pary: czas i wysokość dźwięku w kolejnych ramkach.

| Opcja | Znaczenie |
|---|---|
| `-m`, `--method` | metoda: `default`, `yinfft`, `yin`, `mcomb`, `fcomb`, `schmitt` |
| `-u`, `--pitch-unit` | jednostka: `Hz`, `midi`, `bin`, `cent` |

Czysty ton 440 Hz: metoda domyślna zaczęła od 463,751678 Hz i po około 40 ms ustabilizowała się przy 440,76 Hz. Metoda `yin`
zaczęła niestabilnie (57,46; 86,22; 172,60), a w czwartej ramce dała 88200,000000, czyli dwukrotność częstotliwości
próbkowania pliku testowego (44100 Hz); dopiero od około 23 ms jest stabilna (441,80 i 441,00). Z `-u midi` ten sam ton
ustabilizował się przy około 69,07, a MIDI 69 to A4, czyli 440 Hz. Dlatego odrzucaj lub wygładzaj kilka pierwszych ramek
i nie bierz pierwszej ramki za reprezentatywną.

## 6. notes

Transkrybuje materiał jednogłosowy do nut. Podkomenda nie ma własnych flag metody: łączy wykrywanie onsetów i wysokości.
Wynik to trójki: numer MIDI, czas początku nuty, czas końca nuty. Dla trzech tonów (C4, E4, G4 po 0,3 s) wyszły numery
60, 64 i 67, każdy z przedziałem czasu zgodnym z plikiem; przed pierwszą nutą i po ostatniej pojawiają się też pojedyncze
znaczniki czasu. Akordy i polifonia dają przypadkowe wysokości, a wynik nie zgłasza tego jako ograniczenia.

## 7. quiet

Opcja `-s`, `--silence` (próg w dB) jest jedynym istotnym parametrem. Wynik to znacznik `NOISY: CZAS` przy pierwszym
przejściu z ciszy do dźwięku powyżej progu. Na pliku z sekundą cichego i sekundą głośnego dźwięku próg `-20` dał
`NOISY: 0.998458` (granica zaprojektowana na 1,0 s), a bardziej liberalny próg `-30` dał `NOISY: 0.000000`: cały plik uznany za
głośny. Zawsze kalibruj próg na próbce reprezentatywnej dla realnego materiału.

## 8. mfcc i melbands

`aubio mfcc` wypisuje 13 współczynników na ramkę (na przykład `-11.94 5.40 0.67 ...`). To wektor cech do dalszego
przetwarzania, na przykład porównania barwy dwóch nagrań odległością euklidesową, a nie wartości do oceny „na oko”.

`aubio melbands` wypisuje 40 energii w pasmach melowych na ramkę. Dla czystego tonu 440 Hz szczyt wypadł w pasmach o indeksach
od 2 do 5 (wartości 0,66; 0,82; 0,81; 0,59), a reszta pasm była bliska zeru. Różnica względem `mfcc`: `melbands` daje energie
surowe, łatwe do interpretacji („gdzie jest energia”), a `mfcc` stosuje dodatkowo transformatę kosinusową i jest standardowym
wejściem klasyfikatorów.

## 9. aubiocut

| Opcja | Znaczenie |
|---|---|
| `-i` | plik wejściowy |
| `-o` | katalog na wycinki |
| `-c`, `--cut` | **zapis wycinków do plików**; bez niej program tylko wypisuje znaczniki |
| `-O`, `--onset-method` | metoda onsetu (odpowiednik `-m` w `aubio onset`, ale inna litera) |
| `-t`, `--threshold` | czułość |
| `-b`, `--beat` | tnij według uderzeń zamiast onsetów |
| `--cut-every-nslices`, `--cut-until-nslices` | grupowanie kilku wykryć w jeden większy wycinek |

Bez `-c` program wypisuje `found 8 timestamps...` i kończy bez błędu, ale katalog wyjściowy zostaje pusty. Z `-c` dodatkowo
pojawia się `created 8 slices from klikniecia.wav`, a pliki mają nazwy w postaci `ORYGINAL_ZNACZNIKCZASU.wav`, na przykład
`klikniecia_0000.492109.wav`. Po cięciu zawsze sprawdź zawartość katalogu, a nie tylko tekst `created N slices`.

Pomyłka flagi kończy się błędem `unrecognized arguments`, który obejmuje także nazwę pliku: `-O` jest flagą `aubiocut`, a w
`aubio onset` i `aubio pitch` metodę wybiera `-m`.

## 10. Dobór metody w praktyce

Zacznij od metody domyślnej: na prostym materiale tonalnym dała czystszy i szybciej stabilizujący się wynik niż `yin`.
Alternatywy wybieraj dopiero, gdy domyślna zawodzi na konkretnym materiale.

| Materiał | Onset | Pitch |
|---|---|---|
| perkusja, klaśnięcia, wyraźne ataki | `hfc` reaguje na nagłe zmiany energii w wysokich częstotliwościach | domyślna |
| melodia, materiał tonalny | `complex` lub `phase`, bo zmiany fazy niosą informację o nowym zdarzeniu | `yinfft` jako pierwsza alternatywa |
| miks wielu instrumentów | `specflux`, `kl`, `mkl`, bo liczy się zmiana kształtu widma | testuj kilka metod |
| niska częstotliwość podstawowa, regularna fala | — | `mcomb`, `fcomb`, `schmitt` dopiero po nieudanych próbach |

`yinfft` liczy wariant YIN w dziedzinie częstotliwości i bywa szybszy od `yin` przy podobnej dokładności. Reguła ogólna:
przetestuj kilka metod na własnym materiale zamiast zakładać, która będzie najlepsza.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `aubio` · danaco-id-0482 · plik `references/subcommand-options.md`
