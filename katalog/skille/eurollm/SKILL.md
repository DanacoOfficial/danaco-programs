---
name: eurollm
description: "Tłumaczenie i redakcja tekstu wysokiej jakości lokalnie, poleceniem `eurollm` (EuroLLM-22B-Instruct, GGUF Q4_K_M, llama.cpp na CPU). Wielojęzyczny model UE mocny w tłumaczeniu na polski i z polskiego, z długim kontekstem. Sięgaj przy „przetłumacz na polski/na angielski”, „tłumaczenie literackie/wysokiej jakości”, „popraw tłumaczenie”, „przetłumacz długi dokument z zachowaniem kontekstu”, gdy Argos/Bergamot (szybkie modele NMT) dają zbyt dosłowny wynik. Licencja Apache-2.0 — użycie komercyjne bez ograniczeń."
license: Apache-2.0 (model EuroLLM-22B-Instruct-2512); llama.cpp — MIT
---

# eurollm — tłumaczenie i redakcja (EuroLLM-22B, CPU)

## 1. Do czego i kiedy
`eurollm` uruchamia model EuroLLM-22B-Instruct-2512 (GGUF Q4_K_M) przez llama.cpp na CPU.
Model wielojęzyczny Unii Europejskiej, szczególnie dobry w tłumaczeniu na polski i z polskiego
oraz w redakcji tekstu. Używaj do tłumaczeń o jakości literackiej/urzędowej i tam, gdzie liczy
się kontekst całego dokumentu, a szybkie modele NMT (Argos pl↔en, Bergamot) są zbyt dosłowne.

Do krótkich, błyskawicznych tłumaczeń pl↔en nadal szybszy jest `argos-translate`; `eurollm`
wybieraj dla jakości, długiego kontekstu i języków spoza pary pl-en.

## 2. Wywołanie
```sh
eurollm "Przetłumacz na polski, zachowaj ton formalny: <tekst>"
eurollm "Translate to English: <tekst po polsku>" -n 800
eurollm "Popraw styl i gramatykę: <tekst>"
# dłuższy dokument i kontekst:
EUROLLM_KONTEKST=16384 EUROLLM_TOKENY=2000 eurollm "Przetłumacz wiernie na polski: $(cat dokument.txt)"
```
Zmienne: `EUROLLM_SYSTEM` (prompt systemowy), `EUROLLM_WATKI` (16), `EUROLLM_TOKENY` (512),
`EUROLLM_KONTEKST` (8192), `EUROLLM_LOG=1` (dziennik llama.cpp na stderr). Szablon rozmowy: ChatML.

## 3. Pułapki
- Na CPU model liczy kilka tokenów/s (22 mld parametrów) — nadaje się do tłumaczeń wsadowych,
  nie do pracy interaktywnej na żywo. Długie teksty tłumacz partiami i podnieś `EUROLLM_TOKENY`.
- RAM: ok. 24 GB przy kontekście 8k; przy większym kontekście rośnie. Serwer ma 125 GB, więc
  jest zapas, ale nie uruchamiaj kilku dużych modeli naraz.
- Model bywa gadatliwy — w prompt systemowym żądaj „zwróć wyłącznie tłumaczenie”, aby nie
  dodawał komentarzy.
- Ustaw niską temperaturę (domyślnie 0.2) dla wierności; wyżej tylko do swobodnej redakcji.

## 4. Powiązane
`argos-translate`, `python-tlumacz` (szybkie NMT pl↔en), `bielik`, `pllum` (polskie modele
ogólne), `llama-cli`/`llama-server` (silnik). Model: `modele/tekst/eurollm-22b-instruct-gguf/`.
