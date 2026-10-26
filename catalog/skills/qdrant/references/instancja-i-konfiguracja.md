---
skill: qdrant
danaco-id: danaco-id-0202
program: qdrant
plik: references/instancja-i-konfiguracja.md
temat: "Instancja Qdrant na danaco-nexus: własny config, porty, katalog danych, telemetria, zmienne QDRANT__, uruchamianie i zatrzymanie"
---

# Instancja Qdrant: konfiguracja, porty, zatrzymanie

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy uruchamiasz Qdrant na serwerze, wybierasz porty i katalog danych, ustawiasz
konfigurację zmiennymi środowiska albo sprzątasz po próbach.

## Spis treści

1. Zasada: instancja per projekt
2. Własny plik config
3. Zmienne środowiska QDRANT__
4. Porty
5. Skrypty uruchom-qdrant.sh i zatrzymaj-qdrant.sh
6. Telemetria i panel WWW
7. Zatrzymanie i porządek
8. Typowe błędy

## 1. Zasada: instancja per projekt

Qdrant nie jest stałą usługą serwera. Uruchamiasz własną instancję dla projektu, z własnym plikiem
konfiguracji, katalogiem danych i portami, na czas pracy, i zatrzymujesz po niej. Port 6333 (REST) i
6334 (gRPC) są domyślne i mogą być zajęte przez inną instancję z danymi innego projektu. Usługi
Nexusa mają produkcyjne instancje na `127.0.0.1:6335`/`6336` i staging na `6345`/`6346` (stan
z 2026-10-10). Nie zakładaj, że port jest wolny, i nigdy nie łącz się testowo z instancją, której
sam nie uruchomiłeś.

## 2. Własny plik config

```yaml
storage:
  storage_path: /danaco-nexus/danaco-projects/wiedza/qdrant/przechowywanie
service:
  http_port: 17490
  grpc_port: 17491
  host: 127.0.0.1
log_level: WARN
```

Uruchomienie z rejestru programów: `qdrant --config-path /danaco-nexus/danaco-projects/wiedza/qdrant.yaml --disable-telemetry`.

Bez `--config-path` Qdrant szuka `config/config.yaml` i zapisuje dane w `./storage` oraz `./snapshots`
bieżącego katalogu, a nasłuchuje na domyślnych portach. Zawsze podawaj własny config albo zmienne
środowiska.

## 3. Zmienne środowiska QDRANT__

Konfigurację można ustawić zmiennymi o prefiksie `QDRANT__`, gdzie zagnieżdżenie zapisuje się
podwójnym podkreśleniem. Z rejestru programów: `QDRANT__STORAGE__STORAGE_PATH` ustawia `storage_path`.
Analogicznie port REST to `QDRANT__SERVICE__HTTP_PORT`, a adres nasłuchu `QDRANT__SERVICE__HOST`. Test
działania programu przeszedł na serwerze z użyciem zmiennych `QDRANT__*` na porcie 25333.

## 4. Porty

| Zasada | Powód |
|---|---|
| nie używaj 6333 i 6334 | mogą być zajęte przez inny projekt |
| `host: 127.0.0.1` | baza nie powinna być dostępna z sieci |
| port wolny przed startem | `ss -ltn \| grep ':PORT '` |
| REST wystarcza do większości zadań | gRPC dla bibliotek klienckich przy dużym ruchu |
| porty z przydzielonego zakresu | unikaj kolizji z innymi zleceniami |

## 5. Skrypty uruchom-qdrant.sh i zatrzymaj-qdrant.sh

```
bash $SKILL_DIR/scripts/uruchom-qdrant.sh 17490 17491 instancja
bash $SKILL_DIR/scripts/zatrzymaj-qdrant.sh instancja
```

`uruchom-qdrant.sh` odrzuca porty 6333 i 6334 oraz porty zajęte (kod 2), tworzy `config.yaml`,
`przechowywanie/`, `qdrant.log` i `qdrant.pid` w podanym katalogu, startuje Qdrant w tle z
`--disable-telemetry` i czeka do 15 s na odpowiedź REST. `zatrzymaj-qdrant.sh` wysyła `kill` do PID z
pliku i czeka na koniec procesu (kod 1, gdy proces nadal działa).

## 6. Telemetria i panel WWW

- Telemetria jest domyślnie włączona; zawsze uruchamiaj z `--disable-telemetry`.
- Panel przeglądarkowy (`/dashboard`) wymaga katalogu `./static` z plikami interfejsu. Na danaco-nexus
  log ostrzega, że `./static` nie istnieje, więc panel nie działa. Ostrzeżenie jest nieszkodliwe.
  Zarządzanie odbywa się przez API.

## 7. Zatrzymanie i porządek

1. Zatrzymaj instancję po PID (`zatrzymaj-qdrant.sh`). Nie używaj `pkill -f` ani `pgrep -f` z luźnym
   wzorcem: dopasują niepowiązany proces, a nawet własną powłokę.
2. Sprawdź, że port jest wolny: `ss -ltn | grep ':17490 '` nie zwraca wierszy.
3. Katalog danych usuń przez `rm` (trafia do kosza; miejsce zwalnia się po opróżnieniu kosza),
   jeśli nie jest częścią wyniku.
4. Potwierdź, że instancja produkcyjna innego projektu (jeśli istnieje) pozostała nietknięta.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| dane w `./storage` w bieżącym katalogu | start bez `--config-path` | własny config albo `QDRANT__STORAGE__STORAGE_PATH` |
| `BŁĄD: port ... jest zajęty` | inny proces na porcie | wybierz inny port |
| brak odpowiedzi po starcie | instancja się nie uruchomiła | `qdrant.log` w katalogu instancji |
| ostrzeżenie o `./static` | brak plików panelu | zignoruj, używaj API |
| połączenie z cudzą instancją | domyślne porty | własne porty i katalog |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qdrant` · danaco-id-0202 · plik `references/instancja-i-konfiguracja.md`
