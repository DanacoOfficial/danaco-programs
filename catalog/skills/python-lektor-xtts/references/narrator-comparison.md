---
skill: python-lektor-xtts
danaco-id: danaco-id-1281
program: python-lektor-xtts
plik: references/narrator-comparison.md
temat: "Pomiar XTTS-v2 wobec VoxCPM2 i Chatterbox na tym samym polskim tekście: czas, pamięć, Audiobox, błędy słów"
---

# XTTS-v2, VoxCPM2 i Chatterbox na tym samym tekście

## Kiedy czytać ten plik

Czytaj, gdy wybierasz lektora po polsku albo chcesz wiedzieć, czego oczekiwać po XTTS. Pomiar jednorazowy (10.10.2026), wskazówka, nie ranking.

## Warunki

Tekst: cztery zdania sklepu ogrodniczego (34 słowa). Wszystkie trzy modele na CPU, 16 wątków, serwer obciążony (load 30–67), jedna próbka na model. XTTS: głos `Claribel Dervla`,
temperatura 0,65. VoxCPM: opis „(Spokojny kobiecy głos)”, ziarno 7. Chatterbox: język `pl`, ekspresja 0,5. Ocena jakości: `audiobox-aesthetics`; treść: transkrypcja `whisperx`
porównana ze wzorcem (odsetek błędnych słów).

## Wyniki

| Miara | XTTS-v2 | VoxCPM2 | Chatterbox |
|---|---|---|---|
| czas razem z wczytaniem modelu | 86 s | 118 s | 121 s |
| długość nagrania | 17,8 s | 14,6 s | 11,3 s |
| czas na sekundę mowy | 4,8 s | 8,1 s | 10,7 s |
| pamięć w szczycie | 4,3 GB | 11,3 GB | 6,9 GB |
| próbkowanie | 24 kHz | 48 kHz | 24 kHz |
| Audiobox PQ (jakość produkcji) | 8,03 | 7,62 | 7,98 |
| Audiobox CE (przyjemność) | 6,30 | 5,54 | 6,28 |
| Audiobox CU (użyteczność) | 6,94 | 6,42 | 6,94 |
| odsetek błędnych słów | 0,059 (2 z 34) | 0,059 | 0,059 |

Błędy rozpoznane w nagraniach: XTTS opuścił „W” i „tylko”; VoxCPM zamienił „zniżki” na „zniszki” i opuścił „tylko”; Chatterbox zamienił „nasiona” na „nasiane” i opuścił „tylko”. Różnica
w czasie na sekundę mowy wynika głównie z mniejszego modelu XTTS (1,9 GB wag); XTTS mówi też wolniej niż VoxCPM i Chatterbox (17,8 s przy tej samej treści wobec 14,6 s i 11,3 s).

## Klon z próbki

Próbka 8 s (wycięta z nagrania VoxCPM, PQ 7,24) dała klon 21,3 s w 110 s (13 s wczytania modelu) z PQ 7,77, CE 5,96, CU 6,53 i 4,3 GB pamięci.

## Wniosek

XTTS-v2 jest najlżejszym i najszybszym lektorem neuronowym z klonem głosu na tym serwerze i dorównuje Chatterboxowi w ocenie jakości; VoxCPM zostaje jedynym wyborem dla głosu z opisu bez próbki
i dla 48 kHz, Chatterbox dla sterowania ekspresją i znaku wodnego. Wszystkie trzy mylą pojedyncze słowa, więc materiał oddawany wymaga odsłuchu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lektor-xtts` · danaco-id-1281 · plik `references/narrator-comparison.md`
