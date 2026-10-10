---
name: httpx
description: "httpx 0.28.1 jako klient HTTP w terminalu i biblioteka Pythona (środowisko wiedza): żądania GET, POST, PUT, DELETE z parametrami, nagłówkami, JSON, formularzem i plikami, logowanie Basic, przekierowania, limit czasu, pobieranie pliku, HTTP/2, czytelny podgląd odpowiedzi; w Pythonie Client i AsyncClient z ponowieniami i równoległym pobieraniem. Używaj, gdy trzeba szybko obejrzeć odpowiedź API z nagłówkami, wysłać JSON z wiersza poleceń, sprawdzić HTTP/2 albo napisać skrypt Pythona pobierający wiele adresów naraz. To nie skaner httpx z ProjectDiscovery. W potokach powłoki pewniejszy jest curl, testy API z asercjami robi hurl."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0282
  program: httpx
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "0.28.1"
---

# httpx

Polecenie `httpx` to wiersz poleceń biblioteki httpx ze środowiska Pythona `wiedza`. Wypisuje
całą odpowiedź — wiersz statusu, nagłówki i sformatowane ciało — więc nadaje się do oglądania API.
Ta sama biblioteka w skryptach Pythona daje klienta synchronicznego i asynchronicznego.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `httpx` → `bin/httpx` → `kod/python/srodowiska/wiedza/bin/httpx` |
| wersja | 0.28.1, z obsługą HTTP/2 (pakiet `h2`) |
| biblioteka w Pythonie | `python-wiedza` (`import httpx`); domyślny `python3` katalogu programów jej nie gwarantuje |
| kod wyjścia | 0 dla 2xx; 1 dla każdego innego statusu (także 302 bez `--follow-redirects`) i błędu sieci |
| sieć | wyjście do internetu działa (api.nbp.pl, cloudflare.com) |

Kiedy co innego: skrypty powłoki i potoki — `curl` (stabilne opcje, `-w '%{http_code}'`); testy API
z asercjami i łańcuchem żądań — `hurl`; obróbka JSON z odpowiedzi — `jq`; skaner usług HTTP
ProjectDiscovery — nie ma go pod tą nazwą na serwerze.

## Opcje wiersza poleceń

| Opcja | Działanie |
|---|---|
| `-m METODA` | metoda; domyślnie GET, a z ciałem POST |
| `-p NAZWA WARTOŚĆ` | parametr zapytania (kodowany, także polskie litery); powtarzalny |
| `-h NAZWA WARTOŚĆ` | nagłówek; powtarzalny |
| `-j '{"a":1}'`, `-c TEKST` | ciało JSON (z `Content-Type`), ciało surowe |
| `-d NAZWA WARTOŚĆ`, `-f NAZWA PLIK` | formularz, plik w `multipart/form-data` |
| `--auth UŻYTKOWNIK HASŁO` | Basic; `-` zamiast hasła pyta o nie |
| `--cookies NAZWA WARTOŚĆ` | ciasteczko |
| `--follow-redirects` | podążaj za przekierowaniem (domyślnie nie) |
| `--timeout S` | limit operacji sieciowej (domyślnie 5 s) |
| `--download PLIK` | zapis ciała do pliku z paskiem postępu |
| `--http2`, `--no-verify`, `--proxy URL` | HTTP/2, bez sprawdzania certyfikatu, pośrednik |
| `-v` | także żądanie; ujawnia nagłówek `Authorization` |

## Przepisy

### Parametry, nagłówki i podgląd odpowiedzi

```bash przepis
python3 "$SKILL_DIR/scripts/serwer-proba.py" s.port 40 & sleep 0.7
U=http://127.0.0.1:$(cat s.port)
httpx "$U/echo" -p miasto Łódź -h X-Klient danaco > odp.txt; echo "kod=$?"
head -1 odp.txt
grep -E '"x-klient"|u0141' odp.txt
httpx "$U/echo" -p miasto Łódź --download surowe.json > /dev/null
grep -o '"miasto": \[[^]]*\]' surowe.json
# oczekiwane: kod=0
# oczekiwane: HTTP/1.0 200 OK
# oczekiwane: "x-klient": "danaco"
# oczekiwane: "\u0141\u00f3d\u017a"
# oczekiwane: "miasto": ["Łódź"]
```

Serwer próbny odsyła żądanie jako JSON (`/echo`), więc widać, co klient naprawdę wysłał. Podgląd
formatuje JSON z kodami `\uXXXX` zamiast polskich liter — treść jest poprawna, co widać w surowym
ciele zapisanym przez `--download`.

### JSON, formularz z plikiem i logowanie

```bash przepis
python3 "$SKILL_DIR/scripts/serwer-proba.py" s.port 40 & sleep 0.7
U=http://127.0.0.1:$(cat s.port)
httpx "$U/echo" -j '{"kwota": 12.5, "waluta": "PLN"}' | grep -E '"metoda"|application/json'
echo "treść" > zalacznik.txt
httpx "$U/echo" -d imie Jan -f plik zalacznik.txt | grep -o 'multipart/form-data'
httpx "$U/echo" --auth jan tajne | grep -o '"authorization": "Basic [^"]*"'
# oczekiwane: "metoda": "POST"
# oczekiwane: "content-type": "application/json"
# oczekiwane: multipart/form-data
# oczekiwane: "authorization": "Basic amFuOnRham5l"
```

Podanie ciała zmienia metodę na POST; inną wymuś `-m PUT`. Basic to tylko kodowanie base64 —
hasło da się odczytać, więc tylko przez HTTPS, a w dziennikach bez `-v`.

### Kody wyjścia, przekierowania i limit czasu

```bash przepis
python3 "$SKILL_DIR/scripts/serwer-proba.py" s.port 40 & sleep 0.7
U=http://127.0.0.1:$(cat s.port)
httpx "$U/status/404" > a.txt || echo "404: kod=$?"
httpx "$U/przekieruj" > b.txt || echo "302 bez podążania: kod=$?"
httpx "$U/przekieruj" --follow-redirects | grep -c '^HTTP/'
httpx "$U/wolno/3" --timeout 1 > c.txt 2>&1 || grep -o 'ReadTimeout' c.txt
httpx http://127.0.0.1:1/ > d.txt 2>&1 || grep -o 'ConnectError' d.txt
# oczekiwane: 404: kod=1
# oczekiwane: 302 bez podążania: kod=1
# oczekiwane: 2
# oczekiwane: ReadTimeout
# oczekiwane: ConnectError
```

Z `--follow-redirects` wypisywany jest każdy krok (tu dwa wiersze statusu). Kod 1 nie odróżnia
błędu HTTP od błędu sieci — w skrypcie, który musi to rozróżnić, użyj `curl` albo biblioteki.

### Pobranie pliku

```bash przepis
python3 "$SKILL_DIR/scripts/serwer-proba.py" s.port 40 & sleep 0.7
httpx "http://127.0.0.1:$(cat s.port)/plik" --download pobrany.txt > /dev/null
cat pobrany.txt
# oczekiwane: Zażółć gęślą jaźń
```

### Wiele adresów równolegle w Pythonie

```bash przepis
python3 "$SKILL_DIR/scripts/serwer-proba.py" s.port 40 & sleep 0.7
U=http://127.0.0.1:$(cat s.port)
printf '%s/plik\n%s/status/500\n%s/przekieruj\nhttp://127.0.0.1:1/\n' "$U" "$U" "$U" > adresy.txt
python-wiedza "$SKILL_DIR/scripts/pobierz-wiele.py" adresy.txt pobrane --rownolegle 4 > wynik.tsv || echo "są błędy: kod=$?"
cut -f1,4 wynik.tsv | sed 's#http://127.0.0.1:[0-9]*##' | sort | tr '\n' ' '; echo
# oczekiwane: są błędy: kod=1
# oczekiwane: 0	/
# oczekiwane: 200	/plik
# oczekiwane: 500	/status/500
```

Skrypt ogranicza liczbę jednoczesnych połączeń semaforem, ponawia błędy połączenia
(`AsyncHTTPTransport(retries=2)`), podąża za przekierowaniami i zapisuje ciała do katalogu.
Wzorce biblioteki (klient, limity, wyjątki, HTTP/2) są w `references/biblioteka-python.md`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| flagi `-l`, `-sc`, `-title` nie działają | to nie skaner ProjectDiscovery | to klient HTTP; skanera nie ma |
| kod 1 przy 302 | brak podążania za przekierowaniem | `--follow-redirects` |
| `ReadTimeout` przy wolnym API | domyślny limit 5 s | `--timeout 30` |
| `--http2`, a odpowiedź `HTTP/1.1` | serwer nie negocjuje HTTP/2 (np. api.nbp.pl) albo brak TLS | to wynik, nie błąd |
| hasło w dzienniku | `-v` pokazuje `Authorization` | bez `-v` przy logowaniu |
| `ModuleNotFoundError: httpx` w skrypcie | inny interpreter | `python-wiedza skrypt.py` |
| polskie litery jako `\u0141` w podglądzie | podgląd formatuje JSON kodami ASCII | surowe ciało przez `--download` |
| nagłówki i ozdobniki w pliku | podgląd dla terminala | ciało do pliku przez `--download` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/serwer-proba.py` | lokalny serwer do sprawdzenia, co klient wysyła: echo, przekierowanie, kod, opóźnienie, plik |
| `scripts/pobierz-wiele.py` | pobranie listy adresów równolegle z limitem połączeń, ponowieniami i raportem TSV |
| `references/biblioteka-python.md` | gdy piszesz kod Pythona: Client i AsyncClient, limity, ponowienia, wyjątki, HTTP/2, strumieniowanie |
| `references/httpx-curl-hurl.md` | gdy wybierasz narzędzie albo przepisujesz polecenie curl na httpx i odwrotnie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `httpx` · danaco-id-0282 · plik `SKILL.md`
