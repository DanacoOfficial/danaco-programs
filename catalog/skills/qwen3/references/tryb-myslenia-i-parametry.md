---
skill: qwen3
danaco-id: danaco-id-1278
program: qwen3
plik: references/tryb-myslenia-i-parametry.md
temat: "Tryb myślenia, próbkowanie, limit tokenów, kontekst i pamięć qwen3"
---

# Tryb myślenia i parametry qwen3

## Kiedy czytać ten plik

Czytaj, gdy zadanie wymaga rozumowania krok po kroku, gdy odpowiedź jest ucinana albo gdy musisz dobrać próbkowanie, kontekst i liczbę wątków.

## Dwa tryby

| Tryb | Jak | Próbkowanie | Kiedy |
|---|---|---|---|
| bez myślenia (domyślny) | nakładka wstawia pusty blok `<think>` | temperatura 0,7, top-p 0,8, top-k 20 | hasła, ekstrakcja, streszczenie, odpowiedź z kontekstu |
| myślenie | `QWEN3_MYSLENIE=1` | temperatura 0,6, top-p 0,95, top-k 20 | liczenie, planowanie, kod, zadania z kilkoma krokami |

Opcje po treści zapytania (`--temp 0.1`) nadpisują próbkowanie z nakładki. Do ekstrakcji i odpowiedzi z kontekstu ustaw temperaturę 0,1.

## Zmierzone

| Zadanie | Tryb | Limit tokenów | Czas |
|---|---|---|---|
| 17 razy 23, tylko wynik (391) | myślenie | 1500 | 17 s (8 wątków) |
| pociąg dogania pociąg (120 i 180 km/h) | myślenie | 1200 | 249 s, odpowiedź ucięta w połowie |
| dwa zdania o Wiśle | bez myślenia | 200 | 17 s razem z wczytaniem |
| odpowiedź z kontekstu | bez myślenia | 60 | 23 s razem z wczytaniem |
| ekstrakcja do JSON (schemat) | bez myślenia | 150 | 8 s (8 wątków) |

Wczytanie modelu z dysku do pamięci podręcznej trwa 20–60 s; przy ciepłej pamięci kilka sekund. Rozumowanie jest po angielsku, odpowiedź po polsku.

## Limit tokenów

W trybie myślenia `QWEN3_TOKENY` obejmuje rozumowanie i odpowiedź. Zadanie z kilkoma krokami potrzebuje 1500–3000. Wynik `scripts/czysta-odpowiedz.py` z kodem 3 oznacza,
że rozumowanie nie zdążyło się zamknąć; z kodem 2 — że odpowiedź została ucięta. Zwiększ limit; nie skracaj polecenia.

## Kontekst i pamięć

`QWEN3_KONTEKST` domyślnie 8192 tokenów. Pamięć w szczycie 33 GB przy tym kontekście (zmierzone); większy kontekst dokłada pamięć na bufor KV, więc przy 32 tysiącach
tokenów zostaw zapas i sprawdź `free -g`. Dwa modele MoE naraz (qwen3 i gpt-oss) nie mieszczą się komfortowo obok innych prac serwera.

## Serwer zamiast nakładki

Przy wielu zapytaniach uruchom `llama-server -m MODEL --jinja -t 8 -c 8192 --port N` i wysyłaj żądania do `/v1/chat/completions`; tryb bez myślenia ustawia pole
`chat_template_kwargs` z `enable_thinking` równym `false`, a rozumowanie wraca w polu `reasoning_content`. `scripts/porownaj-zadania.py` robi to samo dla siedmiu zadań.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qwen3` · danaco-id-1278 · plik `references/tryb-myslenia-i-parametry.md`
