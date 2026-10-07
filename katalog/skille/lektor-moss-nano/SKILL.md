---
name: lektor-moss-nano
description: "lektor-moss-nano: najlżejszy lektor offline z klonem głosu, model MOSS-TTS-Nano 100M (OpenMOSS, licencja Apache-2.0, 19 języków z polskim), nakładka na audiocpp_cli z silnikiem audio.cpp; zamienia tekst na plik WAV 48 kHz, zużywa około 1 GB pamięci i syntezuje szybciej niż czas rzeczywisty (RTF około 0,85); klonuje głos z próbki (--voice-ref z --reference-text). Sięgaj po lektor-moss-nano przy „szybki lektor po polsku”, „sklonuj głos z próbki za zgodą jego właściciela”, „lektor na słabszej maszynie”, „nagranie do filmu bez opłat licencyjnych”. Bez --voice-ref głos jest losowy, więc do powtarzalnego lektora zawsze podawaj próbkę, a --out w katalogu roboczym. Do komercji wybieraj ten program albo lektor-audio8, nie lektor-omnivoice (wagi CC-BY-NC)."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Model MOSS-TTS-Nano 100M: Apache-2.0"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dzwiek, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0505
  program: lektor-moss-nano
  dziedzina: dzwiek
  plik: SKILL.md
---

# lektor-moss-nano — najlżejszy lektor z klonem głosu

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

`lektor-moss-nano` zamienia tekst na mowę.
Jest nakładką na `audiocpp_cli --task tts --backend cpu` z modelem MOSS-TTS-Nano 100M (OpenMOSS).
Wynikiem jest plik WAV 48 kHz.
Model obsługuje 19 języków, w tym polski.
Praca odbywa się lokalnie, na procesorze, bez sieci.

Program jest jednym z trzech lektorów silnika audio.cpp.
Pozostałe to `lektor-audio8` i `lektor-omnivoice`.
Wspólny silnik opisuje skill `audiocpp`.

### Kiedy użyć `lektor-moss-nano`

- lektor po polsku, gdy liczy się mała pamięć (około 1 GB);
- synteza szybsza niż czas rzeczywisty (RTF około 0,85);
- klon głosu z krótkiej próbki, za zgodą właściciela głosu;
- głos z wolną licencją wag (Apache-2.0), więc praca komercyjna;
- praca bez internetu i bez opłat za znaki.

### Kiedy nie używać

- Lektor z modelu o wyniku 44,1 kHz mono: `lektor-audio8`.
- Rzadki język albo głos opisany słowami: `lektor-omnivoice`, tylko do użytku niekomercyjnego.
- Najszybszy lektor polski bez klonu: `piper`.
- Zmiana barwy gotowego nagrania: `python-lektor-openvoice`.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| lektor z klonem, model większy | `lektor-audio8` | WAV 44,1 kHz mono, RTF około 1,3 |
| lektor w ponad 600 językach, głos z opisu | `lektor-omnivoice` | wagi CC-BY-NC, tylko niekomercyjnie |
| najszybszy lektor polski bez klonu | `piper` | brak klonowania |
| inny silnik lektora z klonem | `python-lektor-f5` | osobne środowisko Pythona |
| większy MOSS-TTS | `moss-tts` | przez llama.cpp |
| zmiana barwy gotowego nagrania | `python-lektor-openvoice` | działa na istniejącym pliku |
| głośność dostawy | `ffmpeg-normalize` | normalizacja do LUFS |
| barwa i pogłos lektora | `airwindows` | przed normalizacją |
| mówiąca głowa z nagrania | skill `awatary-portretowe` | wejście: plik lektora |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco/programy/bin/lektor-moss-nano` |
| Model | MOSS-TTS-Nano 100M (OpenMOSS) |
| Wagi i tokenizer | `/danaco/programy/modele/lektor/moss-tts-nano` (safetensors) |
| Specyfikacja modelu | `audio-cpp/src/model_specs/moss_tts_nano.json` |
| Silnik | `/danaco/programy/dzwiek/audio-cpp` |
| Skill silnika | `audiocpp` |
| Opis w rejestrze | `danaco-id-0505`, dział `dzwiek` |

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
lektor-moss-nano --text "TEKST" --out PLIK.wav [--voice-ref PRÓBKA.wav --reference-text "TRANSKRYPCJA"] [--seed N] [--metrics] [--max-tokens N] [--temperature X]
```

| Opcja | Znaczenie |
|---|---|
| `--text "TEKST"` | tekst do przeczytania |
| `--out PLIK.wav` | plik wynikowy |
| `--voice-ref PLIK.wav` | próbka głosu do klonowania |
| `--reference-text "TEKST"` | dokładna transkrypcja próbki |
| `--seed N` | ziarno losowania |
| `--metrics` | wypisuje miary czasu syntezy |
| `--max-tokens N` | limit generowanych tokenów (opcja modelu MOSS-TTS-Nano) |
| `--temperature X` | temperatura losowania (opcja modelu MOSS-TTS-Nano) |
| `-h`, `--help` | skrót opcji |

Pozostałe opcje `audiocpp_cli` przechodzą bez zmian.
Szczegóły nakładki, położenie wag i wydajność: `references/nakladka-i-opcje-audiocpp.md`.
Klon głosu, wybór modelu i łańcuch dostawy: `references/klon-glosu-i-dostawa.md`.

### Wzorce wywołań

Lektor z klonem głosu:

```
lektor-moss-nano --text "Dzień dobry." --out lektor.wav --voice-ref probka.wav --reference-text "dokładna transkrypcja próbki"
```

Zwykła synteza bez próbki (głos losowy):

```
lektor-moss-nano --text "Dzień dobry." --out lektor.wav
```

Synteza z miarami czasu:

```
lektor-moss-nano --text "Dzień dobry." --out lektor.wav --metrics
```

Skrót opcji:

```
lektor-moss-nano --help
```

## 5. Zasady pracy

- **Zawsze `--out` w katalogu roboczym.** Katalog programu jest tylko do odczytu, a katalog domowy nie służy do wyników.
- **Do powtarzalnego lektora zawsze `--voice-ref`.** Bez próbki głos jest losowy.
- **Klon tylko za zgodą.** Głos klonujesz wyłącznie za zgodą osoby, do której należy.
- **Dokładna transkrypcja próbki.** Przy `--voice-ref` podaj `--reference-text` słowo w słowo.
- **Próbka to czysta mowa.** Kilka sekund bez muzyki i pogłosu.
- **Normalizacja na końcu.** Wynik ma 48 kHz; przy normalizacji podaj `-ar 48000`, bo bez niego częstotliwość rośnie.
- **Do pracy komercyjnej ten model.** Wagi MOSS-TTS-Nano mają licencję Apache-2.0.
- **Długie teksty dziel na zdania.** Pliki numeruj i łącz po obróbce.

### Jak działa synteza

1. Nakładka składa wywołanie `audiocpp_cli --task tts --backend cpu` z modelem MOSS-TTS-Nano.
2. Silnik wczytuje wagi safetensors i tokenizer z katalogu modelu.
3. Model generuje mowę z tekstu, a przy klonie także z próbki i jej transkrypcji.
4. Wynik trafia do pliku WAV 48 kHz.
5. Przy `--metrics` na wyjściu pojawiają się miary czasu.

### Wydajność

| Pomiar | Wynik |
|---|---|
| zdanie polskie | 3,52 s mowy w 2,99 s |
| współczynnik czasu RTF | około 0,85 |
| częstotliwość wyniku | 48 kHz |
| zużycie pamięci | około 1 GB |

RTF to stosunek czasu syntezy do długości nagrania.
Wartość poniżej 1 oznacza syntezę szybszą niż czas rzeczywisty.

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
lektor-moss-nano --help > /dev/null 2>&1 && echo lektor-dziala
# oczekiwane: lektor-dziala
```

### 6.2. Częstotliwość wyniku

```bash przepis
lektor-moss-nano --text "Dzień dobry." --out lektor.wav > /dev/null 2>&1
echo "czestotliwosc: $(sox --i -r lektor.wav)"
# oczekiwane: czestotliwosc: 48000
```

### 6.3. Wynik ma niezerową długość

```bash przepis
lektor-moss-nano --text "Dzień dobry, to jest próba lektora." --out lektor.wav > /dev/null 2>&1
sox --i -D lektor.wav | awk '{print ($1 > 0) ? "dlugosc-dodatnia" : "pusty"}'
# oczekiwane: dlugosc-dodatnia
```

### 6.4. Zapis z miarami czasu

```bash przepis
lektor-moss-nano --text "Dzień dobry." --out miary.wav --metrics > /dev/null 2>&1
test -s miary.wav && echo plik-gotowy
# oczekiwane: plik-gotowy
```

### 6.5. Lektor po normalizacji do 44,1 kHz

```bash przepis
lektor-moss-nano --text "Dzień dobry, to jest próba lektora." --out lektor.wav > /dev/null 2>&1
ffmpeg-normalize lektor.wav -o lektor_n.wav -t -16 -tp -1.5 -ar 44100 -f > /dev/null 2>&1
echo "czestotliwosc: $(sox --i -r lektor_n.wav)"
# oczekiwane: czestotliwosc: 44100
```

### 6.6. Seria zdań w jednym katalogu

```bash przepis
mkdir -p seria
lektor-moss-nano --text "Pierwsze zdanie." --out seria/zdanie-1.wav > /dev/null 2>&1
lektor-moss-nano --text "Drugie zdanie." --out seria/zdanie-2.wav > /dev/null 2>&1
ls seria | awk 'END {print "plikow: " NR}'
# oczekiwane: plikow: 2
```

### 6.7. Dwa pliki z tym samym tekstem mają tę samą częstotliwość

```bash przepis
lektor-moss-nano --text "Dzień dobry." --out pierwszy.wav > /dev/null 2>&1
lektor-moss-nano --text "Dzień dobry." --out drugi.wav > /dev/null 2>&1
test "$(sox --i -r pierwszy.wav)" = "$(sox --i -r drugi.wav)" && echo ta-sama-czestotliwosc
# oczekiwane: ta-sama-czestotliwosc
```

### 6.8. Klon głosu z próbki

```bash przepis-bez-uruchomienia
# powód: wymaga próbki głosu i zgody jego właściciela
lektor-moss-nano --text "Dzień dobry." --out klon.wav --voice-ref probka.wav --reference-text "dokładna transkrypcja próbki"
```

### 6.9. Łączenie lektora z filmem

```bash przepis-bez-uruchomienia
# powód: wymaga filmu klienta jako wejścia
ffmpeg -i film.mp4 -i lektor_n.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 film_z_lektorem.mp4
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak pliku wynikowego | zapis do katalogu tylko do odczytu | `--out` w katalogu roboczym |
| zbyt wolna synteza | za mało wątków | `LEKTOR_WATKI` |
| głos inny przy każdym uruchomieniu | brak `--voice-ref` | podaj próbkę głosu |
| klon brzmi inaczej niż próbka | niedokładna transkrypcja | dokładny `--reference-text` |
| częstotliwość wyniku rośnie po normalizacji | brak `-ar` | `ffmpeg-normalize … -ar 48000` |
| lektor zbyt cichy lub głośny | brak normalizacji | `ffmpeg-normalize` do celu platformy |
| wynik w katalogu domowym | zapis poza katalogiem roboczym | ścieżka w projekcie lub `$TMPDIR` |
| licencja niekomercyjna | użyto `lektor-omnivoice` | `lektor-moss-nano` albo `lektor-audio8` |

## 8. Weryfikacja wyniku

- Plik WAV istnieje i ma niezerowy rozmiar.
- Częstotliwość próbkowania wynosi 48000 Hz (`sox --i -r`).
- Długość nagrania jest dodatnia (`sox --i -D`).
- Wynik przesłuchano w całości lub w próbkach z początku, środka i końca.
- Wymowa nazw własnych i liczb jest poprawna.
- Głos jest stały w całej serii (ta sama próbka).
- Po normalizacji głośność mieści się w celu platformy.
- Przy klonie nagranie porównano z próbką.

## 9. Licencja programu

Model MOSS-TTS-Nano 100M ma licencję Apache-2.0.
Licencja zezwala na dowolne użycie, w tym komercyjne.
Silnik audio.cpp i nakładka działają lokalnie.

Licencja nie dotyczy głosów osób trzecich.
Klon głosu wymaga zgody osoby, do której głos należy.
Wagi `lektor-omnivoice` mają inną licencję (CC-BY-NC) i nie nadają się do prac komercyjnych.

## 10. Procedury krok po kroku

### 10.1. Lektor do filmu klienta

1. Przygotuj tekst lektora, podzielony na zdania.
2. Przygotuj próbkę głosu (za zgodą) albo użyj losowego głosu do szkicu.
3. Uruchom `lektor-moss-nano --text "…" --out lektor.wav --voice-ref probka.wav --reference-text "…"`.
4. Przesłuchaj wynik i popraw tekst tam, gdzie wymowa odbiega.
5. Zmierz i dopasuj głośność: `ffmpeg-normalize lektor.wav -o lektor_n.wav -t -16 -tp -1.5 -ar 48000 -f`.
6. Połącz z obrazem poleceniem `ffmpeg`.

### 10.2. Stały głos serii

1. Przygotuj jedną próbkę głosu i jej transkrypcję.
2. Podawaj tę samą próbkę w każdym wywołaniu.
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
2. Dla komercji wybierz `lektor-moss-nano` albo `lektor-audio8`.
3. Gdy ważna jest pamięć lub czas, wybierz `lektor-moss-nano`.
4. Dla rzadkiego języka użyj `lektor-omnivoice`, tylko niekomercyjnie.
5. Dla szkicu bez klonu użyj `piper`.
6. Zapisz wybór w raporcie dostawy.

### 10.5. Nadanie barwy lektorowi

1. Wygeneruj lektora `lektor-moss-nano`.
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
3. Zmień próbkę głosu albo opcje `--temperature` i `--max-tokens`.
4. Wygeneruj zdania ponownie i porównaj.

### 10.9. Kontrola przed oddaniem

1. Sprawdź częstotliwość i długość.
2. Przesłuchaj plik w całości.
3. Zmierz głośność i true peak.
4. Zapisz parametry (próbka, cel głośności) w raporcie dostawy.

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
| RTF | stosunek czasu syntezy do długości nagrania |
| safetensors | format wag modelu |
| tokenizer | moduł dzielący tekst na jednostki dla modelu |
| audio.cpp | silnik uruchamiający modele mowy na procesorze |
| LUFS | jednostka głośności całkowitej |
| true peak | szczytowa wartość próbki po interpolacji |
| OpenMOSS | zespół, który opracował model MOSS-TTS-Nano |

## 12. Najczęstsze pytania

**Czy program działa bez internetu?**
Tak. Model leży na serwerze, a synteza odbywa się lokalnie.

**Czy mogę używać wyniku komercyjnie?**
Tak. Wagi MOSS-TTS-Nano mają licencję Apache-2.0.

**Jakie języki obsługuje model?**
Dziewiętnaście języków, w tym polski.

**Jaką częstotliwość ma wynik?**
48 kHz.

**Ile pamięci zużywa program?**
Około 1 GB.

**Czy synteza jest szybsza niż czas rzeczywisty?**
Tak. RTF wynosi około 0,85.

**Jak sklonować głos?**
Podaj `--voice-ref` z próbką i `--reference-text` z jej transkrypcją.

**Czy potrzebna jest zgoda właściciela głosu?**
Tak. Klon głosu wykonuj wyłącznie za zgodą osoby, do której głos należy.

**Dlaczego głos jest inny przy każdym uruchomieniu?**
Bez `--voice-ref` głos jest losowy. Podaj próbkę.

**Do czego służy `--metrics`?**
Wypisuje miary czasu syntezy.

**Gdzie zapisać wynik?**
W katalogu roboczym albo w katalogu projektu, nie w katalogu programu.

**Jak zmienić liczbę wątków?**
Zmienną `LEKTOR_WATKI`; domyślnie 16.

**Czym różni się od `lektor-audio8`?**
`lektor-audio8` daje WAV 44,1 kHz mono i działa wolniej niż czas rzeczywisty, a `lektor-moss-nano` jest lżejszy i szybszy.

**Czy mogę użyć `lektor-omnivoice` w pracy komercyjnej?**
Nie. Jego wagi mają licencję CC-BY-NC.

**Jak połączyć lektora z filmem?**
Znormalizuj z `-ar 48000` i połącz poleceniem `ffmpeg`, kopiując obraz.

## 13. Lista kontrolna przed oddaniem

- [ ] Wynik zapisano w katalogu roboczym lub projektu.
- [ ] Podano `--voice-ref`, jeśli głos ma być stały.
- [ ] Przy klonie jest zgoda właściciela głosu.
- [ ] Transkrypcja próbki jest dokładna.
- [ ] Częstotliwość zgodna z zamówieniem.
- [ ] Wymowę przesłuchano w całości.
- [ ] Głośność dobrano do platformy i zmierzono.
- [ ] Przy normalizacji podano `-ar`.
- [ ] Licencja modelu pasuje do przeznaczenia.
- [ ] Parametry zapisano w raporcie dostawy.
- [ ] Pliki próbne usunięto poleceniem `rm`.
- [ ] Próbki głosu osób trzecich nie zostały w projekcie.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/nakladka-i-opcje-audiocpp.md](references/nakladka-i-opcje-audiocpp.md) | gdy potrzebujesz opcji nakładki, ustawienia wątków, położenia wag albo oceny czasu syntezy |
| [references/klon-glosu-i-dostawa.md](references/klon-glosu-i-dostawa.md) | gdy klonujesz głos, wybierasz lektora lub przygotowujesz plik do dostawy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lektor-moss-nano` · danaco-id-0505 · plik `SKILL.md`
