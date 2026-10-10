---
name: llama-server
description: "Serwer HTTP llama.cpp (0.5.0-dev) dla lokalnych modeli GGUF na CPU z API zgodnym z OpenAI: /v1/chat/completions, /v1/completions, /v1/embeddings (z --embedding), /v1/rerank (z --reranking), /tokenize, /health, /v1/models, klucz API (--api-key) i czat w przeglądarce. Model wczytuje się raz i obsługuje wiele zapytań. Używaj zawsze, gdy aplikacja albo skrypt ma wysyłać wiele zapytań do lokalnego modelu (Bielik 11B, PLLuM 12B, EuroLLM 22B) bez wysyłania danych poza serwer, gdy potrzebny jest lokalny punkt końcowy zgodny z klientem OpenAI albo trzeba zmierzyć tokeny na sekundę przy wielu zapytaniach. Jedno pytanie bez serwera to llama-cli, obraz llama-mtmd-cli, osadzenia po polsku z gotowych modeli python-wiedza lub osadzenia-pl."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie llama-server; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0040
  program: llama-server
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "0.5.0-dev (build 1, commit 308883b)"
---

# llama-server

`llama-server` trzyma model GGUF w pamięci i odpowiada na żądania HTTP w formacie OpenAI, więc
aplikacja rozmawia z lokalnym Bielikiem tym samym klientem co z API w chmurze. Przy ponownym starcie
tego samego modelu wczytanie trwa kilka sekund (plik zostaje w pamięci podręcznej systemu).

## Kiedy llama-server, a kiedy inny program

| Zadanie | Program |
|---|---|
| wiele zapytań do lokalnego modelu, API zgodne z OpenAI | `llama-server` |
| jedno pytanie albo próba modelu | `llama-cli` |
| pytanie o obraz | `llama-mtmd-cli` |
| osadzenia po polsku (MMLW, bge-m3 nie są w formacie GGUF) | `python-wiedza`, `osadzenia-pl` |
| rozumowanie samego agenta | model agenta, nie lokalny |

## Uruchomienie

```bash
nice -n 10 llama-server -m MODEL.gguf --host 127.0.0.1 --port 17499 -c 4096 -np 2 -t 8 \
  --api-key-file /danaco-nexus/danaco-projects/app/llama-klucz > llama.log 2>&1 &
```

| Opcja | Znaczenie |
|---|---|
| `--host 127.0.0.1`, `--port N` | nasłuch (domyślnie 8080); `--host` przyjmuje też ścieżkę gniazda Unix |
| `-c N`, `-np N` | kontekst i liczba równoległych slotów — kontekst dzieli się między sloty |
| `-t N` | wątki; na współdzielonym serwerze 4–8 |
| `--api-key KLUCZ`, `--api-key-file PLIK` | wymagany nagłówek `Authorization: Bearer …` (inaczej 401) |
| `--embedding`, `--pooling mean\|cls\|last` | tylko osadzenia (`/v1/embeddings`) |
| `--reranking` | punkt końcowy `/v1/rerank` dla modelu rerankera GGUF |
| `-a NAZWA` | nazwa modelu widoczna w `/v1/models` |
| `--no-webui`, `--jinja` | bez czatu w przeglądarce; szablon rozmowy z modelu (domyślnie włączony) |

| Punkt końcowy | Do czego |
|---|---|
| `GET /health` | `{"status":"ok"}`, gdy model gotowy (503 w trakcie wczytywania) |
| `GET /v1/models` | nazwa i parametry modelu |
| `POST /v1/chat/completions` | rozmowa; `max_tokens`, `temperature`, `stream`, `response_format` |
| `POST /tokenize`, `/detokenize` | liczba tokenów tekstu (koszt kontekstu) |
| `GET /metrics` | z opcją `--metrics`: liczniki Prometheus |

## Zasady i pułapki

1. **Tylko `127.0.0.1` i klucz API.** Bez `--api-key` każdy proces na serwerze może używać modelu;
   `--host 0.0.0.0` wystawia go do sieci. Klucz trzymaj w pliku z prawami 600 (`--api-key-file`).
2. **Czekaj na `/health` = ok** przed pierwszym zapytaniem; w trakcie wczytywania serwer zwraca 503.
3. **Zatrzymuj po pracy.** Serwer trzyma model w RAM (Bielik 11B ok. 12 GB); jeden ciężki model naraz.
4. **Sloty dzielą kontekst.** `-c 4096 -np 4` daje 1024 tokeny na zapytanie; dłuższe rozmowy są
   ucinane albo odrzucane.
5. **Bez `max_tokens` model pisze do końca kontekstu** — przy 1–2 tokenach na sekundę to minuty.
6. **Modele osadzeń na dysku (MMLW, bge-m3, bge-reranker) nie są w GGUF**; plik
   `Qwen3-Embedding-0.6B-Q8_0.gguf` z pakietu ACE-Step nie wczytuje się (`key general.file_type has
   wrong type`). Osadzenia licz w `python-wiedza`.
7. Wynik na CPU: Bielik 11B przy 4 wątkach i obciążonym serwerze — 1,3 tokenu/s; przy 16 wolnych
   wątkach ok. 5 tokenów/s. Pole `timings` odpowiedzi podaje zmierzone tempo.

## Przepisy

`scripts/serwer-proba.sh start PORT MODEL [opcje]` uruchamia serwer w tle (127.0.0.1, `nice`,
4 wątki, bez czatu WWW) i czeka na `/health`; `stop PORT` go zatrzymuje.

### Przepis 1: rozmowa z Bielikiem przez API zgodne z OpenAI

```bash przepis
B=/danaco-nexus/danaco-programs/modele/tekst/bielik-11b-v3-instruct-gguf/Bielik-11B-v3.0-Instruct.Q4_K_M.gguf
trap 'sh "$SKILL_DIR/scripts/serwer-proba.sh" stop 17441' EXIT
sh "$SKILL_DIR/scripts/serwer-proba.sh" start 17441 "$B" -c 1024 -np 1
curl -s http://127.0.0.1:17441/health
curl -s http://127.0.0.1:17441/v1/chat/completions -H 'Content-Type: application/json' \
  -d '{"messages":[{"role":"system","content":"Odpowiadasz jednym słowem."},{"role":"user","content":"Jaka jest stolica Polski?"}],"max_tokens":8,"temperature":0}' \
  | jq -r '.choices[0].message.content'
# limit: 400
# oczekiwane: {"status":"ok"}
# oczekiwane: Warszawa
```

### Przepis 2: klucz API i liczenie tokenów

```bash przepis
B=/danaco-nexus/danaco-programs/modele/tekst/bielik-11b-v3-instruct-gguf/Bielik-11B-v3.0-Instruct.Q4_K_M.gguf
trap 'sh "$SKILL_DIR/scripts/serwer-proba.sh" stop 17442' EXIT
printf 'klucz-proby-17442\n' > klucz && chmod 600 klucz
sh "$SKILL_DIR/scripts/serwer-proba.sh" start 17442 "$B" -c 512 -np 1 --api-key-file klucz
echo "bez klucza: $(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:17442/v1/models)"
curl -s http://127.0.0.1:17442/tokenize -H 'Authorization: Bearer klucz-proby-17442' -H 'Content-Type: application/json' \
  -d '{"content":"Zażółć gęślą jaźń"}' | jq '.tokens | length'
# limit: 400
# oczekiwane: bez klucza: 401
# oczekiwane: 12
```

### Przepis 3: model, którego llama.cpp nie wczyta

```bash przepis
E=/danaco-nexus/danaco-programs/modele/muzyka/ace-step-1.5-gguf/Qwen3-Embedding-0.6B-Q8_0.gguf
sh "$SKILL_DIR/scripts/serwer-proba.sh" start 17443 "$E" --embedding 2>&1 || echo "kod=$?"
grep -o 'key general.file_type has wrong type' llama-server-17443.log | head -1
# oczekiwane: zakończył się przed startem
# oczekiwane: kod=1
# oczekiwane: key general.file_type has wrong type
```

Skrypt kończy się od razu, gdy serwer padnie, zamiast czekać na `/health` do limitu.

### Przepis 4: serwer aplikacji projektu

```bash przepis-bez-uruchomienia
# powód: długotrwały proces usługi projektu; uruchamia go jednostka systemd projektu, nie próba
llama-server -m /danaco-nexus/danaco-programs/modele/tekst/pllum-12b-chat-2512-gguf/PLLuM-12B-chat-2512.i1-Q4_K_M.gguf --host 127.0.0.1 --port 17499 -c 8192 -np 4 -t 8 -a pllum --api-key-file /danaco-nexus/danaco-projects/app/llama-klucz --no-webui
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/serwer-proba.sh` | gdy uruchamiasz serwer na czas pracy: start z czekaniem na `/health` i wykrywaniem błędu wczytania, stop po PID |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `llama-server` · danaco-id-0040 · plik `SKILL.md`
