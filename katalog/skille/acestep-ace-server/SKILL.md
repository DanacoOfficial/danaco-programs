---
name: acestep-ace-server
description: "Uruchamia lokalny serwer HTTP silnika muzyki ACE-Step 1.5 acestep.cpp (GGUF, CPU, 127.0.0.1): zadania asynchroniczne /lm (opis i tekst na kody), /synth (kody na dźwięk, wynik multipart z audio i latentem), /understand, /vae, kolejka FIFO, odbiór /job, anulowanie, /health i /props z listą modeli; --keep-loaded trzyma modele w pamięci między zadaniami. Używaj zawsze, gdy trzeba wygenerować wiele piosenek lub podkładów pod rząd albo podłączyć generowanie muzyki do usługi czy skryptu przez HTTP, bez ponownego ładowania modeli. Pojedynczy utwór z wiersza poleceń robią acestep-ace-lm i acestep-ace-synth, instrumentalne tła python-stable-audio."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0476
  program: acestep-ace-server
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "acestep.cpp b7ba6d9 (2026-09-24)"
---

# acestep-ace-server — usługa HTTP generowania muzyki

`acestep-ace-server` (`/danaco-nexus/danaco-programs/bin/acestep-ace-server`) uruchamia serwer HTTP
na `127.0.0.1` (domyślnie port 8080 — podawaj własny `--port`) z modelami z
`--models /danaco-nexus/danaco-programs/modele/muzyka/ace-step-1.5-gguf`. Gotowy po ok. 2 s. Jeden wątek
roboczy wykonuje zadania po kolei (FIFO); ukończone trzyma w pamięci (do 32). Nie zmieniaj `--host`
bez zgody właściciela i zakończ serwer po pracy.

## Końcówki

| Żądanie | Działanie |
|---|---|
| `GET /health` | `{"status":"ok"}` |
| `GET /props` | modele (`lm`, `embedding`, `dit` — 7 wariantów, `vae`) i parametry domyślne |
| `POST /lm` | żądanie JSON jak dla `acestep-ace-lm` → `{"id": N}` |
| `POST /synth` | wzbogacone żądanie (z kodami) → `{"id": N}`; wynik `multipart/mixed`: audio i latent VAE |
| `POST /understand`, `POST /vae` | opis nagrania, kodowanie VAE |
| `GET /job?id=N` | stan: `queued`, `running`, `done`, `failed` |
| `GET /job?id=N&result=1` | wynik zadania |
| `POST /job?id=N&cancel=1` | anulowanie |

`--keep-loaded` trzyma modele w pamięci między zadaniami (szybciej, więcej RAM: LM ok. 4 GB, synteza
ok. 3,3 GB). Latent z odpowiedzi `/synth` można odesłać jako `src_latents`/`ref_latents` w zadaniach
cover i repaint bez ponownego kodowania.

## Kiedy serwer, a kiedy polecenia

| Zadanie | Program |
|---|---|
| wiele utworów pod rząd, integracja przez HTTP | `acestep-ace-server` |
| jeden utwór z wiersza poleceń | `acestep-ace-lm`, `acestep-ace-synth` |
| opis istniejącego nagrania | `acestep-ace-understand` (wynik orientacyjny) |
| instrumentalne tła | `python-stable-audio` |

## Przepisy

### Przepis 1. Start, zdrowie i lista modeli

```bash przepis
PORT=$((20000 + RANDOM % 20000))
acestep-ace-server --models /danaco-nexus/danaco-programs/modele/muzyka/ace-step-1.5-gguf --port $PORT > srv.log 2>&1 &
PID=$!; for i in $(seq 60); do curl -s 127.0.0.1:$PORT/health >/dev/null && break; sleep 1; done
curl -s 127.0.0.1:$PORT/health
curl -s 127.0.0.1:$PORT/props | jq -r '.models.dit | length'
kill $PID
# oczekiwane: {"status":"ok"}
# oczekiwane: 7
# limit: 120
```

Kończ serwer `kill PID` własnego procesu (`$!` albo `ss -ltnp | grep :PORT`), nie `pkill -f` — trafia
we własną powłokę i cudze procesy.

### Przepis 2. Zadanie /lm i odbiór wyniku

```bash przepis
PORT=$((20000 + RANDOM % 20000))
acestep-ace-server --models /danaco-nexus/danaco-programs/modele/muzyka/ace-step-1.5-gguf --port $PORT > srv.log 2>&1 &
PID=$!; for i in $(seq 60); do curl -s 127.0.0.1:$PORT/health >/dev/null && break; sleep 1; done
printf '{"caption":"calm piano","lyrics":"[Instrumental]","duration":6,"use_cot_caption":false,"seed":1,"lm_seed":1,"bpm":80,"keyscale":"C major","lm_model":"acestep-5Hz-lm-1.7B-Q8_0.gguf"}' > z.json
ID=$(curl -s -X POST 127.0.0.1:$PORT/lm -H 'content-type: application/json' --data-binary @z.json | jq -r .id)
until curl -s "127.0.0.1:$PORT/job?id=$ID" | grep -q -E 'done|failed'; do sleep 2; done
curl -s "127.0.0.1:$PORT/job?id=$ID&result=1" | jq -r '.[0] | "\(.bpm) \(.keyscale) kody=\(.audio_codes | length > 0)"'
kill $PID
# oczekiwane: 80 C major kody=true
# limit: 900
```

Każde `POST` zwraca od razu identyfikator; stan odpytuj co 1–2 s. Wynik `/lm` to tablica wzbogaconych żądań (jedno na element partii);
element `.[0]` wysyłasz do `/synth`.

### Przepis 3. Rozpakowanie odpowiedzi multipart

```bash przepis
printf 'HTTP/1.1 200 OK\r\nContent-Type: multipart/mixed; boundary=ace-batch-boundary\r\n\r\n' > naglowki.txt
printf -- '--ace-batch-boundary\r\nContent-Type: audio/mpeg\r\n\r\nAUDIO\r\n--ace-batch-boundary\r\nContent-Type: application/octet-stream\r\n\r\nLATENT\r\n--ace-batch-boundary--\r\n' > odpowiedz.bin
python3 "$SKILL_DIR/scripts/multipart.py" odpowiedz.bin naglowki.txt wynik
# oczekiwane: wynik/czesc1.mp3 audio/mpeg 5
# oczekiwane: wynik/czesc2.bin application/octet-stream 6
```

Prawdziwa odpowiedź `/synth` (`curl -s "…/job?id=$SID&result=1" -o synth.bin -D naglowki.txt`) dała
`czesc1.mp3` (MP3 14,8 s, 236 928 B) i `czesc2.bin` (latent, 94 720 B); zadanie `/synth` trwało ok. 14 s
przy wolnym serwerze.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| port zajęty | domyślne 8080 albo cudzy serwer | własny `--port` |
| serwer działa po zakończeniu pracy | proces w tle | `kill PID` |
| wynik nie jest JSON | `/synth` zwraca multipart | `scripts/multipart.py` |
| kolejne zadania czekają | jeden wątek roboczy FIFO | anuluj zbędne, `--keep-loaded` przy serii |
| serwer dostępny z sieci | zmieniony `--host` | zostaw 127.0.0.1 |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `scripts/multipart.py` | gdy trzeba wydobyć nagranie i latent z odpowiedzi `/synth` (przepis 3) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `acestep-ace-server` · danaco-id-0476 · plik `SKILL.md`
