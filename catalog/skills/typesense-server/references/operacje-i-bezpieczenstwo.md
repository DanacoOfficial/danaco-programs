---
skill: typesense-server
danaco-id: danaco-id-0228
program: typesense-server
plik: references/operacje-i-bezpieczenstwo.md
temat: "Uruchamianie na serwerze, porty, klucze API z uprawnieniami, kopia stanu, eksport, metryki, zasoby"
---

# Operacje i bezpieczeństwo

Kiedy czytać ten plik: gdy instancja ma działać dłużej niż próba, gdy front sklepu ma pytać Typesense
bezpośrednio, gdy potrzebna jest kopia danych albo diagnoza wydajności.

## Uruchamianie

| Opcja | Domyślnie | Na tym serwerze |
|---|---|---|
| `--data-dir` | brak — wymagana | katalog projektu; musi istnieć przed startem (inaczej `Data directory … does not exist`) |
| `--api-key` | brak — wymagana | klucz główny z pliku 0600, nie w historii i nie w kodzie frontu |
| `--api-address`, `--api-port` | `0.0.0.0:8108` | `127.0.0.1` i wolny port |
| `--peering-address`, `--peering-port` | `8107` | `127.0.0.1` i drugi wolny port |
| `--thread-pool-size` | 4 | 4 wystarcza dla sklepu |
| `--enable-cors` | włączone | wyłącz, chyba że front pyta bezpośrednio (wtedy `--cors-domains`) |
| `--log-dir` | stderr | plik dziennika w katalogu projektu |

Ostrzeżenia raft przy starcie pojedynczego węzła są normalne. Serwer trzyma indeks w pamięci, a dane
w RocksDB w `--data-dir`; po restarcie z tym samym katalogiem odtwarza kolekcje. Stała usługa
(jednostka systemd, Caddy przed API) to decyzja właściciela — do prób i pokazu instancja tymczasowa
(`scripts/typesense.sh`).

## Klucze API

Klucz główny ma pełne prawa. Front i aplikacje dostają klucze z ograniczeniem:

```
POST /keys  {"description": "sklep", "actions": ["documents:search"], "collections": ["produkty"]}
```

Odpowiedź zawiera `value` tylko raz — zapisz je od razu. Sprawdzone: taki klucz wyszukuje (200), a próba
usunięcia kolekcji kończy się 401.
Klucz główny nigdy nie trafia do kodu przeglądarki ani aplikacji mobilnej.

## Kopia i przeniesienie danych

- `POST /operations/snapshot?snapshot_path=/ścieżka/kopia` — spójna kopia stanu (katalog `state`) bez
  zatrzymywania serwera; odtworzenie: uruchom serwer z tym katalogiem jako `--data-dir`.
- `GET /collections/NAZWA/documents/export` — JSONL dokumentów do ponownego importu (bez schematu —
  schemat zapisz osobno z `GET /collections/NAZWA`).
- Źródłem prawdy jest baza sklepu; Typesense synchronizuj importem `action=upsert` po zmianach.

## Metryki

`GET /metrics.json` (pamięć systemu i procesu, CPU, dysk), `GET /stats.json` (opóźnienia i liczba żądań
na sekundę według rodzaju), `GET /health`. Pusta instancja z jedną małą kolekcją zajmuje ok. 46 MB
pamięci aktywnej i 13 MB na dysku (10.10.2026).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `typesense-server` · danaco-id-0228 · plik `references/operacje-i-bezpieczenstwo.md`
