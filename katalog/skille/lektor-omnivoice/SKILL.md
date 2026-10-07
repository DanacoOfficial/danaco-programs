---
name: lektor-omnivoice
description: "lektor-omnivoice: lektor offline w ponad 600 językach (w tym polskim), model OmniVoice (k2-fsa), nakładka na audiocpp_cli z silnikiem audio.cpp; zamienia tekst na plik WAV 24 kHz mono, głos dobiera opisem słownym (--instruct \"male, low pitch\") albo klonuje z próbki (--voice-ref z --reference-text); wagi mają licencję CC-BY-NC, więc wyłącznie użytek niekomercyjny. Sięgaj po lektor-omnivoice przy „lektor w rzadkim języku”, „głos z opisu bez próbki”, „przeczytaj tekst w języku, którego nie ma w innych modelach”, „niekomercyjny klon głosu”. --instruct przyjmuje tylko znane cechy (nieznana kończy się błędem), długi tekst dziel opcją --text-chunk-size, --out zapisuj w katalogu roboczym. Do zleceń komercyjnych wybieraj lektor-audio8 albo lektor-moss-nano."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Model OmniVoice: wagi na licencji CC-BY-NC (wyłącznie użytek niekomercyjny)"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dzwiek, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0506
  program: lektor-omnivoice
  dziedzina: dzwiek
  plik: SKILL.md
---

# lektor-omnivoice — lektor w ponad 600 językach

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Opcje i wzorce wywołań
5. Zasady pracy
6. Przepisy
7. Najczęstsze pułapki
8. Weryfikacja wyniku
9. Licencja programu
10. Procedury krok po kroku
11. Słownik pojęć
12. Najczęstsze pytania
13. Lista kontrolna przed oddaniem
14. Pliki paczki

## 1. Do czego służy i kiedy go użyć

`lektor-omnivoice` zamienia tekst na mowę.
Jest nakładką na `audiocpp_cli --task tts --backend cpu` z modelem OmniVoice (k2-fsa).
Wynikiem jest plik WAV 24 kHz mono.
Model obsługuje ponad 600 języków, w tym polski.
Głos wybierasz opisem słownym albo klonujesz z próbki.
Praca odbywa się lokalnie, na procesorze, bez sieci.

Program jest jednym z trzech lektorów silnika audio.cpp.
Pozostałe to `lektor-audio8` i `lektor-moss-nano`.
Wspólny silnik opisuje skill `audiocpp`.

Wagi OmniVoice mają licencję CC-BY-NC.
Program służy wyłącznie do użytku niekomercyjnego.

### Kiedy użyć `lektor-omnivoice`

- lektor w rzadkim języku, którego nie obsługują pozostałe modele;
- głos dobrany opisem (`male`, `female`, `low pitch`), bez próbki;
- klon głosu z krótkiej próbki, za zgodą właściciela głosu, w pracy niekomercyjnej;
- zmiana tempa mowy opcją `speed`;
- praca bez internetu.

### Kiedy nie używać

- Każde zlecenie komercyjne: `lektor-audio8` albo `lektor-moss-nano`.
- Najlżejszy klon (około 1 GB pamięci): `lektor-moss-nano`.
- Najszybszy lektor polski bez klonu: `piper`.
- Zmiana barwy gotowego nagrania: `python-lektor-openvoice`.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| lektor komercyjny z klonem | `lektor-audio8` | WAV 44,1 kHz mono, wagi Apache-2.0 |
| najlżejszy klon głosu | `lektor-moss-nano` | WAV 48 kHz, wagi Apache-2.0 |
| najszybszy lektor polski bez klonu | `piper` | brak klonowania |
| inny silnik lektora z klonem | `python-lektor-f5` | osobne środowisko Pythona |
| zmiana barwy gotowego nagrania | `python-lektor-openvoice` | działa na istniejącym pliku |
| głośność dostawy | `ffmpeg-normalize` | normalizacja do LUFS |
| barwa i pogłos lektora | `airwindows` | przed normalizacją |
| mówiąca głowa z nagrania | skill `awatary-portretowe` | wejście: plik lektora |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco/programy/bin/lektor-omnivoice` |
| Model | OmniVoice (k2-fsa) |
| Katalog modelu | `/danaco/programy/modele/lektor/omnivoice` |
| Silnik | `/danaco/programy/dzwiek/audio-cpp` |
| Skill silnika | `audiocpp` |
| Opis w rejestrze | `danaco-id-0506`, dział `dzwiek` |

### Gdzie działa

- Program działa na danaco-nexus, lokalnie i bez sieci.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-dzwiek`.
- Katalog programu jest tylko do odczytu.
- Plik WAV zapisuj w katalogu roboczym albo w katalogu projektu.
- Zapis do katalogu konta działa z kont `agent` i `danaco-nexus`.

### Liczba wątków

- Zmienna `LEKTOR_WATKI` ustawia liczbę wątków obliczeń.
- Wartość domyślna to 16.
- Przy kilku syntezach naraz zmniejsz ją, żeby procesy nie dławiły się nawzajem.

## 4. Opcje i wzorce wywołań

```
lektor-omnivoice --text "TEKST" --out PLIK.wav [--instruct "OPIS"] [--voice-ref PRÓBKA.wav --reference-text "TRANSKRYPCJA"] [--text-chunk-size N] [--request-option speed=0.9] [--metrics]
```

| Opcja | Znaczenie |
|---|---|
| `--text "TEKST"` | tekst do przeczytania |
| `--out PLIK.wav` | plik wynikowy |
| `--instruct "OPIS"` | głos z opisu cech, np. `"male, low pitch"` |
| `--text-chunk-size N` | rozmiar fragmentu długiego tekstu (przykład: 160) |
| `--request-option speed=0.9` | opcja żądania modelu OmniVoice: tempo mowy |
| `--voice-ref PLIK.wav` | próbka głosu do klonowania |
| `--reference-text "TEKST"` | dokładna transkrypcja próbki |
| `--metrics` | wypisuje miary czasu syntezy |
| `-h`, `--help` | skrót opcji |

Pozostałe opcje `audiocpp_cli` przechodzą bez zmian.
Szczegóły nakładki, opis głosu i wydajność: `references/nakladka-i-opcje-audiocpp.md`.
Licencja, klon głosu, wybór modelu i łańcuch dostawy: `references/klon-glosu-i-dostawa.md`.

### Wzorce wywołań

Głos z opisu:

```
lektor-omnivoice --text "Dzień dobry." --out lektor.wav --instruct "male, low pitch"
```

Długi tekst z pliku:

```
lektor-omnivoice --text "$(cat dlugi.txt)" --out lektor.wav --text-chunk-size 160
```

Wolniejsze tempo:

```
lektor-omnivoice --text "Dzień dobry." --out lektor.wav --request-option speed=0.9
```

Klon głosu:

```
lektor-omnivoice --text "Dzień dobry." --out klon.wav --voice-ref probka.wav --reference-text "dokładna transkrypcja próbki"
```

Skrót opcji:

```
lektor-omnivoice --help
```

## 5. Zasady pracy

- **Tylko użytek niekomercyjny.** Wagi mają licencję CC-BY-NC; zlecenia komercyjne wykonuj innym lektorem.
- **Zawsze `--out` w katalogu roboczym.** Katalog programu jest tylko do odczytu, a katalog domowy nie służy do wyników.
- **`--instruct` tylko ze znanymi cechami.** Przykłady: `male`, `female`, `low pitch`. Nieznana cecha kończy się błędem.
- **Długi tekst dziel.** Użyj `--text-chunk-size` albo osobnych wywołań.
- **Klon tylko za zgodą.** Głos klonujesz wyłącznie za zgodą osoby, do której należy.
- **Dokładna transkrypcja próbki.** Przy `--voice-ref` podaj `--reference-text` słowo w słowo.
- **Normalizacja na końcu.** Wynik ma 24 kHz; do wideo normalizuj z `-ar 48000`.
- **Planuj czas.** RTF wynosi około 3, więc nagranie powstaje kilkukrotnie dłużej, niż trwa.

### Jak działa synteza

1. Nakładka składa wywołanie `audiocpp_cli --task tts --backend cpu` z modelem OmniVoice.
2. Silnik wczytuje model z katalogu modelu.
3. Model generuje mowę z tekstu i opisu głosu albo z próbki i jej transkrypcji.
4. Długi tekst jest dzielony na fragmenty o rozmiarze `--text-chunk-size`.
5. Wynik trafia do pliku WAV 24 kHz mono.

### Wydajność

| Pomiar | Wynik |
|---|---|
| współczynnik czasu RTF | około 3 |
| częstotliwość wyniku | 24 kHz |
| liczba kanałów | 1 (mono) |

RTF to stosunek czasu syntezy do długości nagrania.
Wartość 3 oznacza, że minuta mowy powstaje około trzech minut.

### Cele głośności dla gotowego lektora

| Przeznaczenie | `-t` w `ffmpeg-normalize` | `-tp` |
|---|---|---|
| lektor stereo, podcast | −16 | −1 do −1,5 |
| lektor mono | −19 | −1 do −1,5 |
| YouTube | −14 | −1 |
| telewizja | −23 | −1 |

## 6. Przepisy

Przepisy tworzą dane same, tekstem w wywołaniu.
Pliki WAV powstają w katalogu roboczym uruchomienia.
Do kontroli służą `sox`, `awk` i `ffmpeg-normalize`.

### 6.1. Próba działania z rejestru

```bash przepis
# opcja-spoza-pomocy: --help — próba działania z rejestru
lektor-omnivoice --help > /dev/null 2>&1 && echo lektor-dziala
# oczekiwane: lektor-dziala
```

### 6.2. Częstotliwość wyniku

```bash przepis
lektor-omnivoice --text "Dzień dobry." --out lektor.wav > /dev/null 2>&1
echo "czestotliwosc: $(sox --i -r lektor.wav)"
# oczekiwane: czestotliwosc: 24000
```

### 6.3. Wynik jest mono

```bash przepis
lektor-omnivoice --text "Dzień dobry." --out lektor.wav > /dev/null 2>&1
echo "kanaly: $(sox --i -c lektor.wav)"
# oczekiwane: kanaly: 1
```

### 6.4. Głos z opisu

```bash przepis
lektor-omnivoice --text "Dzień dobry." --out opis.wav --instruct "male, low pitch" > /dev/null 2>&1
test -s opis.wav && echo plik-gotowy
# oczekiwane: plik-gotowy
```

### 6.5. Nieznana cecha głosu kończy się błędem

```bash przepis
lektor-omnivoice --text "Dzień dobry." --out blad.wav --instruct "nieznana cecha" > /dev/null 2>&1 || echo blad-oczekiwany
# oczekiwane: blad-oczekiwany
```

### 6.6. Tempo mowy

```bash przepis
lektor-omnivoice --text "Dzień dobry." --out wolno.wav --request-option speed=0.9 > /dev/null 2>&1
test -s wolno.wav && echo plik-gotowy
# oczekiwane: plik-gotowy
```

### 6.7. Długi tekst w fragmentach

```bash przepis
printf '%s\n' "Pierwsze zdanie próby." "Drugie zdanie próby." "Trzecie zdanie próby." > dlugi.txt
lektor-omnivoice --text "$(cat dlugi.txt)" --out dlugi.wav --text-chunk-size 160 > /dev/null 2>&1
sox --i -D dlugi.wav | awk '{print ($1 > 0) ? "dlugosc-dodatnia" : "pusty"}'
# oczekiwane: dlugosc-dodatnia
```

### 6.8. Lektor po normalizacji do 48 kHz

```bash przepis
lektor-omnivoice --text "Dzień dobry, to jest próba lektora." --out lektor.wav > /dev/null 2>&1
ffmpeg-normalize lektor.wav -o lektor_n.wav -t -16 -tp -1.5 -ar 48000 -f > /dev/null 2>&1
echo "czestotliwosc: $(sox --i -r lektor_n.wav)"
# oczekiwane: czestotliwosc: 48000
```

### 6.9. Klon głosu z próbki

```bash przepis-bez-uruchomienia
# powód: wymaga próbki głosu i zgody jego właściciela
lektor-omnivoice --text "Dzień dobry." --out klon.wav --voice-ref probka.wav --reference-text "dokładna transkrypcja próbki"
```

### 6.10. Łączenie lektora z filmem

```bash przepis-bez-uruchomienia
# powód: wymaga filmu klienta jako wejścia
ffmpeg -i film.mp4 -i lektor_n.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 film_z_lektorem.mp4
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| błąd przy `--instruct` | nieznana cecha głosu | znane cechy: `male`, `female`, `low pitch` |
| brak pliku wynikowego | zapis do katalogu tylko do odczytu | `--out` w katalogu roboczym |
| bardzo wolna synteza | RTF około 3 | `LEKTOR_WATKI`, krótsze fragmenty |
| klon brzmi inaczej niż próbka | niedokładna transkrypcja | dokładny `--reference-text` |
| wynik 24 kHz w filmie 48 kHz | brak zmiany częstotliwości | `ffmpeg-normalize … -ar 48000` |
| lektor zbyt cichy lub głośny | brak normalizacji | `ffmpeg-normalize` do celu platformy |
| wynik w zleceniu komercyjnym | licencja CC-BY-NC | powtórz syntezę `lektor-audio8` albo `lektor-moss-nano` |
| wynik w katalogu domowym | zapis poza katalogiem roboczym | ścieżka w projekcie lub `$TMPDIR` |

## 8. Weryfikacja wyniku

- Plik WAV istnieje i ma niezerowy rozmiar.
- Częstotliwość próbkowania wynosi 24000 Hz (`sox --i -r`).
- Wynik ma jeden kanał (`sox --i -c`).
- Długość nagrania jest dodatnia (`sox --i -D`).
- Wynik przesłuchano w całości lub w próbkach z początku, środka i końca.
- Wymowa nazw własnych i liczb jest poprawna.
- Po normalizacji głośność mieści się w celu platformy.
- Zastosowanie wyniku jest niekomercyjne.

## 9. Licencja programu

Wagi OmniVoice mają licencję CC-BY-NC.
Licencja zezwala na użycie niekomercyjne i wyklucza komercyjne.
Silnik audio.cpp i nakładka działają lokalnie.

Licencja nie dotyczy głosów osób trzecich.
Klon głosu wymaga zgody osoby, do której głos należy.
Dla zleceń komercyjnych użyj `lektor-audio8` albo `lektor-moss-nano`, których wagi mają licencję Apache-2.0.

## 10. Procedury krok po kroku

### 10.1. Lektor w rzadkim języku

1. Potwierdź, że zastosowanie jest niekomercyjne.
2. Przygotuj tekst w wybranym języku, podzielony na zdania.
3. Uruchom `lektor-omnivoice --text "…" --out lektor.wav`.
4. Przesłuchaj wynik, najlepiej z osobą znającą język.
5. Znormalizuj głośność do celu platformy.

### 10.2. Głos z opisu

1. Wybierz znane cechy: `male` albo `female` i `low pitch`.
2. Uruchom z `--instruct "male, low pitch"`.
3. Jeśli program kończy się błędem, usuń nieznaną cechę z opisu.
4. Przesłuchaj wynik i zapisz opis głosu w raporcie.

### 10.3. Klon głosu z próbki

1. Uzyskaj zgodę osoby, do której należy głos.
2. Przygotuj kilka sekund czystej mowy w pliku WAV.
3. Zapisz dokładną transkrypcję próbki.
4. Uruchom z `--voice-ref` i `--reference-text`.
5. Porównaj wynik z próbką i popraw transkrypcję, jeśli brzmi inaczej.

### 10.4. Długi materiał

1. Zapisz tekst w pliku i podziel na akapity.
2. Dla każdego akapitu uruchom `--text-chunk-size 160`.
3. Numeruj pliki wynikowe.
4. Połącz pliki po obróbce i wyrównaj głośność jednym przebiegiem `ffmpeg-normalize`.
5. Zaplanuj czas: RTF wynosi około 3.

### 10.5. Wybór lektora do zlecenia

1. Sprawdź, czy zlecenie jest komercyjne.
2. Dla komercji wybierz `lektor-audio8` albo `lektor-moss-nano`.
3. Dla rzadkiego języka w pracy niekomercyjnej użyj `lektor-omnivoice`.
4. Dla szkicu bez klonu użyj `piper`.
5. Zapisz wybór w raporcie dostawy.

### 10.6. Zmiana tempa

1. Dodaj `--request-option speed=0.9` dla tempa wolniejszego.
2. Przesłuchaj wynik.
3. Dobierz wartość, która daje czytelną mowę.
4. Zapisz wartość w raporcie dostawy.

### 10.7. Nadanie barwy lektorowi

1. Wygeneruj lektora `lektor-omnivoice`.
2. Zastosuj jeden efekt barwy i lekki pogłos programem `airwindows`.
3. Zostaw zapas głośności na wejściu, bo wynik efektu jest 16-bitowy.
4. Na końcu znormalizuj głośność.

### 10.8. Dostawa lektora z filmem

1. Znormalizuj lektora z `-ar 48000`.
2. Zmiksuj z podkładem normalizowanym do −20…−24 LUFS.
3. Połącz z obrazem, kopiując obraz bez ponownego kodowania.
4. Sprawdź kodek i częstotliwość: `ffprobe`.
5. Zmierz głośność całości.

### 10.9. Kontrola przed oddaniem

1. Sprawdź częstotliwość, kanały i długość.
2. Przesłuchaj plik w całości.
3. Zmierz głośność i true peak.
4. Zapisz parametry (opis głosu lub próbka, tempo, cel głośności) w raporcie dostawy.

### 10.10. Sprzątanie

1. Usuń pliki próbne z katalogu roboczego poleceniem `rm`.
2. Zostaw tylko pliki dostawy w katalogu projektu.
3. Próbek głosu osób trzecich nie przechowuj dłużej niż zlecenie.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| lektor | głos czytający tekst |
| synteza mowy (TTS) | zamiana tekstu na mowę |
| klon głosu | synteza głosem wskazanej osoby na podstawie próbki |
| `--instruct` | opis cech głosu zamiast próbki |
| próbka głosu | krótkie nagranie wzorcowe do klonu |
| transkrypcja próbki | dokładny zapis słów z próbki |
| RTF | stosunek czasu syntezy do długości nagrania |
| CC-BY-NC | licencja wag: tylko użytek niekomercyjny |
| audio.cpp | silnik uruchamiający modele mowy na procesorze |
| LUFS | jednostka głośności całkowitej |
| true peak | szczytowa wartość próbki po interpolacji |
| fragment tekstu | część długiego tekstu syntezowana osobno |

## 12. Najczęstsze pytania

**Czy program działa bez internetu?**
Tak. Model leży na serwerze, a synteza odbywa się lokalnie.

**Czy mogę używać wyniku komercyjnie?**
Nie. Wagi mają licencję CC-BY-NC.

**Ile języków obsługuje model?**
Ponad 600, w tym polski.

**Jaką częstotliwość ma wynik?**
24 kHz, mono.

**Jak dobrać głos bez próbki?**
Opcją `--instruct`, na przykład `"male, low pitch"`.

**Dlaczego program kończy się błędem przy `--instruct`?**
Podano nieznaną cechę głosu. To oczekiwane zachowanie; użyj znanych cech.

**Jak przeczytać długi tekst?**
Opcją `--text-chunk-size`, na przykład 160, albo osobnymi wywołaniami.

**Jak zwolnić tempo?**
`--request-option speed=0.9`.

**Jak sklonować głos?**
Podaj `--voice-ref` z próbką i `--reference-text` z jej transkrypcją.

**Czy potrzebna jest zgoda właściciela głosu?**
Tak. Klon głosu wykonuj wyłącznie za zgodą osoby, do której głos należy.

**Czy synteza jest szybsza niż czas rzeczywisty?**
Nie. RTF wynosi około 3.

**Gdzie zapisać wynik?**
W katalogu roboczym albo w katalogu projektu, nie w katalogu programu.

**Jak zmienić liczbę wątków?**
Zmienną `LEKTOR_WATKI`; domyślnie 16.

**Jaki lektor do pracy komercyjnej?**
`lektor-audio8` albo `lektor-moss-nano`.

**Jak połączyć lektora z filmem?**
Znormalizuj z `-ar 48000` i połącz poleceniem `ffmpeg`, kopiując obraz.

## 13. Lista kontrolna przed oddaniem

- [ ] Zastosowanie jest niekomercyjne.
- [ ] Wynik zapisano w katalogu roboczym lub projektu.
- [ ] Opis głosu zawiera wyłącznie znane cechy.
- [ ] Przy klonie jest zgoda właściciela głosu.
- [ ] Transkrypcja próbki jest dokładna.
- [ ] Częstotliwość i liczba kanałów zgodne z zamówieniem.
- [ ] Wymowę przesłuchano w całości.
- [ ] Głośność dobrano do platformy i zmierzono.
- [ ] Do wideo ustawiono 48 kHz.
- [ ] Parametry zapisano w raporcie dostawy.
- [ ] Pliki próbne usunięto poleceniem `rm`.
- [ ] Próbki głosu osób trzecich nie zostały w projekcie.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/nakladka-i-opcje-audiocpp.md](references/nakladka-i-opcje-audiocpp.md) | gdy potrzebujesz opcji nakładki, opisu głosu, dzielenia tekstu albo oceny czasu syntezy |
| [references/klon-glosu-i-dostawa.md](references/klon-glosu-i-dostawa.md) | gdy sprawdzasz licencję, klonujesz głos, wybierasz lektora lub przygotowujesz plik do dostawy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lektor-omnivoice` · danaco-id-0506 · plik `SKILL.md`
