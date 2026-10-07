---
name: lektor-audio8
description: "lektor-audio8: lektor offline po polsku z modelu Audio8 TTS Preview 0.6B (GGUF Q8_0, licencja Apache-2.0, 11 języków), nakładka na audiocpp_cli z silnikiem audio.cpp; zamienia tekst na plik WAV 44,1 kHz mono, opcjonalnie klonuje głos z próbki (--voice-ref z --reference-text). Sięgaj po lektor-audio8 przy „przeczytaj ten tekst po polsku”, „lektor do filmu klienta”, „nagraj głos do reklamy bez opłat licencyjnych”, „sklonuj głos z próbki za zgodą jego właściciela”. Zawsze podawaj --out w katalogu roboczym (katalog programu jest tylko do odczytu) i --seed dla powtarzalnego wyniku. Do komercji wybieraj ten program albo lektor-moss-nano, nie lektor-omnivoice (wagi CC-BY-NC); szybki szkic bez klonu daje piper."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Model Audio8 TTS Preview 0.6B: Apache-2.0"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dzwiek, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0504
  program: lektor-audio8
  dziedzina: dzwiek
  plik: SKILL.md
---

# lektor-audio8 — lektor offline z modelu Audio8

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

`lektor-audio8` zamienia tekst na mowę.
Jest nakładką na `audiocpp_cli --task tts --backend cpu` z modelem Audio8 TTS Preview 0.6B w pakiecie GGUF Q8_0.
Wynikiem jest plik WAV 44,1 kHz mono.
Model obsługuje 11 języków, w tym polski.
Praca odbywa się lokalnie, na procesorze, bez sieci.

Program jest jednym z trzech lektorów silnika audio.cpp.
Pozostałe to `lektor-moss-nano` i `lektor-omnivoice`.
Wspólny silnik opisuje skill `audiocpp`.

### Kiedy użyć `lektor-audio8`

- lektor po polsku do filmu, reklamy albo prezentacji klienta;
- głos, który ma wolną licencję wag (Apache-2.0), więc nadaje się do prac komercyjnych;
- klon głosu z krótkiej próbki, za zgodą właściciela głosu;
- powtarzalny wynik: ten sam tekst i to samo ziarno `--seed`;
- praca bez internetu i bez opłat za znaki.

### Kiedy nie używać

- Najlżejszy klon głosu (około 1 GB pamięci): `lektor-moss-nano`.
- Rzadki język albo głos opisany słowami: `lektor-omnivoice`, tylko do użytku niekomercyjnego.
- Najszybszy lektor polski bez klonu: `piper`.
- Zmiana barwy gotowego nagrania: `python-lektor-openvoice`.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| lektor z klonem, model lekki | `lektor-moss-nano` | WAV 48 kHz, około 1 GB pamięci |
| lektor w ponad 600 językach, głos z opisu | `lektor-omnivoice` | wagi CC-BY-NC, tylko niekomercyjnie |
| najszybszy lektor polski bez klonu | `piper` | brak klonowania |
| inny silnik lektora z klonem | `python-lektor-f5` | osobne środowisko Pythona |
| zmiana barwy gotowego nagrania | `python-lektor-openvoice` | działa na istniejącym pliku |
| głośność dostawy | `ffmpeg-normalize` | normalizacja do LUFS |
| barwa i pogłos lektora | `airwindows` | przed normalizacją |
| mówiąca głowa z nagrania | skill `awatary-portretowe` | wejście: plik lektora |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco/programy/bin/lektor-audio8` |
| Model | Audio8 TTS Preview 0.6B, pakiet GGUF Q8_0 |
| Katalog modelu | `/danaco/programy/modele/lektor/audio8-tts-0.6b/gguf` |
| Silnik | `/danaco/programy/dzwiek/audio-cpp` |
| Skill silnika | `audiocpp` |
| Opis w rejestrze | `danaco-id-0504`, dział `dzwiek` |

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
lektor-audio8 --text "TEKST" --out PLIK.wav [--seed N] [--voice-ref PRÓBKA.wav --reference-text "TRANSKRYPCJA"] [--metrics] [--request-option klucz=wartość]
```

| Opcja | Znaczenie |
|---|---|
| `--text "TEKST"` | tekst do przeczytania |
| `--out PLIK.wav` | plik wynikowy |
| `--seed N` | ziarno losowania, daje powtarzalność |
| `--voice-ref PLIK.wav` | próbka głosu do klonowania |
| `--reference-text "TEKST"` | dokładna transkrypcja próbki |
| `--metrics` | wypisuje miary czasu syntezy |
| `--request-option temperature=0.7` | opcja żądania modelu Audio8 (temperatura) |
| `-h`, `--help` | skrót opcji |

Pozostałe opcje `audiocpp_cli` przechodzą bez zmian.
Szczegóły nakładki, położenie modelu i wydajność: `references/nakladka-i-opcje-audiocpp.md`.
Klon głosu, wybór modelu i łańcuch dostawy: `references/klon-glosu-i-dostawa.md`.

### Wzorce wywołań

Zwykły lektor:

```
lektor-audio8 --text "Dzień dobry." --out lektor.wav --seed 42
```

Lektor z klonem głosu:

```
lektor-audio8 --text "Nowe zdanie." --out klon.wav --voice-ref probka.wav --reference-text "dokładna transkrypcja próbki"
```

Synteza z miarami czasu:

```
lektor-audio8 --text "Dzień dobry." --out lektor.wav --seed 42 --metrics
```

Temperatura modelu:

```
lektor-audio8 --text "Dzień dobry." --out lektor.wav --seed 42 --request-option temperature=0.7
```

Skrót opcji:

```
lektor-audio8 --help
```

## 5. Zasady pracy

- **Zawsze `--out` w katalogu roboczym.** Katalog programu jest tylko do odczytu, a katalog domowy nie służy do wyników.
- **`--seed` dla powtarzalności.** Z tym samym tekstem i ziarnem dostajesz ten sam głos.
- **Klon tylko za zgodą.** Głos klonujesz wyłącznie za zgodą osoby, do której należy.
- **Dokładna transkrypcja próbki.** Przy `--voice-ref` podaj `--reference-text` słowo w słowo.
- **Próbka to czysta mowa.** Kilka sekund bez muzyki i pogłosu.
- **Bez próbki głos dobiera model.** Dla stałego głosu serii zawsze podawaj `--voice-ref`.
- **Normalizacja na końcu.** Wynik ma 44,1 kHz; do wideo normalizuj z `-ar 48000`.
- **Do pracy komercyjnej ten model.** Wagi Audio8 mają licencję Apache-2.0.
- **Długie teksty dziel na zdania.** Synteza jest wolniejsza niż czas rzeczywisty (RTF około 1,3).

### Jak działa synteza

1. Nakładka składa wywołanie `audiocpp_cli --task tts --backend cpu` z modelem Audio8.
2. Silnik wczytuje pakiet GGUF Q8_0 z katalogu modelu.
3. Model generuje mowę z tekstu, a przy klonie także z próbki i jej transkrypcji.
4. Wynik trafia do pliku WAV 44,1 kHz mono.
5. Przy `--metrics` na wyjściu pojawiają się miary czasu.

### Wydajność

| Pomiar | Wynik |
|---|---|
| zdanie polskie | 3,58 s mowy w 4,6 s |
| współczynnik czasu RTF | około 1,3 |
| częstotliwość wyniku | 44,1 kHz |
| liczba kanałów | 1 (mono) |

RTF to stosunek czasu syntezy do długości nagrania.
Wartość powyżej 1 oznacza syntezę wolniejszą niż czas rzeczywisty.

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
lektor-audio8 --help > /dev/null 2>&1 && echo lektor-dziala
# oczekiwane: lektor-dziala
```

### 6.2. Częstotliwość wyniku

```bash przepis
lektor-audio8 --text "Dzień dobry." --out lektor.wav --seed 42 > /dev/null 2>&1
echo "czestotliwosc: $(sox --i -r lektor.wav)"
# oczekiwane: czestotliwosc: 44100
```

### 6.3. Wynik jest mono

```bash przepis
lektor-audio8 --text "Dzień dobry." --out lektor.wav --seed 42 > /dev/null 2>&1
echo "kanaly: $(sox --i -c lektor.wav)"
# oczekiwane: kanaly: 1
```

### 6.4. Wynik ma niezerową długość

```bash przepis
lektor-audio8 --text "Dzień dobry, to jest próba lektora." --out lektor.wav --seed 42 > /dev/null 2>&1
sox --i -D lektor.wav | awk '{print ($1 > 0) ? "dlugosc-dodatnia" : "pusty"}'
# oczekiwane: dlugosc-dodatnia
```

### 6.5. Zapis z miarami czasu

```bash przepis
lektor-audio8 --text "Dzień dobry." --out miary.wav --seed 42 --metrics > /dev/null 2>&1
test -s miary.wav && echo plik-gotowy
# oczekiwane: plik-gotowy
```

### 6.6. Temperatura modelu

```bash przepis
lektor-audio8 --text "Dzień dobry." --out temperatura.wav --seed 42 --request-option temperature=0.7 > /dev/null 2>&1
test -s temperatura.wav && echo plik-gotowy
# oczekiwane: plik-gotowy
```

### 6.7. Lektor po normalizacji do 48 kHz

```bash przepis
lektor-audio8 --text "Dzień dobry, to jest próba lektora." --out lektor.wav --seed 42 > /dev/null 2>&1
ffmpeg-normalize lektor.wav -o lektor_n.wav -t -16 -tp -1.5 -ar 48000 -f > /dev/null 2>&1
echo "czestotliwosc: $(sox --i -r lektor_n.wav)"
# oczekiwane: czestotliwosc: 48000
```

### 6.8. Seria zdań w jednym katalogu

```bash przepis
mkdir -p seria
lektor-audio8 --text "Pierwsze zdanie." --out seria/zdanie-1.wav --seed 42 > /dev/null 2>&1
lektor-audio8 --text "Drugie zdanie." --out seria/zdanie-2.wav --seed 42 > /dev/null 2>&1
ls seria | awk 'END {print "plikow: " NR}'
# oczekiwane: plikow: 2
```

### 6.9. Klon głosu z próbki

```bash przepis-bez-uruchomienia
# powód: wymaga próbki głosu i zgody jego właściciela
lektor-audio8 --text "Nowe zdanie." --out klon.wav --voice-ref probka.wav --reference-text "dokładna transkrypcja próbki"
```

### 6.10. Łączenie lektora z filmem

```bash przepis-bez-uruchomienia
# powód: wymaga filmu klienta jako wejścia
ffmpeg -i film.mp4 -i lektor_n.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 film_z_lektorem.mp4
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak pliku wynikowego | zapis do katalogu tylko do odczytu | `--out` w katalogu roboczym |
| zbyt wolna synteza | za mało wątków | `LEKTOR_WATKI` |
| głos inny przy każdym uruchomieniu | brak `--seed` i `--voice-ref` | podaj ziarno i próbkę głosu |
| klon brzmi inaczej niż próbka | niedokładna transkrypcja | dokładny `--reference-text` |
| wynik 44,1 kHz w filmie 48 kHz | brak zmiany częstotliwości | `ffmpeg-normalize … -ar 48000` |
| lektor zbyt cichy lub głośny | brak normalizacji | `ffmpeg-normalize` do celu platformy |
| wynik w katalogu domowym | zapis poza katalogiem roboczym | ścieżka w projekcie lub `$TMPDIR` |
| licencja niekomercyjna | użyto `lektor-omnivoice` | `lektor-audio8` albo `lektor-moss-nano` |

## 8. Weryfikacja wyniku

- Plik WAV istnieje i ma niezerowy rozmiar.
- Częstotliwość próbkowania wynosi 44100 Hz (`sox --i -r`).
- Wynik ma jeden kanał (`sox --i -c`).
- Długość nagrania jest dodatnia (`sox --i -D`).
- Wynik przesłuchano w całości lub w próbkach z początku, środka i końca.
- Wymowa nazw własnych i liczb jest poprawna.
- Po normalizacji głośność mieści się w celu platformy.
- Przy kloni nagranie porównano z próbką.

## 9. Licencja programu

Model Audio8 TTS Preview 0.6B ma licencję Apache-2.0.
Licencja zezwala na dowolne użycie, w tym komercyjne.
Silnik audio.cpp i nakładka działają lokalnie.

Licencja nie dotyczy głosów osób trzecich.
Klon głosu wymaga zgody osoby, do której głos należy.
Wagi `lektor-omnivoice` mają inną licencję (CC-BY-NC) i nie nadają się do prac komercyjnych.

## 10. Procedury krok po kroku

### 10.1. Lektor do filmu klienta

1. Przygotuj tekst lektora, podzielony na zdania.
2. Uruchom `lektor-audio8 --text "…" --out lektor.wav --seed 42`.
3. Przesłuchaj wynik i popraw tekst tam, gdzie wymowa odbiega.
4. Zmierz i dopasuj głośność: `ffmpeg-normalize lektor.wav -o lektor_n.wav -t -16 -tp -1.5 -ar 48000 -f`.
5. Połącz z obrazem poleceniem `ffmpeg`.

### 10.2. Powtarzalny głos serii

1. Wybierz jedno ziarno `--seed` dla całej serii.
2. Albo przygotuj jedną próbkę głosu i podawaj ją w każdym wywołaniu.
3. Generuj zdania do jednego katalogu z numerowanymi nazwami.
4. Wyrównaj głośność całej serii jednym przebiegiem `ffmpeg-normalize`.
5. Zmierz kilka plików losowo.

### 10.3. Klon głosu z próbki

1. Uzyskaj zgodę osoby, do której należy głos.
2. Przygotuj kilka sekund czystej mowy w pliku WAV.
3. Zapisz dokładną transkrypcję próbki.
4. Uruchom z `--voice-ref` i `--reference-text`.
5. Porównaj wynik z próbką i popraw transkrypcję, jeśli brzmi inaczej.

### 10.4. Wybór lektora do zlecenia

1. Sprawdź, czy zlecenie jest komercyjne.
2. Dla komercji wybierz `lektor-audio8` albo `lektor-moss-nano`.
3. Dla rzadkiego języka użyj `lektor-omnivoice`, tylko niekomercyjnie.
4. Dla szkicu bez klonu użyj `piper`.
5. Zapisz wybór w raporcie dostawy.

### 10.5. Nadanie barwy lektorowi

1. Wygeneruj lektora `lektor-audio8`.
2. Zastosuj jeden efekt barwy i lekki pogłos programem `airwindows`.
3. Zostaw zapas głośności na wejściu, bo wynik efektu jest 16-bitowy.
4. Na końcu znormalizuj głośność.

### 10.6. Dostawa lektora z filmem

1. Znormalizuj lektora z `-ar 48000`.
2. Zmiksuj z podkładem normalizowanym do −20…−24 LUFS.
3. Połącz z obrazem, kopiując obraz bez ponownego kodowania.
4. Sprawdź kodek i częstotliwość: `ffprobe`.
5. Zmierz głośność całości.

### 10.7. Zmiana liczby wątków

1. Ustaw `LEKTOR_WATKI` na liczbę wątków dostępnych dla zadania.
2. Uruchom syntezę z opcją `--metrics`.
3. Porównaj czas z poprzednim wynikiem.
4. Zostaw wartość, która daje najkrótszy czas.

### 10.8. Poprawa wymowy

1. Przesłuchaj wynik i zaznacz zdania z błędną wymową.
2. Przepisz liczby i skróty w tekście pełnymi słowami.
3. Zmień ziarno `--seed` albo temperaturę (`--request-option temperature=0.7`).
4. Wygeneruj zdania ponownie i porównaj.

### 10.9. Kontrola przed oddaniem

1. Sprawdź częstotliwość, kanały i długość.
2. Przesłuchaj plik w całości.
3. Zmierz głośność i true peak.
4. Zapisz parametry (ziarno, próbka, cel głośności) w raporcie dostawy.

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
| próbka głosu | krótkie nagranie wzorcowe do klonu |
| transkrypcja próbki | dokładny zapis słów z próbki |
| ziarno (`--seed`) | liczba, która ustala powtarzalność losowania |
| RTF | stosunek czasu syntezy do długości nagrania |
| GGUF Q8_0 | format pakietu modelu z kwantyzacją 8-bitową |
| audio.cpp | silnik uruchamiający modele mowy na procesorze |
| LUFS | jednostka głośności całkowitej |
| true peak | szczytowa wartość próbki po interpolacji |
| mono | jeden kanał dźwięku |

## 12. Najczęstsze pytania

**Czy program działa bez internetu?**
Tak. Model leży na serwerze, a synteza odbywa się lokalnie.

**Czy mogę używać wyniku komercyjnie?**
Tak. Wagi Audio8 mają licencję Apache-2.0.

**Jakie języki obsługuje model?**
Jedenaście języków, w tym polski.

**Jaką częstotliwość ma wynik?**
44,1 kHz, mono.

**Jak sklonować głos?**
Podaj `--voice-ref` z próbką i `--reference-text` z jej transkrypcją.

**Czy potrzebna jest zgoda właściciela głosu?**
Tak. Klon głosu wykonuj wyłącznie za zgodą osoby, do której głos należy.

**Jak uzyskać ten sam głos przy każdym uruchomieniu?**
Podaj to samo `--seed` albo stałą próbkę `--voice-ref`.

**Czy synteza jest szybsza niż czas rzeczywisty?**
Nie. RTF wynosi około 1,3.

**Do czego służy `--metrics`?**
Wypisuje miary czasu syntezy.

**Jak ustawić temperaturę?**
`--request-option temperature=0.7`.

**Gdzie zapisać wynik?**
W katalogu roboczym albo w katalogu projektu, nie w katalogu programu.

**Jak zmienić liczbę wątków?**
Zmienną `LEKTOR_WATKI`; domyślnie 16.

**Czym różni się od `lektor-moss-nano`?**
`lektor-moss-nano` jest lżejszy (około 1 GB pamięci) i daje WAV 48 kHz, a `lektor-audio8` WAV 44,1 kHz.

**Czy mogę użyć `lektor-omnivoice` w pracy komercyjnej?**
Nie. Jego wagi mają licencję CC-BY-NC.

**Jak połączyć lektora z filmem?**
Znormalizuj z `-ar 48000` i połącz poleceniem `ffmpeg`, kopiując obraz.

## 13. Lista kontrolna przed oddaniem

- [ ] Wynik zapisano w katalogu roboczym lub projektu.
- [ ] Podano `--seed` albo stałą próbkę głosu.
- [ ] Przy kloni jest zgoda właściciela głosu.
- [ ] Transkrypcja próbki jest dokładna.
- [ ] Częstotliwość i liczba kanałów zgodne z zamówieniem.
- [ ] Wymowę przesłuchano w całości.
- [ ] Głośność dobrano do platformy i zmierzono.
- [ ] Do wideo ustawiono 48 kHz.
- [ ] Licencja modelu pasuje do przeznaczenia.
- [ ] Parametry zapisano w raporcie dostawy.
- [ ] Pliki próbne usunięto poleceniem `rm`.
- [ ] Próbki głosu osób trzecich nie zostały w projekcie.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/nakladka-i-opcje-audiocpp.md](references/nakladka-i-opcje-audiocpp.md) | gdy potrzebujesz opcji nakładki, ustawienia wątków, położenia modelu albo oceny czasu syntezy |
| [references/klon-glosu-i-dostawa.md](references/klon-glosu-i-dostawa.md) | gdy klonujesz głos, wybierasz lektora lub przygotowujesz plik do dostawy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lektor-audio8` · danaco-id-0504 · plik `SKILL.md`
