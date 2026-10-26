---
skill: gpt-oss
danaco-id: danaco-id-1280
program: gpt-oss
plik: references/rozumowanie-i-limity.md
temat: "Poziomy rozumowania, limit tokenów, pamięć i serwer gpt-oss"
---

# Rozumowanie, limity i pamięć gpt-oss

## Kiedy czytać ten plik

Czytaj, gdy odpowiedź nie przychodzi (kod 1), gdy trzeba dobrać poziom rozumowania albo gdy planujesz pamięć i czas.

## Jak działa wyjście

Model najpierw pisze rozumowanie w kanale `analysis`, potem odpowiedź w kanale `final`. Nakładka uruchamia `llama-completion` z opcją `--special` (znaczniki kanałów widoczne w tekście),
wycina z wyjścia fragment po `<|channel|>final<|message|>` do znacznika końca i wypisuje go na stdout. `GPTOSS_MYSLENIE=1` kieruje rozumowanie na stderr. Bez kanału `final`
(limit tokenów skończył się w rozumowaniu) polecenie wypisuje komunikat na stderr i zwraca kod 1.

## Poziomy rozumowania

| Poziom | Kiedy | Zmierzone (arytmetyka z rabatem) |
|---|---|---|
| `low` (domyślny) | ekstrakcja, odpowiedź z kontekstu, streszczenie, krótkie liczenie | 12 s, rozumowanie 192 znaki |
| `medium` | zadania z kilkoma krokami | 13 s, 247 znaków |
| `high` | zagadki, planowanie, kod | 13 s, 335 znaków |

Na prostym zadaniu poziomy różnią się niewiele; różnica rośnie przy zadaniach, w których model rozważa warianty. Przy `medium` i `high` ustaw `GPTOSS_TOKENY` na 2000–4000.

## Limit tokenów

`GPTOSS_TOKENY` obejmuje rozumowanie i odpowiedź. Siedem zadań testowych na `low` zużyło 37–367 tokenów razem. Limit 900 (domyślny) wystarcza dla krótkich zadań; dla długiego tekstu
(akapit oferty, streszczenie dłuższego dokumentu) podnieś go do 1500–2500. Przy 8 tokenach na sekundę 1000 tokenów to około 2 minuty.

## Pamięć i czas

| Wielkość | Wartość (zmierzone) |
|---|---|
| plik modelu | 12,1 GB (11,3 GiB) |
| pamięć w szczycie | 21,9 GB przy kontekście domyślnym llama-bench |
| wczytanie promptu | około 64–88 tok/s |
| generowanie | 6–9 tok/s przy obciążonym serwerze, 12,4 tok/s przy wolnym |

gpt-oss-120b: plik 63,4 GB, pamięć w szczycie 79 GB (llama-bench), RSS procesu nakładki do 99 GB, pierwsze wczytanie po przerwie kilka minut. Nakładka odmawia (kod 2), gdy `MemAvailable` jest poniżej 70 GB.

Dwa modele MoE (`gpt-oss` i `qwen3`) naraz zajmują ponad 50 GB; uruchamiaj jeden i sprawdzaj `free -g`.

## Serwer zamiast nakładki

Przy wielu zapytaniach uruchom `llama-server -m MODEL --jinja -t 8 -c 8192 --port N`. Serwer zwraca rozumowanie w polu `reasoning_content`; poziom podaje pole żądania
`chat_template_kwargs` z kluczem `reasoning_effort`. `scripts/porownaj-zadania.py` wysyła w ten sposób siedem zadań i zapisuje tempo każdego.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gpt-oss` · danaco-id-1280 · plik `references/rozumowanie-i-limity.md`
