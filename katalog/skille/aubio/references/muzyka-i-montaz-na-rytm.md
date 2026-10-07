---
skill: aubio
danaco-id: danaco-id-0482
program: aubio
plik: references/muzyka-i-montaz-na-rytm.md
temat: "aubio na prawdziwej muzyce: porównanie tempa z innymi metodami, kontrola odsłuchowa uderzeń, onsety a uderzenia, montaż wideo na rytm"
---

# aubio na prawdziwej muzyce i montaż na rytm

## Kiedy czytać ten plik

Czytaj go, gdy analizujesz utwór, a nie sygnał testowy: katalogujesz tempo, dobierasz podkład, tniesz wideo w rytm muzyki
albo musisz ocenić, czy wynik `aubio tempo` i `aubio beat` można zaakceptować. Zawiera porównanie z innymi metodami,
procedurę kontroli odsłuchowej i przebieg montażu na rytm.

## Spis treści

1. Porównanie z innymi metodami
2. Wnioski z porównania
3. Kontrola odsłuchowa uderzeń
4. Uderzenia czy onsety
5. Przebieg montażu na rytm
6. Dobór podkładu do tempa materiału
7. Granice stosowania

## 1. Porównanie z innymi metodami

Na sześćdziesięciosekundowych fragmentach pięciu utworów Kevina MacLeoda (licencja CC BY, sprawdzone 2 października 2026)
porównano tempo z `aubio tempo`, `aubio beat`, biblioteką essentia (`RhythmExtractor2013`) i siecią `beat_this` z programu
`python-dzwiek`. Kolumna F to zgodność uderzeń `aubio` z uderzeniami `beat_this` przy tolerancji 70 ms (1 oznacza
identyczne).

| Utwór (charakter) | beat_this | aubio tempo | aubio beat | essentia | F |
|---|---|---|---|---|---|
| Cloud Dancer (pop, elektronika 4/4) | 107,1 | 106,4 | 108,1 | 107,0 | 0,96 |
| Werq (taneczny) | 125,0 | 125,1 | 126,7 | 125,0 | 0,99 |
| Spy Groove (funk) | 115,4 | 114,4 | 116,6 | 114,9 | 0,96 |
| Slow Jam (swing, synkopy) | 142,9 | 147,6 | 152,5 | 150,0 | 0,81 |
| Feather Waltz (walc 3/4, rubato) | 48,8 | 132,8 | 134,0 | 117,6 | 0,18 |

Licencja CC BY wymaga podania autora, gdy nagrania trafią do publicznego użycia.

## 2. Wnioski z porównania

- Muzyka z wyraźnym rytmem 4/4: `aubio` zgadza się z siecią neuronową (F od 0,96 do 0,99, tempo w granicach 1 BPM).
  Wystarcza do montażu na rytm i katalogowania BPM, a przy tym jest najszybsze, bo nie ładuje modelu.
- Swing i synkopy: rozbieżność między metodami wynosi 5–10 BPM.
- Metrum 3/4 i rubato: każda metoda podała co innego (49, 118, 133). Tempo takiego utworu nie jest faktem z jednej komendy.
- Tempo z mediany odstępów `aubio beat` jest stabilniejsze niż etykieta `aubio tempo` na krótkich fragmentach. Liczy je
  `scripts/tempo-z-uderzen.py`.
- Liczbę w okolicy 60–80 i 120–160 sprawdzaj pod kątem pomyłki o czynnik 2; skrypt `tempo-z-uderzen.py` wypisuje
  obie alternatywy.

## 3. Kontrola odsłuchowa uderzeń

Wynik automatyczny sprawdza ucho. Nałóż kliknięcia na muzykę i odsłuchaj albo przekaż człowiekowi:

```bash
aubio beat utwor.wav > uderzenia.txt
python-dzwiek $SKILL_DIR/scripts/klik.py utwor.wav uderzenia.txt kontrola.wav
```

Skrypt wypisuje liczbę nałożonych kliknięć. Kliknięcia powinny wypadać na stopie lub werblu. Kliknięcia „pływające”
względem muzyki oznaczają złe tempo lub rozjechane uderzenia. Skrypt wymaga środowiska z `numpy` i `soundfile`, które ma
program `python-dzwiek`.

## 4. Uderzenia czy onsety

Na tanecznym utworze `aubio onset` dał 308 zdarzeń na minutę, bo reaguje na każdy dźwięk, w tym hi-hat. Z progiem
`-t 0.6` było ich 259. Dlatego:

| Cel | Użyj |
|---|---|
| cięcia montażowe wideo | uderzenia (`aubio beat`) albo początki taktów (`beat_this`) |
| efekt zsynchronizowany z każdym dźwiękiem | onsety (`aubio onset`) |
| katalogowanie tempa | mediana odstępów `aubio beat` |

## 5. Przebieg montażu na rytm

1. Zamień ścieżkę dźwiękową na WAV, jeśli jest w innym formacie.
2. Wykonaj `aubio beat utwor.wav > uderzenia.txt` na pełnym utworze, nie na fragmencie. Algorytm potrzebuje rozruchu,
   więc pierwsze sekundy mogą nie mieć znaczników.
3. Policz tempo: `python3 $SKILL_DIR/scripts/tempo-z-uderzen.py uderzenia.txt`. Sprawdź czynnik 2.
4. Sprawdź uderzenia odsłuchowo (punkt 3).
5. Wyznacz odcinki: `python3 $SKILL_DIR/scripts/odcinki-z-znacznikow.py uderzenia.txt --co 4 --dlugosc 180`
   wypisuje pary `początek koniec` co czwarte uderzenie, z ostatnim odcinkiem do końca materiału (180 s w przykładzie).
6. Przekaż odcinki programowi do montażu wideo (na przykład `ffmpeg`, cięcie po czasie początku i końca).
7. W raporcie podaj tempo, liczbę uderzeń, rozrzut odstępów i wynik kontroli odsłuchowej.

## 6. Dobór podkładu do tempa materiału

Przed doborem gotowego podkładu do materiału klienta zmierz tempo ścieżki referencyjnej (`aubio tempo` albo mediana
odstępów `aubio beat`) zamiast zgadywać na ucho. To szybkie, obiektywne kryterium. Dla muzyki z rubato lub w metrum
trzy czwarte potraktuj liczbę jako orientacyjną i potwierdź odsłuchem.

## 7. Granice stosowania

- Opis stylu i tonacji utworu: `acestep-ace-understand`, nie `aubio`.
- Analiza w kodzie Pythona razem z miksem (librosa, beat_this): `python-dzwiek`.
- Rozdzielanie nagrania na wokal, bas i perkusję: `demucs`.
- Fragment krótszy niż kilkanaście sekund daje niepewne tempo (`(uncertain)`).
- Wyniki na czystych sygnałach testowych (`scripts/material-testowy.sh`) są dolną granicą trudności: na nagraniu z tłem
  i szumem spodziewaj się większego rozrzutu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `aubio` · danaco-id-0482 · plik `references/muzyka-i-montaz-na-rytm.md`
