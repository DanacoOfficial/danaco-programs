---
name: zoekt-webserver
description: "Udostępnia wyszukiwarkę kodu Zoekt przez HTTP: interfejs WWW dla zespołu, wyniki JSON (/search?q=…&format=json) dla skryptów i agentów, API JSON (/api/search z -rpc), automatyczne wczytywanie nowych i odświeżonych shardów z katalogu indeksu. Używaj zawsze, gdy pada „wyszukiwarka kodu w przeglądarce dla zespołu”, „API wyszukiwania kodu”, „wyniki wyszukiwania kodu w JSON”, „przeszukuj indeksy wielu repozytoriów z innej usługi”, także przy stałej usłudze z indeksem odświeżanym przez zoekt-git-index. Wyszukiwanie ze skryptu bez serwera daje zoekt, indeks budują zoekt-git-index, zoekt-index i zoekt-archive-index."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/zoekt-webserver, binarka z go install); próby tylko na 127.0.0.1 i porcie powyżej 20000; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0929
  program: zoekt-webserver
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "commit z go install (bez numeru wydania)"
---

# zoekt-webserver

Wczytuje wszystkie shardy z katalogu `-index`, obserwuje go i dołącza nowe albo odświeżone
shardy bez restartu, a zapytania obsługuje tak samo jak `zoekt`. Interfejs WWW ładuje style z
zewnętrznego CDN (Bootstrap), więc bez internetu wygląda surowo, ale działa.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| domyślnie | `-listen :6070` na **wszystkich** interfejsach i `-index ~/.zoekt` (zamknięty) |
| zawsze podawaj | `-index KATALOG -listen 127.0.0.1:PORT` |
| wyniki JSON | `GET /search?q=ZAPYTANIE&format=json&num=N` |
| API JSON | `POST /api/search` z `{"Q": "…"}` — tylko z `-rpc` |
| stała usługa | jednostka systemd i odwrotne proxy (Caddy) — decyzja właściciela; nie zostawiaj procesów prób |

Kiedy co innego: wyszukiwanie ze skryptu albo agenta bez serwera — `zoekt -index_dir`; budowa
indeksu — `zoekt-git-index`, `zoekt-index`, `zoekt-archive-index`; scalanie shardów —
`zoekt-merge-index`.

## Przepisy

Indeks próbny (repozytorium `sklep`) tworzy `scripts/indeks-probny.sh`, a trafienia z odpowiedzi
JSON wypisuje `scripts/szukaj-json.py`. Każdy przepis zatrzymuje serwer.

### Wyniki JSON z serwera

```bash przepis
bash "$SKILL_DIR/scripts/indeks-probny.sh" idx >/dev/null
PORT=$((29100 + RANDOM % 800))
zoekt-webserver -index idx -listen 127.0.0.1:$PORT > serwer.log 2>&1 & PID=$!
sleep 2
python3 "$SKILL_DIR/scripts/szukaj-json.py" http://127.0.0.1:$PORT 'oblicz_vat lang:python'
python3 "$SKILL_DIR/scripts/szukaj-json.py" http://127.0.0.1:$PORT 'nic_takiego' || echo "brak trafien kod=$?"
kill $PID
# oczekiwane: sklep/vat.py:1:def oblicz_vat(k):
# oczekiwane: brak trafien kod=1
```

Każde trafienie w JSON ma `FileName`, `Repo`, `Language`, `Branches` i listę `Matches` z
`LineNum` oraz fragmentami `Pre`/`Match`/`Post` (zwykły tekst, nie base64 jak w `zoekt -jsonl`).

### Nowy shard bez restartu

```bash przepis
mkdir idx
PORT=$((29100 + RANDOM % 800))
zoekt-webserver -index idx -listen 127.0.0.1:$PORT > serwer.log 2>&1 & PID=$!
sleep 1
bash "$SKILL_DIR/scripts/indeks-probny.sh" idx >/dev/null
sleep 3
python3 "$SKILL_DIR/scripts/szukaj-json.py" http://127.0.0.1:$PORT oblicz_vat
kill $PID
grep -o 'loading 1 shard(s): sklep_v16.00000.zoekt' serwer.log
# oczekiwane: sklep/vat.py:1:def oblicz_vat(k):
# oczekiwane: loading 1 shard(s): sklep_v16.00000.zoekt
```

Dzięki temu indeks odświeżasz osobnym zadaniem (`zoekt-git-index` z harmonogramu), a serwer
działa bez przerwy.

### API JSON i interfejs WWW

```bash przepis
bash "$SKILL_DIR/scripts/indeks-probny.sh" idx >/dev/null
PORT=$((29100 + RANDOM % 800))
zoekt-webserver -index idx -listen 127.0.0.1:$PORT -rpc > serwer.log 2>&1 & PID=$!
sleep 2
python3 -c "import json, urllib.request as u; z = u.Request('http://127.0.0.1:$PORT/api/search', data=json.dumps({'Q': 'oblicz_vat'}).encode(), headers={'Content-Type': 'application/json'}); print('FileCount', json.load(u.urlopen(z))['Result']['FileCount'])"
python3 -c "import urllib.request as u; print('<html>' in u.urlopen('http://127.0.0.1:$PORT/').read().decode())"
kill $PID
# oczekiwane: FileCount 1
# oczekiwane: True
```

Bez `-rpc` adres `/api/search` zwraca stronę HTML zamiast JSON.

## Opcje

| Opcja | Działanie |
|---|---|
| `-index KATALOG` | katalog shardów |
| `-listen ADRES:PORT` | adres nasłuchu — na serwerze zawsze `127.0.0.1` |
| `-rpc` | włącza `/api/search` i inne punkty API JSON |
| `-html=false` | bez interfejsu WWW (tylko API) |
| `-ssl_cert`, `-ssl_key` | TLS bezpośrednio (zwykle robi to Caddy) |
| `-log_dir`, `-log_refresh` | dziennik do plików z rotacją |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wyszukiwarka dostępna z internetu | domyślne `:6070` na wszystkich interfejsach | `-listen 127.0.0.1:PORT`, dostęp przez proxy z uwierzytelnieniem |
| pusty serwer, brak wyników | brak `-index` (czyta `~/.zoekt`) | `-index KATALOG` |
| `/api/search` zwraca HTML | brak `-rpc` | dodaj `-rpc` |
| proces zostaje po próbie | uruchomienie w tle bez zatrzymania | `kill $PID` w tym samym skrypcie |
| strona bez stylów | brak dostępu do CDN Bootstrap | bez wpływu na wyniki; JSON dla automatów |

## Pliki paczki

- `scripts/indeks-probny.sh` — uruchom, gdy potrzebujesz katalogu indeksu z jednym repozytorium
  do prób serwera.
- `scripts/szukaj-json.py` — uruchom, gdy skrypt ma odpytać działający serwer i dostać trafienia
  w postaci `repo/plik:wiersz:tekst` z kodem wyjścia 0/1/2.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zoekt-webserver` · danaco-id-0929 · plik `SKILL.md`
