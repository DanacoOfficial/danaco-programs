---
skill: python-lektor-voxcpm
danaco-id: danaco-id-0526
program: python-lektor-voxcpm
plik: references/voice-description.md
temat: "Pisanie opisu głosu w nawiasie (Voice Design): budowa, wyniki zmierzone, kontrola ziarnami"
---

# Opis głosu w nawiasie (Voice Design)

## Kiedy czytać ten plik

Czytaj, gdy piszesz opis głosu albo wynik nie pasuje do koncepcji. Opis stoi w nawiasie na samym początku tekstu zdania
i jest doklejany do każdego zdania (skrypt `lektor_voxcpm.py` robi to sam).

## Budowa opisu

Kolejność: **kto** (płeć, wiek), **jak brzmi** (barwa, rejestr), **jak mówi** (tempo, emocja), **w jakiej okoliczności**
(jedno porównanie lub sytuacja). Jedno zdanie, kilka przecinków, bez list.

| Element | Przykład | Uwaga |
|---|---|---|
| kto | „Spokojny głos męski w średnim wieku” | wiek jako przedział, nie liczba |
| jak brzmi | „ciepły, niski” | dwie cechy wystarczą; więcej uśrednia |
| jak mówi | „wolne tempo” | tempo słowem jest wskazówką, nie gwarancją (zmierzono: `measurements.md`) |
| okoliczność | „jak w filmie dokumentalnym” | porównanie z gatunkiem daje rejestr, którego przymiotnik nie da |

Opis po polsku działa (wszystkie warianty serii powstały z opisów polskich). Dokumentacja modelu pokazuje opisy po angielsku;
porównania polskiego i angielskiego opisu paczka nie wykonała.

## Co zmierzono

Ta sama fraza, dwa opisy, trzy ziarna (`measurements.md`):

- Opis męski z „wolne tempo” dał 12,6, 13,3 i 16,0 znaków na sekundę dla trzech ziaren; opis kobiecy z „żywe tempo” 12,5.
  **Ziarno zmienia tempo bardziej niż słowo w opisie.**
- Głośność surowa ta sama koncepcja: −19,5 do −25,5 LUFS. Ocena PQ 7,24–7,66, CE 5,59–6,20: dwa z trzech ziaren były poniżej
  najlepszego o ponad próg remisu.
- Mediana wysokości głosu męskiego: 125, 129 i 164 Hz zależnie od ziarna.

Wniosek dla agenta: opis wyznacza kierunek (płeć, rejestr, nastrój); o konkretnym wariancie decyduje seria ziaren
i miary. Nie poprawiaj opisu, gdy zawinił los: dołóż ziarno. Nie poprawiaj ziarna, gdy zawinił opis: zmień kierunek.

## Zasady

1. **Okoliczność zamiast etykiety.** „Mówi półgłosem, po długim dniu” działa jak instrukcja reżyserska;
   „bardzo smutny” prowadzi do karykatury. Obie formy są hipotezą: sprawdzasz je serią i odsłuchem.
2. **Jedna dominanta emocji.** Dwie sprzeczne emocje („energiczny i spokojny”) model uśrednia.
3. **Stały opis w całym tekście.** Zmiana opisu w środku to zmiana głosu; używaj jej tylko na granicy akapitów
   i sprawdź łączenie odsłuchem (`koncepcja-glosu.md`, emocja z przebiegiem).
4. **Opis krótki.** Każde słowo opisu dopisuje się do wejścia modelu; długi opis nie jest dokładniejszy, tylko mniej stabilny
   (reguła ostrożności, nie pomiar).
5. **Opis przy klonie zmienia styl, nie barwę.** „(trochę szybciej, pogodnie)” z próbką (`voice-cloning.md`).
6. **Zapisz opis i ziarno w karcie głosu.** Bez nich wynik nie jest powtarzalny, a poprawka jednego zdania zmieni głos.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lektor-voxcpm` · danaco-id-0526 · plik `references/voice-description.md`
