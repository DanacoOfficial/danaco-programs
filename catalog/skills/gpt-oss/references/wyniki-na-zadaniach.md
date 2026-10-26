---
skill: gpt-oss
danaco-id: danaco-id-1280
program: gpt-oss
plik: references/wyniki-na-zadaniach.md
temat: "Wyniki gpt-oss-20b na siedmiu zadaniach po polsku: czasy, błędy, porównanie z Bielikiem, PLLuM i Qwen3"
---

# Wyniki gpt-oss na zadaniach po polsku

## Kiedy czytać ten plik

Czytaj, gdy wybierasz między `gpt-oss`, `bielik`, `pllum` i `qwen3` albo chcesz wiedzieć, jakiej jakości odpowiedzi oczekiwać. Pomiar jednorazowy (10.10.2026, jedna próbka na zadanie,
temperatura 0,3, rozumowanie `low`, serwer `llama-server` z `--jinja`, 16 wątków, load serwera 20–95); wskazówka, nie ranking.

## Parametry

| Model | Plik | Wczytanie promptu (tok/s) | Generowanie (tok/s) | Pamięć w szczycie |
|---|---|---|---|---|
| gpt-oss-20b | MXFP4, 11,3 GiB | 63,6 | 8,58 | 21,9 GB |
| Qwen3-30B-A3B | Q4_K_M, 17,3 GiB | 101,5 | 12,47 | 31,9 GB |
| Bielik 11B v3 | Q4_K_M, 6,3 GiB | 70,3 | 3,10 | 11,8 GB |
| PLLuM 12B chat | i1-Q4_K_M, 7,0 GiB | 68,4 | 2,65 | 12,5 GB |

## Zadania i czasy gpt-oss

| Zadanie | Tokeny razem z rozumowaniem | Czas | Tempo (tok/s) | Wynik |
|---|---|---|---|---|
| hasła dla piekarni | 91 | 39,2 s | 2,45 | trzy dobre hasła z Krakowem |
| odpowiedź z kontekstu (3 pytania) | 37 | 7,9 s | 8,71 | poprawne, trzecie „brak informacji” |
| ekstrakcja do JSON | 173 | 30,7 s | 6,45 | poprawna, w ogrodzeniu markdown, „hybrydowa” |
| korekta tekstu | 118 | 22,7 s | 5,83 | poprawna |
| arytmetyka (rabat 15%, reszta) | 367 | 44,2 s | 8,62 | 14,30 zł, rozwiązanie krok po kroku |
| formalny akapit oferty | 167 | 23,3 s | 7,56 | poprawny, krótki |
| streszczenie w dwóch zdaniach | 128 | 23,3 s | 6,17 | poprawne |

Pierwsze zadanie wypadło najwolniej, bo obciążenie serwera było wtedy najwyższe. Pozostałe sześć mieści się w 8–45 s.

## Porównanie błędów

| Zadanie | gpt-oss | Bielik | PLLuM | Qwen3 |
|---|---|---|---|---|
| odpowiedź z kontekstu | poprawnie | poprawnie | zbędny wiersz „Brak informacji.” na początku | poprawnie |
| arytmetyka | 14,30 zł | 14,30 zł | błąd, 41,72 zł | 14,30 zł |
| formalny akapit oferty | poprawny | poprawny, ucięty limitem | poprawny | pomylone polecenie: ogłoszenie szkoły |
| korekta | poprawna | poprawna | poprawna | zmieniony wyraz |

## gpt-oss-120b na tych samych zadaniach

Pomiar 11.10.2026 (`llama-server` z `--jinja`, 16 wątków, rozumowanie `low`, temperatura 0,3, limit tokenów zadania powiększony o 1500 na rozumowanie; load serwera 29–80). Plik MXFP4 59,0 GiB,
pamięć w szczycie 79 GB (llama-bench), wczytanie promptu 23 tok/s, generowanie w llama-bench przy load 70 tylko 1,1 tok/s (±0,9), na zadaniach 1,9–8,3 tok/s (najszybsze przy load poniżej 35).

| Zadanie | Tokeny razem | Czas | Tempo (tok/s) | Wynik |
|---|---|---|---|---|
| hasła dla piekarni | 78 | 53,5 s | 1,93 | trzy dobre hasła, bez ozdobników |
| odpowiedź z kontekstu | 111 | 28,4 s | 4,57 | poprawne, trzecie „brak informacji” |
| ekstrakcja do JSON | 133 | 29,2 s | 5,76 | poprawna, czysty JSON bez ogrodzenia |
| korekta tekstu | 109 | 16,5 s | 7,75 | poprawna |
| arytmetyka | 467 | 60,0 s | 8,00 | 14,30 zł, rozwiązanie w ośmiu krokach |
| formalny akapit oferty | 218 | 29,0 s | 7,88 | pełny, formalny, około 80 słów |
| streszczenie | 137 | 19,4 s | 8,25 | poprawne, dwa zdania |

Wniosek: 7 z 7 zadań bez poważnego błędu i bez zaburzonych znaków diakrytycznych (20b pomylił „Wiśla”). Przy limicie tokenów zadania bez zapasu na rozumowanie odpowiedź bywa ucięta (pierwszy przebieg
bez zapasu zwrócił puste odpowiedzi): przy `GPTOSS_TOKENY` daj 1000 i więcej.

## Zmierzone dodatkowo na nakładce

| Wywołanie | Czas | Uwaga |
|---|---|---|
| zdanie o Wiśle z `GPTOSS_MYSLENIE=1` | 24 s razem z wczytaniem | rozumowanie 5 zdań po angielsku, w odpowiedzi „Wiśla” |
| odpowiedź z kontekstu, 8 wątków | 17 s | „O ósmej.” |
| JSON z instrukcją „bez ogrodzeń” | 21 s | czysty JSON, stanowisko „kierowca kat. C” |
| arytmetyka na `low`, `medium`, `high` | 12, 13, 13 s | ten sam wynik 14,30 zł; rozumowanie 192, 247 i 335 znaków |
| limit 20 tokenów | kilka sekund po wczytaniu | kod 1 i komunikat o braku odpowiedzi końcowej |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gpt-oss` · danaco-id-1280 · plik `references/wyniki-na-zadaniach.md`
