---
skill: llama-server
danaco-id: danaco-id-0040
program: llama-server
plik: references/dobor-modelu-i-kwantyzacji.md
temat: "Dobór modelu GGUF i kwantyzacji do zadania po polsku"
---

# Dobór modelu i kwantyzacji

Kiedy czytać ten plik: wybierasz model do zadania po polsku albo zastanawiasz się, czy inna kwantyzacja pomoże.

## Modele obecne na serwerze (`/danaco-nexus/danaco-programs/modele/tekst/`)

| Model | Plik | Rozmiar | Mocna strona | Uwagi |
|---|---|---|---|---|
| Bielik 11B v3 Instruct | `bielik-11b-v3-instruct-gguf/Bielik-11B-v3.0-Instruct.Q4_K_M.gguf` | 6,7 GB | polszczyzna ogólna, instrukcje, ekstrakcja | domyślny wybór po polsku |
| PLLuM 12B chat 2512 | `pllum-12b-chat-2512-gguf/PLLuM-12B-chat-2512.i1-Q4_K_M.gguf` | 7,5 GB | polskie teksty urzędowe i administracyjne | wariant `i1` (macierz ważności), nieco wolniejszy |
| EuroLLM 22B Instruct | `eurollm-22b-instruct-gguf/EuroLLM-22B-Instruct-2512-Q4_K_M.gguf` | 13,7 GB | wiele języków europejskich, tłumaczenia | plik dwa razy większy, więc proporcjonalnie wolniejszy; nie mierzony w tej paczce |

Na dysku są wyłącznie warianty Q4_K_M. Innych kwantyzacji nie ma; nie zakładaj, że Q8 albo Q5 leży obok.
Modele osadzeń i rerankingu (MMLW, bge-m3, bge-reranker) nie są w GGUF: liczy je `python-wiedza` albo
`osadzenia-pl`, nie `llama-server`.

## Reguła wyboru

1. Zacznij od Bielika. Zmierz na 10–20 własnych przykładach skryptem `scripts/ocena-zadan.py` (wzorzec w
   `ocena-na-zadaniach.md`).
2. PLLuM wypróbuj, gdy tekst jest urzędowy (pisma, uchwały, regulaminy) albo Bielik myli się systematycznie na tej
   samej klasie. Wynik porównaj na tych samych przykładach, nie na wrażeniu z jednej odpowiedzi.
3. EuroLLM tylko dla tłumaczeń między językami europejskimi i tylko gdy tempo nie gra roli.
4. Większy model nie znaczy lepszy po polsku: o wyniku decyduje dopasowanie do zadania.

## Kwantyzacja

Q4_K_M to kompromis rozmiar/jakość: ok. 4,8 bita na wagę. Generowanie na CPU jest ograniczone przepustowością
pamięci, bo każdy token czyta cały model, więc tempo spada mniej więcej odwrotnie do rozmiaru pliku. Wniosek
praktyczny: wyższa kwantyzacja (Q6, Q8) dałaby małą poprawę trafności za cenę 1,5–2 razy mniejszego tempa i
dwukrotnej pamięci; niższa (Q3, Q2) przyspiesza, ale psuje liczby, NIP-y i nazwy własne, czyli to, co w
ekstrakcji liczy się najbardziej. Nowy plik GGUF pobieraj dopiero, gdy pomiar na własnych przykładach pokazał
konkretny błąd, który sprawdzony wariant by usunął.

## Nie wczytuje się

Plik `Qwen3-Embedding-0.6B-Q8_0.gguf` z pakietu muzyki nie wczytuje się (`key general.file_type has wrong type`).
Szczegóły i przepis w `SKILL.md`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `llama-server` · danaco-id-0040 · plik `references/dobor-modelu-i-kwantyzacji.md`
