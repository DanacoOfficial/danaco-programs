---
skill: freesound
danaco-id: danaco-id-0500
program: freesound
plik: references/pomiary-i-obrobka-efektow.md
temat: "Freesound: wyniki pomiarów wyszukiwania i pobierania, format pobranego pliku, głośność i cisza w efektach, łańcuch obróbki do montażu"
---

# Pomiary i obróbka efektów z Freesound

**Kiedy czytać ten plik.** Sięgnij po niego, gdy pobrany efekt trzeba przygotować do montażu, oceniasz czas i wielkość wyniku albo chcesz wiedzieć, czego się spodziewać po pobraniu. Pomiary z 02.10.2026.

## Wyniki pomiarów

| Polecenie | Czas | Wynik |
|---|---|---|
| `freesound szukaj "door knock" -n 5` | 0,2 s | 5 dźwięków CC0: identyfikator, długość, licencja, autor, nazwa |
| `freesound szukaj … --max-s 3` | jak wyżej | wynik zawężony do krótkich dźwięków |
| `freesound pobierz 347142 -o d` | około 1 s | podgląd HQ w MP3 44,1 kHz stereo, około 200 kb/s, oraz plik `.json` |

Plik `.json` zawiera licencję, autora, adres strony i tagi.
Oryginał w WAV wymaga pełnej autoryzacji OAuth2, której klient nie obsługuje, więc dostajesz podgląd HQ.

## Głośność pobranych efektów jest przypadkowa

Cztery pobrane nagrania „door knock” miały:

| Cecha | Zakres |
|---|---|
| głośność całkowita | −32,0 / −24,1 / −20,9 / −14,9 LUFS |
| szczyt | od −14,1 do +1,1 dBFS (przester w MP3) |
| cisza na początku | do 0,7 s |
| przerwy w jednym nagraniu | kilka sekund |

Wniosek: nigdy nie wstawiaj surowego pobrania do montażu.

## Łańcuch obróbki przed montażem

```
ffmpeg -i efekt.mp3 -af "silenceremove=start_periods=1:start_threshold=-50dB,loudnorm=I=-20:TP=-1.5" -ar 48000 efekt_norm.wav
ffmpeg -hide_banner -nostats -i efekt_norm.wav -af ebur128=peak=true -f null - 2>&1
```

- Pierwsze polecenie usuwa ciszę z początku, normalizuje do −20 LUFS z sufitem −1,5 dBTP i ustawia 48 kHz.
- Drugie mierzy wynik; w wyjściu szukaj podsumowania z głośnością i szczytem.
- Sprawdzony przykład (nagranie 347142): z −14,9 LUFS i +1,1 dBFS na −20,7 LUFS i −4,5 dBFS, cisza z początku usunięta.

## Docelowa głośność

| Zastosowanie | Cel |
|---|---|
| efekty interfejsu i makiet | −20 do −18 LUFS |
| efekt w miksie z mową | 6–10 LU ciszej niż głos |

Do serii efektów użyj `ffmpeg-normalize` z jawnym `-ar 48000`.

## Kolejność obróbki

1. Pobranie podglądu HQ i zapis pliku `.json`.
2. Przycięcie ciszy z początku (`silenceremove`).
3. Normalizacja do celu efektów (`loudnorm`, −20 LUFS, sufit −1,5 dBTP).
4. Ustawienie częstotliwości 48 kHz dla wideo (`-ar 48000`).
5. Pomiar wyniku (`ebur128=peak=true`) i zapis parametrów w raporcie dostawy.
6. Dopiero potem miks z mową i muzyką.

## Co sprawdzić po pobraniu

1. Obok pliku audio leży plik `.json`; zachowaj go w dokumentacji projektu.
2. Pole licencji w `.json` zgadza się z oczekiwaniem (CC0, a przy innej licencji także autor w materiale).
3. Długość nagrania odpowiada potrzebie (`--max-s` zawęża wyszukiwanie).
4. Szczyt po obróbce nie przekracza sufitu.
5. Cisza początkowa jest usunięta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `freesound` · danaco-id-0500 · plik `references/pomiary-i-obrobka-efektow.md`
