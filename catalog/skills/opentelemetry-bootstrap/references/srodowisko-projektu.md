---
skill: opentelemetry-bootstrap
danaco-id: danaco-id-0314
program: opentelemetry-bootstrap
plik: references/srodowisko-projektu.md
temat: "opentelemetry-bootstrap w venv projektu: dlaczego nie z PATH, kolejność uv add, bootstrap -a install i opentelemetry-instrument"
---

# Instrumentacja w venv projektu

**Kiedy czytać ten plik.** Sięgnij po niego, gdy aplikacja ma własne zależności i ma być śledzona OpenTelemetry, gdy `opentelemetry-bootstrap -a install` z `PATH` kończy się błędem uprawnień albo gdy lista pakietów z `PATH` nie zgadza się z tym, czego używa aplikacja. Opis oparto na rejestrze programu (zweryfikowano 2026-10-01).

## Dlaczego nie wystarczy polecenie z `PATH`

Polecenie `opentelemetry-bootstrap` z `/danaco-nexus/danaco-programs/bin` pochodzi ze środowiska `semgrep` i jest tam zależnością innego pakietu (`opentelemetry-instrumentation`), a nie celowo zainstalowanym programem. Z tego wynikają trzy ograniczenia:

1. **Widzi tylko pakiety środowiska `semgrep`.** Biblioteki aplikacji z osobnego venv są dla niego niewidoczne.
2. **`-a install` pisze do katalogu root.** Środowisko `semgrep` należy do root, więc instalacja z konta użytkownika kończy się błędem uprawnień.
3. **Może zniknąć.** Przy przebudowie środowiska `semgrep` polecenie przestanie być dostępne.

Dlatego dla aplikacji projektu właściwa droga prowadzi przez jej własne venv.

## Kolejność dla projektu

Poniższe trzy kroki wykonuj z katalogu projektu, tak by użyte polecenia pochodziły z jego venv.

1. Dodaj pakiety śledzenia do projektu:
   `uv add opentelemetry-distro opentelemetry-exporter-otlp`
2. Doinstaluj instrumentacje pasujące do bibliotek projektu, uruchamiając polecenie z venv projektu:
   `opentelemetry-bootstrap -a install`
3. Uruchom aplikację ze śledzeniem, także poleceniem z venv projektu:
   `OTEL_SERVICE_NAME=sklep opentelemetry-instrument python aplikacja.py`

Co daje każdy krok:

| Krok | Pakiet lub polecenie | Rola |
|---|---|---|
| 1 | `opentelemetry-distro` | konfiguruje SDK OpenTelemetry |
| 1 | `opentelemetry-exporter-otlp` | wysyła ślady protokołem OTLP, np. do Jaegera |
| 2 | `opentelemetry-bootstrap -a install` | instaluje `opentelemetry-instrumentation-<biblioteka>` dla bibliotek projektu |
| 3 | `opentelemetry-instrument` | uruchamia aplikację z automatycznym śledzeniem |

Przepis tej kolejności nie jest uruchamiany na serwerze, bo pobiera pakiety z sieci i zmienia venv projektu.

## Sprawdzenie, czego brakuje, bez instalowania

Gdy chcesz tylko wiedzieć, jakie instrumentacje pasują do bibliotek, uruchom z venv projektu:

```
opentelemetry-bootstrap -a requirements
```

Tryb `requirements` jest odczytem. Wynik porównaj z listą zależności projektu: pakiety, których brakuje, dodasz przez `uv add`, albo pozwolisz zainstalować je trybem `-a install`.

Typowe sytuacje (brak śladów, brak spanów jednej biblioteki, błąd instalacji) opisuje `SKILL.md`, w rozdziale 4.

## Czego ten plik nie obejmuje

- Konfiguracji eksportera, nazwy usługi i próbkowania: to zakres programu `opentelemetry-instrument`.
- Uruchamiania odbiorcy śladów: to zakres programu `jaeger`.
- Zarządzania venv i zależnościami: to zakres programu `uv`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `opentelemetry-bootstrap` · danaco-id-0314 · plik `references/srodowisko-projektu.md`
