---
skill: llama-server
danaco-id: danaco-id-0040
program: llama-server
plik: references/kontekst-i-watki.md
temat: "Kontekst, sloty i wątki na CPU: jak dobrać opcje"
---

# Kontekst, sloty i wątki na CPU

Kiedy czytać ten plik: serwer jest wolny, brakuje kontekstu albo dzielisz serwer z innymi procesami.

## Co ogranicza tempo

Generowanie tokenu czyta cały model z pamięci, więc tempo zależy od przepustowości pamięci i rozmiaru pliku, a
nie od liczby rdzeni. Odczyt promptu (prefill) jest obliczeniowy i rośnie z liczbą wątków. Skutek:

| Etap | Od czego zależy | Co pomaga |
|---|---|---|
| prefill (`prompt_per_second`) | rdzenie, długość promptu | więcej wątków (do 8–16), krótszy prompt, `cache_prompt` dla wspólnego początku |
| generowanie (`predicted_per_second`) | pamięć, rozmiar modelu | mniejszy model lub kwantyzacja, krótsza odpowiedź |

Pole `timings` każdej odpowiedzi podaje oba tempa; mierz je tam, nie stoperem.

## Opcje

| Opcja | Zasada |
|---|---|
| `-t` | 8 na współdzielonym serwerze; ponad 8 zwykle nie przyspiesza generowania, a zabiera rdzenie innym |
| `-c` | suma kontekstu wszystkich slotów; model nie widzi więcej niż `-c / -np` na zapytanie |
| `-np` | liczba równoległych zapytań; każdy slot dostaje `-c / -np` tokenów |
| `--cache-ram`, `cache_prompt` | powtarzający się początek (instrukcja, schemat) liczony raz |
| `-ngl` | bez znaczenia: serwer pracuje na CPU |

## Ile kontekstu

Policz tokeny przed startem: `POST /tokenize` na najdłuższym dokumencie plus instrukcja plus odpowiedź. Polski
tekst to ok. 1 token na 3–4 znaki; zdanie testowe „Zażółć gęślą jaźń” to 12 tokenów. Zapas 25% na
szablon rozmowy. Faktura jednostronicowa mieści się w 800–1200 tokenach, strona A4 prozy w ok. 900.

Długi dokument tnij na części z zakładką i scalaj wynik w kodzie. Kontekst rośnie liniowo w pamięci i kwadratowo w
czasie prefill, więc `-c 32768` na CPU oznacza minuty przed pierwszym tokenem.

## Wątki a równoległość

Jeden slot z 8 wątkami daje największe tempo pojedynczego zapytania. Cztery sloty po 8 wątków nie dadzą
czterokrotnego przepustowości, bo pamięć jest wspólna: sloty opłacają się, gdy zapytań jest dużo i krótkich
(klasyfikacja), a nie przy długich odpowiedziach. Zmierz: uruchom `ocena-zadan.py` przy `-np 1` i przy `-np 4`
i porównaj czas całości.

## Obciążony serwer

Na współdzielonym serwerze (obciążenie ponad 30) tempo spada kilkukrotnie: ten sam Bielik dawał 1,3 tokenu/s przy
4 wątkach i obciążeniu, a przy wolnych 16 wątkach ok. 5. Wniosek: planując partię, zmierz tempo na pierwszych
dziesięciu dokumentach i dopiero wtedy ustal, czy 5000 dokumentów zmieści się w nocy.

## Pamięć

Bielik 11B Q4_K_M zajmuje ok. 12 GB razem z buforem kontekstu, PLLuM 12B podobnie, EuroLLM 22B ponad 14 GB (sam plik) plus kontekst. Jeden
ciężki model naraz; próbę powyżej 4 GB puszczaj przez `ciezka-proba.sh`, jeśli pracujesz w sesji domknięcia
katalogu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `llama-server` · danaco-id-0040 · plik `references/kontekst-i-watki.md`
