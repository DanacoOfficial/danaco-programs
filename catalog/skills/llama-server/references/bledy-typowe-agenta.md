---
skill: llama-server
danaco-id: danaco-id-0040
program: llama-server
plik: references/bledy-typowe-agenta.md
temat: "Błędy agenta przy lokalnym modelu: złe i dobre postępowanie"
---

# Błędy typowe agenta przy lokalnym modelu

Kiedy czytać ten plik: przed zbudowaniem potoku na lokalnym modelu i przed ogłoszeniem, że działa.

## 1. Lokalny model do zadania, które robi Claude

Słabo: agent stawia serwer, żeby streścić jeden dokument jawny albo napisać mail. Dobrze: pisanie, streszczanie i
kod robi Claude w sesji; serwer uruchamiasz dla danych poufnych i pracy masowej (`kiedy-lokalny-model.md`).

## 2. Ocena na jednej odpowiedzi

Słabo: jedno udane zapytanie i komunikat „działa”. Dobrze: 10–20 przykładów z wzorcową odpowiedzią, liczba
trafionych pól i tempo (`ocena-na-zadaniach.md`). Jedna odpowiedź nie mówi nic o błędach rzadkich.

## 3. Prompt bez ograniczenia wyjścia

Słabo: „zwróć JSON” i `json.loads` na wyniku; co któraś odpowiedź ma wstęp albo urwaną klamrę. Dobrze: schemat albo
gramatyka (`wyjscie-ustrukturyzowane.md`), `temperature` 0, `n_predict` z zapasem.

## 4. `response_format` w rozmowie bez próby

Słabo: kod wysyła `response_format` do `/v1/chat/completions` i dostaje 400 `Failed to initialize samplers`.
Dobrze: jedno zapytanie próbne na modelu; przy 400 droga `/apply-template` + `/completion` z `json_schema`.

## 5. Zaufanie do formy zamiast treści

Gramatyka gwarantuje, że `nip_sprzedawcy` ma dziesięć cyfr, nie że to NIP z faktury. Dobrze: sprawdzaj w kodzie
sumę kontrolną NIP, zgodność netto + VAT = brutto, daty w zakresie, a rozbieżność kieruj do człowieka.

## 6. Streszczenie z limitem długości

Model ignoruje „najwyżej 40 słów” częściej, niż się spodziewasz. Dobrze: licz słowa w kodzie, przy przekroczeniu
ponów z niższym `n_predict` albo przekaż wynik Claude do skrócenia (jeśli dane wolno).

## 7. Serwer bez klucza i bez zatrzymania

Słabo: `--host 0.0.0.0`, brak `--api-key-file`, serwer po zadaniu działa dalej i trzyma 12 GB. Dobrze: 127.0.0.1,
klucz w pliku 600, `trap` zatrzymujący serwer (`scripts/serwer-proba.sh stop`).

## 8. Czekanie bez pomiaru

Słabo: partia 5000 dokumentów puszczona bez próby; po godzinie okazuje się, że to 40 godzin. Dobrze: dziesięć
dokumentów, odczyt `timings`, mnożenie, decyzja o wątkach, slotach albo mniejszym modelu.

## 9. Kontekst ucinany po cichu

Słabo: `-c 4096 -np 4` i dokument 3000 tokenów. Dobrze: `/tokenize` na najdłuższym dokumencie, `-c` = suma slotów.

## 10. Osadzenia przez llama-server

MMLW i bge-m3 nie są w GGUF; osadzenia po polsku liczy `python-wiedza` albo `osadzenia-pl`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `llama-server` · danaco-id-0040 · plik `references/bledy-typowe-agenta.md`
