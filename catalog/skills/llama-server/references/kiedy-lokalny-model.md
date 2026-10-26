---
skill: llama-server
danaco-id: danaco-id-0040
program: llama-server
plik: references/kiedy-lokalny-model.md
temat: "Decyzja: model sesji czy lokalny model; kiedy lokalny ma sens"
---

# Kiedy lokalny model, a kiedy model sesji

Kiedy czytać ten plik: zanim uruchomisz serwer. Większość zadań z tekstem nie powinna trafiać do lokalnego modelu.

## Zasada

Do pisania, streszczania, analizy tekstu i kodu pierwszym wyborem jest **model bieżącej sesji**: pisze lepiej po
polsku, trzyma instrukcję, nie czeka minut na odpowiedź. Lokalny model (Bielik 11B, PLLuM 12B, EuroLLM 22B w
Q4_K_M na CPU) wybierasz tylko z powodu, którego model sesji spełnić nie może.

| Powód | Lokalny model | model sesji |
|---|---|---|
| dane nie mogą opuścić serwera (poufne umowy, dane osobowe klientów, akta) i nikt nie zgodził się na ich odczyt przez sesję | tak | nie dla tych danych |
| masowa, powtarzalna praca na tysiącach rekordów w potoku bez agenta (klasyfikacja zgłoszeń, ekstrakcja pól) | tak, po pomiarze trafności | za wolno i za drogo jako wywołanie na rekord |
| aplikacja projektu potrzebuje stałego punktu końcowego zgodnego z OpenAI bez chmury | tak | nie |
| jednorazowe streszczenie, redakcja, tłumaczenie, odpowiedź na pytanie | nie | tak |
| rozumowanie wieloetapowe, kod, plan | nie | tak |
| wyjście o stałym kształcie z pojedynczego dokumentu, dane jawne | zwykle nie, model sesji jest dokładniejszy | tak |

## Co mówią liczby

Pomiar na tym serwerze (zadania w `ocena-na-zadaniach.md`): lokalny model daje 1–3 tokenów na sekundę przy
obciążonym serwerze, więc jedna faktura z ekstrakcją trwa ok. minuty, a model sesji odpowiada w kilka sekund. Trafność na
prostych zadaniach z ograniczonym wyjściem jest wysoka (ekstrakcja pięciu pól i klasyfikacja do pięciu etykiet bez
pomyłki na próbie), natomiast streszczenie z wymaganymi faktami i limitem słów zawodzi częściej. Dlatego lokalny
model dostaje zadania **wąskie i sprawdzalne**, a nie otwarte pisanie.

## Pytania przed uruchomieniem

1. Czy dane naprawdę są poufne, czy tylko nie chce się ich wklejać? Jawny tekst idzie do modelu sesji.
2. Ile dokumentów? Poniżej kilkudziesięciu: model sesji, bez serwera.
3. Czy wynik da się sprawdzić maszynowo (schemat, lista kategorii, suma kontrolna)? Jeśli nie, nie wypuszczaj go bez
   człowieka.
4. Czy trzeba pisać po polsku tekst dla klienta? Lokalny model wyjdzie słabiej niż model sesji; przepisz wynik w sesji, o
   ile dane po anonimizacji wolno wysłać.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `llama-server` · danaco-id-0040 · plik `references/kiedy-lokalny-model.md`
