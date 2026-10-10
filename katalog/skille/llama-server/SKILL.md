---
name: llama-server
description: "Uczy używać lokalnego modelu językowego jako serwera zgodnego z API OpenAI (llama-server 0.5.0-dev, CPU, Bielik 11B, PLLuM 12B, EuroLLM 22B) tylko tam, gdzie ma sens: dane, które nie mogą opuścić serwera, i praca masowa po zmierzeniu trafności. W paczce decyzja Claude w sesji czy model lokalny, dobór modelu i kwantyzacji do zadania po polsku, kontekst, sloty i wątki na CPU, wyjście ustrukturyzowane (schemat JSON, gramatyka GBNF, pułapka błędu 400 w rozmowie) oraz ocena na zadaniach: ekstrakcja z faktury, klasyfikacja, streszczenie z pomiarem trafności i tokenów na sekundę. Używaj zawsze, gdy aplikacja albo skrypt ma wysyłać wiele zapytań do lokalnego modelu bez wysyłania danych poza serwer, przy „Bielik”, „PLLuM”, „lokalny model”, „endpoint OpenAI na serwerze”, „tok/s”, „GBNF”. Do pisania i analizy jawnego tekstu pierwszym wyborem jest Claude w sesji."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie llama-server; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0040
  program: llama-server
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "0.5.0-dev (build 1, commit 308883b)"
---

# llama-server: lokalny model tylko tam, gdzie ma sens

`llama-server` trzyma model GGUF w pamięci i odpowiada na żądania HTTP w formacie OpenAI, więc aplikacja rozmawia z
lokalnym Bielikiem tym samym klientem co z API w chmurze. Ta paczka uczy czterech rzeczy, których agent sam nie
zrobi dobrze: **nie uruchamiać modelu lokalnego, gdy lepszy jest Claude w sesji**; **wybrać model i opcje
na podstawie pomiaru**, nie wrażenia; **wymusić kształt odpowiedzi** schematem albo gramatyką; **ocenić wynik
na własnych przykładach** (trafność pól, tok/s) przed ogłoszeniem, że potok działa.

## Pierwsza decyzja

Pisanie, streszczanie jawnych tekstów, tłumaczenie, kod i plan robi **Claude w bieżącej sesji**: jest dokładniejszy
i szybszy niż model 11B na CPU (kilka tokenów na sekundę). Lokalny model uruchamiasz, gdy (1) dane nie mogą
opuścić serwera, albo (2) trzeba przerobić tysiące rekordów w potoku bez agenta, albo (3) aplikacja potrzebuje
stałego punktu końcowego bez chmury. Zadania lokalnego modelu mają być **wąskie i sprawdzalne maszynowo**
(klasyfikacja do listy, pola z dokumentu). Szczegóły: `references/kiedy-lokalny-model.md`.

## Przepływ w skrócie

1. Decyzja lokalny/Claude, potem zadanie wąskie ze schematem lub gramatyką.
2. 10–20 dokumentów ze wzorcową odpowiedzią; model: Bielik, PLLuM dla tekstów urzędowych.
3. Serwer `127.0.0.1`, klucz w pliku 600, `-t 8`, `-np 1`, kontekst z `/tokenize`.
4. `scripts/ocena-zadan.py PORT` na własnych zadaniach; porównanie modeli na tych samych przykładach.
5. Kontrole w kodzie (NIP, sumy, daty), próg wdrożenia, dopiero potem partia; serwer zatrzymany po pracy.

## Zmierzone na tym serwerze

| Zadanie (Q4_K_M, 8 wątków, serwer obciążony) | Bielik 11B | PLLuM 12B |
|---|---|---|
| ekstrakcja z faktury ze schematem, pola trafione | 20 z 20 | 20 z 20 |
| klasyfikacja do 5 etykiet (GBNF) | 10 z 10 | 9 z 10 |
| streszczenie z faktami i limitem słów | 1 z 2 | 0 z 2 |
| generowanie, tok/s | 2,4 | 2,0 |

Wniosek: lokalny model radzi sobie z wąskim zadaniem o sprawdzalnym wyniku, ale jedna faktura to ok. minuty
i streszczenie zawodzi. Wyniki i metoda: `references/ocena-na-zadaniach.md`.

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

### Przepis 4: wyjście ustrukturyzowane i pułapka 400

```bash przepis
B=/danaco-nexus/danaco-programs/modele/tekst/bielik-11b-v3-instruct-gguf/Bielik-11B-v3.0-Instruct.Q4_K_M.gguf
trap 'sh "$SKILL_DIR/scripts/serwer-proba.sh" stop 17444' EXIT
sh "$SKILL_DIR/scripts/serwer-proba.sh" start 17444 "$B" -c 1024 -np 1
A=http://127.0.0.1:17444
echo "response_format w rozmowie: $(curl -s -o /dev/null -w '%{http_code}' $A/v1/chat/completions -H 'Content-Type: application/json' \
  -d '{"messages":[{"role":"user","content":"Podaj kraj."}],"max_tokens":8,"response_format":{"type":"json_object"}}')"
P=$(curl -s $A/apply-template -H 'Content-Type: application/json' \
  -d '{"messages":[{"role":"user","content":"Jaka jest stolica Polski? Odpowiedz obiektem JSON z polem miasto."}]}' | jq -r .prompt)
curl -s $A/completion -H 'Content-Type: application/json' \
  -d "$(jq -n --arg p "$P" '{prompt:$p,temperature:0,n_predict:24,json_schema:{type:"object",properties:{miasto:{type:"string"}},required:["miasto"]}}')" \
  | jq -r '.content | fromjson | .miasto'
# limit: 400
# oczekiwane: response_format w rozmowie: 400
# oczekiwane: Warszawa
```

### Przepis 5: serwer aplikacji projektu

```bash przepis-bez-uruchomienia
# powód: długotrwały proces usługi projektu; uruchamia go jednostka systemd projektu, nie próba
llama-server -m /danaco-nexus/danaco-programs/modele/tekst/pllum-12b-chat-2512-gguf/PLLuM-12B-chat-2512.i1-Q4_K_M.gguf --host 127.0.0.1 --port 17499 -c 8192 -np 4 -t 8 -a pllum --api-key-file /danaco-nexus/danaco-projects/app/llama-klucz --no-webui
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/kiedy-lokalny-model.md` | przed uruchomieniem serwera: Claude w sesji czy model lokalny, pytania kontrolne |
| `references/dobor-modelu-i-kwantyzacji.md` | wybór między Bielikiem, PLLuM i EuroLLM; po co (nie) inna kwantyzacja |
| `references/kontekst-i-watki.md` | serwer wolny, kontekst za mały, ustawienie `-t`, `-c`, `-np` |
| `references/wyjscie-ustrukturyzowane.md` | odpowiedź ma być JSON-em lub etykietą; schemat, GBNF, obejście błędu 400 |
| `references/ocena-na-zadaniach.md` | pomiar trafności i tok/s na ekstrakcji, klasyfikacji, streszczeniu; wyniki obu modeli |
| `references/przeplyw-pracy.md` | kolejność kroków od zlecenia do wdrożenia, progi |
| `references/bledy-typowe-agenta.md` | przed oddaniem potoku: dziesięć typowych błędów i poprawki |
| `scripts/serwer-proba.sh` | start serwera z czekaniem na `/health` i wykrywaniem błędu wczytania; stop po PID |
| `scripts/ocena-zadan.py` | ocena trzech zadań na działającym serwerze; JSON z trafnością i tempem |
| `assets/zadania-ocena.json` | wzorzec zadań z odpowiedziami wzorcowymi; skopiuj i podmień na własne dane |
| `assets/klasyfikacja.gbnf` | wzór gramatyki z zamkniętą listą etykiet |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `llama-server` · danaco-id-0040 · plik `SKILL.md`
