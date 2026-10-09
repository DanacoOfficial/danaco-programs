---
name: freesound
description: "freesound (klient API Danaco): wyszukiwanie i pobieranie efektów dźwiękowych z serwisu Freesound, domyślnie na licencji CC0, z plikiem .json z licencją, autorem, adresem i tagami; wymaga darmowego klucza FREESOUND_API_KEY (zmienna, plik z FREESOUND_API_KEY_FILE albo /etc/danaco/klucze/freesound). Sięgaj po freesound przy „whoosh do animacji”, „klik interfejsu CC0”, „ambient bez opłat licencyjnych”, „efekt, którego nie ma w zasobach lokalnych”. Pobrany podgląd HQ (MP3) ma przypadkową głośność i ciszę na początku, więc przed montażem zawsze przytnij i znormalizuj; inne licencje niż CC0 sprawdzaj w pliku .json. Efekt z opisu bez sieci wygeneruje python-stable-audio, efekty z banków stock znajdzie stock-szukaj."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program freesound: własny klient API Danaco; pobrane dźwięki mają licencje wskazane w pliku .json"
compatibility: "danaco-nexus: uruchamianie po nazwie; wymaga sieci i klucza API"
metadata:
  danaco-id: danaco-id-0500
  program: freesound
  dziedzina: dzwiek
  plik: SKILL.md
---

# freesound — efekty dźwiękowe CC0 z Freesound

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

`freesound` wyszukuje i pobiera efekty dźwiękowe z serwisu Freesound.
Domyślnie zwraca wyłącznie dźwięki na licencji CC0.
Obok każdego pobranego pliku zapisuje plik `.json` z licencją, autorem, adresem i tagami.
Jest cienkim klientem API w wersji Danaco, nie zawiera modeli ani własnych danych.

Program należy do rodziny wyszukiwania gotowych zasobów zamiast generowania nowych.
Pozostałe programy rodziny to `muzea-cc0` i `pixabay`.

### Kiedy użyć `freesound`

- whoosh, klik interfejsu, przejście albo ambient na licencji CC0;
- efekt, którego nie ma w zasobach lokalnych;
- krótki sygnał do animacji (opcja `--max-s` zawęża długość);
- zasób z dokumentem pochodzenia i licencji, gdy materiał idzie do klienta.

### Kiedy nie używać

- Efekt wygenerowany z opisu, bez sieci: `python-stable-audio` (`small-sfx`).
- Efekty i zdjęcia z banków stock: `stock-szukaj`.
- Zdjęcia, ilustracje i filmy: `pixabay`.
- Dzieła z domeny publicznej: `muzea-cc0`.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| efekt wygenerowany z opisu, bez sieci | `python-stable-audio` | tryb `small-sfx` |
| efekty i zdjęcia z banków stock | `stock-szukaj` | wiele źródeł naraz |
| zdjęcia, ilustracje, wektory, filmy | `pixabay` | wymaga klucza |
| dzieła z domeny publicznej | `muzea-cc0` | Met, AIC, Smithsonian |
| przycięcie i głośność pobranego efektu | `sox`, `ffmpeg-normalize` | przed montażem |
| montaż dźwięku z obrazem | `ffmpeg` | po normalizacji efektu |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/freesound` |
| Wersja | klient API |
| Klucz API | zmienna `FREESOUND_API_KEY`, plik z `FREESOUND_API_KEY_FILE` albo `/etc/danaco/klucze/freesound` |
| Opis w rejestrze | `danaco-id-0500`, dział `dzwiek` |
| Rodzina | wyszukiwanie zasobów CC0 i stock |

### Gdzie działa

- Program działa na danaco-nexus i wymaga dostępu do sieci.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-dzwiek`.
- Klucz czyta sam; nie wypisuj klucza na ekran ani do plików poza miejscami o prawach 0600.
- Wyniki pobieraj do katalogu projektu lub `$TMPDIR`, nie do katalogu domowego.

### Klucz API

- Klucz jest darmowy; rejestracja nie wymaga karty płatniczej.
- Bez klucza program kończy się komunikatem `Brak klucza API` i kodem 1.
- Z kluczem nieprawidłowym zwraca `Freesound: blad HTTP 401` z `Invalid token`.
- Szczegóły: `references/klucz-licencje-i-bledy.md`.

## 4. Opcje i wzorce wywołań

```
freesound szukaj FRAZA [-n LICZBA] [--licencja cc0|cc-by|wszystkie] [--max-s SEKUNDY]
freesound pobierz ID [-o KATALOG]
```

| Opcja | Znaczenie |
|---|---|
| `szukaj FRAZA` | wyszukuje dźwięki po frazie |
| `-n LICZBA` | liczba wyników |
| `--licencja cc0\|cc-by\|wszystkie` | filtr licencji; domyślnie CC0 |
| `--max-s SEKUNDY` | maksymalna długość dźwięku |
| `pobierz ID` | pobiera dźwięk o podanym identyfikatorze |
| `-o KATALOG` | katalog zapisu pobrania |
| `--help` | skrót opcji |

Pomiary, głośność i obróbkę opisuje `references/pomiary-i-obrobka-efektow.md`.
Klucz, licencje i błędy: `references/klucz-licencje-i-bledy.md`.

### Wzorce wywołań

Wyszukanie krótkich efektów:

```
freesound szukaj whoosh -n 10 --max-s 3
```

Wyszukanie z jawnym filtrem CC0:

```
freesound szukaj "door knock" -n 5 --licencja cc0
```

Pobranie dźwięku z plikiem licencji:

```
freesound pobierz 347142 -o efekty
```

Przygotowanie pobranego efektu do montażu:

```
ffmpeg -i efekt.mp3 -af "silenceremove=start_periods=1:start_threshold=-50dB,loudnorm=I=-20:TP=-1.5" -ar 48000 efekt_norm.wav
```

## 5. Zasady pracy

- **Domyślnie CC0.** Inne licencje wybieraj świadomie i sprawdzaj w pliku `.json`.
- **Zachowaj plik `.json`.** To dowód źródła i licencji z dnia pobrania; dołącz go do dokumentacji projektu.
- **Surowego pobrania nie wstawiaj do montażu.** Głośność jest przypadkowa, na początku bywa cisza, a w MP3 przester.
- **Efekty interfejsu: −20…−18 LUFS.** W miksie z mową efekt ma być 6–10 LU ciszej niż głos.
- **Wynik pobieraj do projektu.** Katalog domowy jest zamknięty do zapisu.
- **Nie wypisuj klucza.** Sprawdzaj obecność klucza komunikatem programu, nie jego wartością.
- **Podgląd HQ, nie oryginał.** Oryginał WAV wymaga autoryzacji OAuth2, której klient nie obsługuje.
- **Krótkie efekty z `--max-s`.** Bez limitu wyniki obejmują także wielominutowe nagrania.

### Co dostajesz po pobraniu

| Plik | Zawartość |
|---|---|
| `ID.mp3` (nazwa zależna od serwisu) | podgląd HQ: MP3 44,1 kHz stereo, około 200 kb/s |
| plik `.json` | licencja, autor, adres strony, tagi |

### Jak działa wyszukiwanie

1. Program składa zapytanie do API Freesound z frazą, limitem wyników i filtrem licencji.
2. Odpowiedź jest wypisywana jako lista: identyfikator, długość, licencja, autor, nazwa.
3. Polecenie `pobierz` pobiera podgląd HQ i zapisuje obok plik `.json` z metadanymi.

### Cele głośności efektów

| Zastosowanie | Cel |
|---|---|
| efekty interfejsu i makiet | −20 do −18 LUFS |
| efekt w miksie z mową | 6–10 LU ciszej niż głos |
| sufit szczytu | −1,5 dBTP |

## 6. Przepisy

Przepisy sprawdzają opcje programu i obróbkę efektu na dźwięku wygenerowanym przez `sox`.
Wyszukiwanie i pobieranie wymaga klucza i sieci, więc jest opisane jako przepis bez uruchomienia.

### 6.1. Próba działania z rejestru

```bash przepis
freesound --help > /dev/null 2>&1 && echo freesound-dziala
# oczekiwane: freesound-dziala
```

### 6.2. Pomoc opisuje wyszukiwanie i pobieranie

```bash przepis
freesound --help 2>&1 | awk '/szukaj/ {a = 1} /pobierz/ {b = 1} END {print (a && b) ? "szukaj-i-pobierz" : "brak"}'
# oczekiwane: szukaj-i-pobierz
```

### 6.3. Pomoc wyszukiwania opisuje filtr licencji i długość

```bash przepis
freesound szukaj --help 2>&1 | awk '/licencja/ {a = 1} /max-s/ {b = 1} END {print (a && b) ? "filtry-opisane" : "brak"}'
# oczekiwane: filtry-opisane
```

### 6.4. Klucz nieprawidłowy kończy się odmową

```bash przepis
echo "klucz-probny" > klucz.txt
FREESOUND_API_KEY_FILE=klucz.txt freesound szukaj whoosh > /dev/null 2>&1 || echo odmowa-oczekiwana
# oczekiwane: odmowa-oczekiwana
```

### 6.5. Obróbka efektu do 48 kHz

```bash przepis
sox -n -r 44100 -b 16 efekt.wav synth 1 sine 440 vol -3dB
ffmpeg -nostats -loglevel error -i efekt.wav -af "loudnorm=I=-20:TP=-1.5" -ar 48000 efekt_norm.wav
echo "czestotliwosc: $(sox --i -r efekt_norm.wav)"
# oczekiwane: czestotliwosc: 48000
```

### 6.6. Obróbka usuwa ciszę z początku

```bash przepis
sox -n -r 44100 -b 16 cisza.wav trim 0 0.5
sox -n -r 44100 -b 16 ton.wav synth 1 sine 440 vol -10dB
sox cisza.wav ton.wav efekt.wav
ffmpeg -nostats -loglevel error -i efekt.wav -af "silenceremove=start_periods=1:start_threshold=-50dB" przyciety.wav
sox --i -D przyciety.wav | awk '{print ($1 < 1.4) ? "cisza-usunieta" : "cisza-zostala"}'
# oczekiwane: cisza-usunieta
```

### 6.7. Pomiar głośności po obróbce

```bash przepis
sox -n -r 48000 -b 16 szum.wav synth 3 pinknoise vol -20dB
ffmpeg -nostats -i szum.wav -af ebur128 -f null - 2>&1 | awk '/^ +I:/ {v = $2} END {print (v < -10) ? "pomiar-ok" : "za-glosno"}'
# oczekiwane: pomiar-ok
```

### 6.8. Wyszukiwanie krótkich efektów

```bash przepis-bez-uruchomienia
# powód: wymaga klucza API i dostępu do sieci
freesound szukaj whoosh -n 10 --max-s 3
```

### 6.9. Pobranie dźwięku z plikiem licencji

```bash przepis-bez-uruchomienia
# powód: wymaga klucza API i dostępu do sieci
freesound pobierz 347142 -o efekty
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Brak klucza API`, kod 1 | brak klucza | `FREESOUND_API_KEY_FILE` albo prośba o klucz do właściciela |
| `blad HTTP 401`, `Invalid token` | klucz nieprawidłowy | poprawny klucz |
| efekt za cichy lub za głośny | przypadkowa głośność nagrań | normalizacja do −20 LUFS |
| przester w pobranym MP3 | szczyt do +1,1 dBFS | `loudnorm` z `TP=-1.5` |
| cisza na początku efektu | nagranie z ciszą do 0,7 s | `silenceremove` |
| inna licencja niż CC0 | filtr `cc-by` lub `wszystkie` | sprawdź `.json`, podaj autora |
| brak oryginału WAV | wymagana autoryzacja OAuth2 | użyj podglądu HQ |
| `Permission denied` przy zapisie | zapis w katalogu domowym | `-o` w katalogu projektu |

## 8. Weryfikacja wyniku

- Obok pliku audio leży plik `.json`.
- Pole licencji w `.json` odpowiada wybranemu filtrowi.
- Efekt po obróbce ma 48 kHz (`sox --i -r`).
- Głośność efektu mieści się w celu (`ebur128`).
- Szczyt nie przekracza −1,5 dBTP.
- Cisza początkowa jest usunięta.
- Efekt przesłuchano w kontekście miksu.
- Klucz nie pojawił się w żadnym pliku ani logu.

## 9. Licencja programu

`freesound` jest klientem API napisanym w Danaco.
Nie zawiera modeli ani danych z osobną licencją.

Licencje dotyczą pobranych dźwięków:

| Licencja | Skutek |
|---|---|
| CC0 | zero ograniczeń, atrybucja niewymagana |
| CC-BY | wymaga wymienienia autora |
| inne (opcja `wszystkie`) | mogą zabraniać użycia komercyjnego |

Regulamin serwisu może się zmieniać niezależnie od programu.
Zapis `.json` z dnia pobrania jest dowodem warunków, na jakich dźwięk trafił do projektu.

## 10. Procedury krok po kroku

### 10.1. Efekt do animacji

1. Wybierz frazę w języku angielskim, np. `whoosh`.
2. Uruchom `freesound szukaj whoosh -n 10 --max-s 3`.
3. Wybierz identyfikator i pobierz: `freesound pobierz ID -o efekty`.
4. Przytnij ciszę i znormalizuj do −20 LUFS z `-ar 48000`.
5. Dopasuj głośność do miksu i zachowaj plik `.json`.

### 10.2. Zestaw dźwięków interfejsu

1. Wyszukaj osobno klik, przełącznik i powiadomienie.
2. Pobierz po kilka kandydatów dla każdego.
3. Przesłuchaj i wybierz po jednym.
4. Znormalizuj wszystkie tym samym poleceniem, żeby miały równą głośność.
5. Zapisz zestaw i pliki `.json` w katalogu projektu.

### 10.3. Użycie licencji innej niż CC0

1. Uruchom wyszukiwanie z `--licencja cc-by`.
2. Pobierz dźwięk i odczytaj licencję i autora z `.json`.
3. Dodaj autora do materiału końcowego.
4. Zapisz decyzję w raporcie dostawy.

### 10.4. Brak klucza API

1. Odczytaj komunikat `Brak klucza API`.
2. Sprawdź, czy ustawiono `FREESOUND_API_KEY_FILE`.
3. Jeśli klucza nie ma, poproś właściciela o klucz i podaj, że jest darmowy.
4. Do czasu otrzymania klucza rozważ `python-stable-audio` albo `stock-szukaj`.

### 10.5. Przygotowanie efektu do montażu

1. Uruchom `ffmpeg` z `silenceremove` i `loudnorm=I=-20:TP=-1.5`.
2. Ustaw `-ar 48000`.
3. Zmierz wynik: `ffmpeg -nostats -i efekt_norm.wav -af ebur128=peak=true -f null -`.
4. Odczytaj głośność i szczyt z podsumowania.

### 10.6. Efekt pod mową

1. Znormalizuj mowę do celu platformy.
2. Znormalizuj efekt do −20 LUFS.
3. Obniż efekt o dalsze 6–10 LU względem głosu.
4. Zmiksuj i zmierz całość.

### 10.7. Dokumentacja pochodzenia

1. Skopiuj zawartość `.json` do dokumentacji projektu.
2. Zapisz datę pobrania.
3. Zapisz wybraną licencję i autora.
4. Przy zmianie regulaminu serwisu ten zapis dowodzi dawnych warunków.

### 10.8. Zamiast wyszukiwania: generowanie

1. Gdy nie ma klucza albo sieci, użyj `python-stable-audio` w trybie `small-sfx`.
2. Opisz efekt słowami.
3. Znormalizuj wynik tym samym łańcuchem co pobrane efekty.

### 10.9. Kontrola przed oddaniem

1. Przesłuchaj każdy efekt w kontekście miksu.
2. Zmierz głośność i szczyt.
3. Sprawdź, czy każdy plik ma towarzyszący `.json`.
4. Zapisz parametry w raporcie dostawy.

### 10.10. Sprzątanie

1. Usuń pliki próbne i surowe pobrania niepotrzebne po obróbce poleceniem `rm`.
2. Zostaw efekty końcowe wraz z plikami `.json`.
3. Usuń plik z kluczem próbnym, jeśli powstał.

### 10.11. Wybór frazy wyszukiwania

1. Opisz dźwięk jednym lub dwoma słowami po angielsku.
2. Zacznij od frazy ogólnej, np. `door`, i zawęź ją, np. `door knock`.
3. Dodaj `--max-s`, gdy potrzebujesz krótkiego sygnału.
4. Zwiększ `-n`, gdy wyników jest za mało do wyboru.
5. Zmień frazę na bliskoznaczną, gdy wyniki nie pasują.

### 10.12. Seria efektów jednym poleceniem obróbki

1. Zbierz pobrane pliki w jednym katalogu.
2. Zastosuj to samo polecenie `ffmpeg` do każdego pliku.
3. Zapisz wyniki w osobnym katalogu.
4. Zmierz losowo wybrane pliki.
5. Zapisz parametry obróbki w raporcie dostawy.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| Freesound | serwis z dźwiękami na wolnych licencjach |
| CC0 | zrzeczenie się praw autorskich, brak ograniczeń |
| CC-BY | licencja wymagająca podania autora |
| podgląd HQ | MP3 w dobrej jakości dostępny po samym kluczu |
| OAuth2 | pełna autoryzacja potrzebna do pobrania oryginału |
| LUFS | jednostka głośności całkowitej |
| dBTP | jednostka szczytu po interpolacji |
| `silenceremove` | filtr ffmpeg usuwający ciszę |
| `loudnorm` | filtr ffmpeg normalizujący głośność |
| plik `.json` | metadane pobrania: licencja, autor, adres, tagi |

## 12. Najczęstsze pytania

**Czy program wymaga klucza?**
Tak. Klucz jest darmowy.

**Gdzie podać klucz?**
W zmiennej `FREESOUND_API_KEY`, w pliku wskazanym przez `FREESOUND_API_KEY_FILE` albo w `/etc/danaco/klucze/freesound`.

**Jaką licencję mają wyniki?**
Domyślnie CC0. Opcja `--licencja` zmienia filtr.

**Czy muszę podać autora?**
Przy CC0 nie. Przy CC-BY tak.

**W jakim formacie dostaję dźwięk?**
Podgląd HQ w MP3 44,1 kHz stereo, około 200 kb/s.

**Czy mogę pobrać oryginał WAV?**
Nie przez ten klient. Oryginał wymaga autoryzacji OAuth2.

**Jak znaleźć krótki efekt?**
Dodaj `--max-s`, na przykład `--max-s 3`.

**Dlaczego efekt jest za cichy albo za głośny?**
Głośność nagrań jest przypadkowa. Znormalizuj ją przed montażem.

**Gdzie zapisać pobranie?**
W katalogu projektu, nie w katalogu domowym.

**Co robi plik `.json`?**
Przechowuje licencję, autora, adres i tagi pobranego dźwięku.

**Co zrobić bez klucza?**
Poproś właściciela o klucz albo użyj `python-stable-audio`.

**Czy fraza może być po polsku?**
Efekty opisuje się zwykle po angielsku, np. `whoosh`, `door knock`.

**Czy program działa bez sieci?**
Nie. Wymaga dostępu do API Freesound.

## 13. Lista kontrolna przed oddaniem

- [ ] Klucz nie został ujawniony w żadnym pliku ani logu.
- [ ] Wybrano właściwy filtr licencji.
- [ ] Obok każdego efektu jest plik `.json`.
- [ ] Autorzy z licencji CC-BY są wymienieni w materiale.
- [ ] Efekty przycięto i znormalizowano.
- [ ] Częstotliwość 48 kHz dla wideo.
- [ ] Szczyt nie przekracza −1,5 dBTP.
- [ ] Efekty przesłuchano w miksie.
- [ ] Wyniki zapisano w katalogu projektu.
- [ ] Parametry zapisano w raporcie dostawy.
- [ ] Pliki próbne usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/pomiary-i-obrobka-efektow.md](references/pomiary-i-obrobka-efektow.md) | gdy przygotowujesz pobrany efekt do montażu albo oceniasz wynik pobrania |
| [references/klucz-licencje-i-bledy.md](references/klucz-licencje-i-bledy.md) | gdy program zgłasza błąd klucza, wybierasz licencję lub źródło efektu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `freesound` · danaco-id-0500 · plik `SKILL.md`
