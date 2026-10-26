---
skill: transformers
danaco-id: danaco-id-0051
program: transformers
plik: references/serwer-api.md
temat: "transformers serve: serwer API zgodny z OpenAI na CPU, opcje, punkty końcowe, klient chat"
---

# transformers serve i transformers chat

## Kiedy czytać ten plik

Czytaj, gdy model z Hugging Face ma odpowiadać przez API zgodne z OpenAI (dla aplikacji, skryptu
albo narzędzia, które umie mówić z OpenAI), gdy łączysz się z takim serwerem klientem
`transformers chat` albo gdy serwer nie startuje lub klient odmawia połączenia.

## Serwer

```bash
OMP_NUM_THREADS=4 nice -n 10 transformers serve MODEL --port 18431 --device cpu
```

| Opcja | Znaczenie |
|---|---|
| `MODEL` (opcjonalny) | model wczytany od razu i używany dla wszystkich żądań; bez niego serwer wczytuje model wskazany w polu `model` żądania |
| `--host`, `--port` | adres i port (domyślnie `localhost:8000`); na serwerze wybieraj wolny port powyżej 18000 |
| `--device cpu`, `--dtype` | urządzenie i typ wag (`auto` bierze z konfiguracji modelu) |
| `--model-timeout N` | po N sekundach bezczynności model jest zwalniany z pamięci |
| `--continuous-batching` | wspólne partie wielu żądań — przydatne przy wielu klientach naraz |
| `--default-seed N` | powtarzalne próbkowanie |
| `--log-level` | `info`, `warning` |

Model GGUF z Hub wskazuje się jako `<repo>:<plik>.gguf` (konfiguracja i tokenizer pochodzą z pliku).

Punkty końcowe: `GET /v1/models`, `POST /v1/chat/completions` (pola `model`, `messages`,
`max_tokens`; odpowiedź z `choices[0].message.content` i `usage`), `POST /v1/completions`,
`POST /v1/responses`, `POST /v1/audio/transcriptions` (modele mowy).
Pomiar 10.10.2026: SmolLM2-135M-Instruct na CPU — start serwera z wczytaniem modelu około 10 s,
odpowiedź na krótkie pytanie poniżej 1 s (około 33 tokenów na sekundę). Przy `temperature: 0` serwer
zapisuje w logu, że flaga może zostać zignorowana: model generuje wtedy zachłannie, a `temperature`
ma znaczenie tylko przy próbkowaniu (ustawienia domyślne bierze z `generation_config` modelu).

## Klient chat

`transformers chat MODEL http://localhost:PORT max_new_tokens=100` to interaktywny czat w terminalu
z serwerem `serve` (polecenia `!help`, `!status`, `!clear`, `!exit`). Klient korzysta z biblioteki
`huggingface_hub`, więc przy globalnym `HF_HUB_OFFLINE=1` odmawia nawet połączenia z `localhost`
(`OfflineModeIsEnabled: Cannot reach http://localhost…`) — uruchamiaj go z `HF_HUB_OFFLINE=0`.
W zadaniach agenta wygodniejsze są zapytania HTTP (`scripts/serwuj-i-zapytaj.sh`), bo czat czeka na
klawiaturę i po limicie tokenów pyta „Continue generating?”.

## Modele

- Serwer czyta model z pamięci podręcznej `$HF_HOME/hub` albo z katalogu na dysku. W trybie offline
  musi już tam być: w pamięci podręcznej leży mały `HuggingFaceTB/SmolLM2-135M-Instruct` (270 MB,
  do prób); większe pobiera `hf` po zgodzie (powyżej 1 GB zgłaszaj, powyżej 10 GB tylko po decyzji
  właściciela).
- Do produkcyjnego czatu na CPU szybsze są modele GGUF w llama.cpp (`llama-server`, `bielik`,
  `pllum`) — ten sam interfejs zgodny z OpenAI, kwantyzacja 4–8 bitów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `transformers` · danaco-id-0051 · plik `references/serwer-api.md`
