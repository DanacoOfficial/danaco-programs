---
skill: audiocpp-audiocpp-server
danaco-id: danaco-id-0486
program: audiocpp-audiocpp_server
plik: references/server-configuration.md
temat: "Konfiguracja serwera audio.cpp: tryb ui, plik server.json, lazy_load, limity pamięci, bezpieczeństwo adresu lokalnego, ograniczenia pakietu MiniMax Music 3"
---

# Konfiguracja serwera audio.cpp

## Kiedy czytać ten plik

Czytaj go, gdy uruchamiasz serwer w trybie interfejsu albo z plikiem konfiguracji, gdy ustawiasz limity pamięci i wyładowanie bezczynnych modeli, gdy zabezpieczasz
adres nasłuchu albo gdy start serwera kończy się błędem. Odczyt stanu usługi i diagnostykę opisuje `references/operations-and-diagnostics.md`.

## Tryby uruchomienia

Serwer wymaga jednego z dwóch źródeł konfiguracji:

| Tryb | Polecenie | Zastosowanie |
|---|---|---|
| interfejs | `audiocpp-audiocpp_server --host 127.0.0.1 --port 28090 --backend cpu --ui` | próby w przeglądarce, bez załadowanych modeli |
| plik konfiguracji | `audiocpp-audiocpp_server --config server.json` | usługa z wybranymi modelami |

Bez obu opcji serwer kończy się od razu komunikatem `missing required --config`. Zawsze podawaj `--backend cpu`, bo domyślny backend zakłada GPU.

## Adres i port

- Domyślny adres to `127.0.0.1:8080`. Zostaw adres lokalny.
- Port 8080 bywa zajęty; do prób wybierz wolny port powyżej 20000.
- Serwer nie ma uwierzytelniania. Nigdy nie ustawiaj `--host 0.0.0.0`.
- `--cors-origins "*"` stosuj tylko do lokalnych prób.
- Dostęp z innego komputera zapewnij tunelem SSH po stronie użytkownika, a nie przez wystawienie portu.
- Po pracy zatrzymaj serwer, który sam uruchomiłeś.

## Plik konfiguracji

Wzór formatu pochodzi z pliku `src/examples/browser_extension/supertonic_speaker/server.cpu.json` w katalogu źródeł. Przykład z jednym modelem syntezy mowy:

```json
{
  "host": "127.0.0.1", "port": 28091, "backend": "cpu", "threads": 8, "lazy_load": true,
  "models": [
    { "id": "lektor", "family": "kokoro_tts", "path": "/sciezka/do/pakietu", "task": "tts",
      "default_voice_preset": { "voice_id": "pf_dora" } }
  ]
}
```

| Pole | Znaczenie |
|---|---|
| `host`, `port` | adres nasłuchu |
| `backend` | `cpu` |
| `threads` | liczba wątków obliczeń |
| `lazy_load` | `true` ładuje model przy pierwszym żądaniu, a nie przy starcie |
| `models` | lista modeli: `id`, `family`, `path`, `task` i opcje domyślne |

Ścieżkę `path` zastąp rzeczywistym katalogiem pakietu na serwerze. Konfigurację trzymaj w katalogu projektu, a nie w katalogu programu.

## Ograniczenie: pakiet MiniMax Music 3

Pakietu MiniMax Music 3 nie da się podać w konfiguracji serwera. Start kończy się błędem `audiocpp_server failed: model directory contains 5 GGUF files: ...`, bo
serwer oczekuje jednoznacznego pliku wag w katalogu modelu. Muzykę z tym pakietem generuj poleceniem `audiocpp-audiocpp_cli`. Konfiguracja serwera ma sens dla
rodzin z jednym plikiem GGUF (synteza mowy, rozpoznawanie, wykrywanie mowy), gdy ich wagi pojawią się na serwerze.

## Zarządzanie modelami

Opcja `--ui-management` oraz ścieżka `/v1/models/load` nie działają w tej kompilacji, bo menedżer modeli nie jest wkompilowany. Serwer niczego nie pobiera ani nie
instaluje; modele wskazuje wyłącznie plik konfiguracji.

## Limity pamięci i czasu

| Opcja | Działanie |
|---|---|
| `--max-loaded-models 1` | liczba jednocześnie załadowanych modeli |
| `--idle-unload-ms 600000` | zwolnienie modelu po 10 minutach bezczynności |
| `--min-free-memory-mb 4096` | nie ładuj modelu, gdy zostanie mniej niż 4 GB wolnej pamięci |
| `--busy-timeout-ms` | czas oczekiwania na zajęty model; domyślnie 300000, dłuższe żądanie dostaje odpowiedź 503 |

Serwer trzyma modele w pamięci między żądaniami, więc przy wielu krótkich zadaniach jest szybszy niż wiersz poleceń. Serwer na CPU jest współdzielony z innymi usługami,
dlatego ustaw limity zgodne z wolną pamięcią (`free -g`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `audiocpp-audiocpp-server` · danaco-id-0486 · plik `references/server-configuration.md`
