---
skill: opentelemetry-instrument
danaco-id: danaco-id-0315
program: opentelemetry-instrument
plik: references/konfiguracja-i-eksport.md
temat: "Konfiguracja opentelemetry-instrument: zmienne OTEL, eksport na konsolę i przez OTLP, nazwa usługi, próbkowanie, praca w venv projektu"
---

# Konfiguracja i eksport śladów

**Kiedy czytać ten plik.** Sięgnij po niego, gdy ustawiasz, dokąd mają trafiać ślady (konsola, kolektor OTLP, nic), nadajesz usłudze nazwę, ograniczasz liczbę śladów próbkowaniem albo przenosisz śledzenie z środowiska `semgrep` do venv własnego projektu. Fakty pochodzą z opisu programu w rejestrze (zweryfikowano 2026-10-01) i z pomiarów wykonanych 02.10.2026 na danaco-nexus.

## Skąd program bierze konfigurację

Polecenie `opentelemetry-instrument` czyta konfigurację z dwóch źródeł:

- zmiennych środowiskowych `OTEL_*`;
- opcji wiersza poleceń o odpowiadających im nazwach (`--traces_exporter`, `--metrics_exporter`, `--logs_exporter`).

Obie formy dają ten sam skutek. W skryptach i przepisach wygodniejsze są zmienne, bo można je ustawić jednym prefiksem przed poleceniem (`OTEL_SERVICE_NAME=sklep opentelemetry-instrument python aplikacja.py`). Opcje wiersza poleceń przydają się, gdy chcesz, żeby konfiguracja była widoczna w samym wywołaniu, jak w próbie działania z rejestru.

## Zmienne i ich działanie

| Zmienna | Opcja | Wartości | Skutek |
|---|---|---|---|
| `OTEL_SERVICE_NAME` | brak | dowolny napis, np. `sklep` | nazwa usługi w śladach; bez niej ślady mają nazwę `unknown_service` |
| `OTEL_TRACES_EXPORTER` | `--traces_exporter` | `otlp`, `console`, `none` | dokąd trafiają ślady |
| `OTEL_METRICS_EXPORTER` | `--metrics_exporter` | `none` wyłącza | dokąd trafiają metryki |
| `OTEL_LOGS_EXPORTER` | `--logs_exporter` | `none` wyłącza | dokąd trafiają logi |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | brak | adres odbiorcy, np. `http://127.0.0.1:4318` | miejsce wysyłki OTLP |
| `OTEL_TRACES_SAMPLER` | brak | produkcyjnie `parentbased_traceidratio` | sposób próbkowania |
| `OTEL_TRACES_SAMPLER_ARG` | brak | np. `0.1` | ułamek śladów, które są zapisywane |

Trzy typowe konfiguracje (lokalna próba, wysyłka do Jaegera, eksport wyłączony) opisuje `SKILL.md`, w rozdziale 4.

## Domyślne zachowanie, które trzeba znać

- Bez `OTEL_TRACES_EXPORTER` i bez opcji `--traces_exporter` polecenie wysyła OTLP na `127.0.0.1:4317`.
- Przy braku odbiorcy pod tym adresem log aplikacji zapełnia się błędami połączenia.
- Zawsze więc ustaw eksporter jawnie: `console` do prób, `otlp` z adresem do pracy z kolektorem, `none` do pomiarów.
- Bez `OTEL_SERVICE_NAME` ślady trafiają pod nazwę `unknown_service`, także w Jaegerze.

## Próbkowanie w produkcji

Zapisywanie każdego śladu bywa zbyt kosztowne. Produkcyjnie ustaw:

```
OTEL_TRACES_SAMPLER=parentbased_traceidratio
OTEL_TRACES_SAMPLER_ARG=0.1
```

Wartość `0.1` oznacza jedną dziesiątą śladów. Próbkowanie `parentbased` szanuje decyzję podjętą wyżej w łańcuchu wywołań, więc ślad nie jest rwany między usługami.

## Który Python jest śledzony

Polecenie z `PATH` pochodzi ze środowiska `semgrep` i działa tylko z interpreterem tego środowiska:

```
/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin/python
```

- Uruchomienie z innym Pythonem, na przykład systemowym `python3`, zwykle uruchamia sam skrypt, ale bez instrumentacji.
- Python spoza środowiska zgłasza `No module named opentelemetry`, gdy skrypt importuje ten pakiet.
- W środowisku `semgrep` są: `opentelemetry-distro` 0.58b0 oraz instrumentacje `requests` i `threading`.
- Instrumentacja innych bibliotek wymaga pakietów `opentelemetry-instrumentation-<biblioteka>`, których tam nie ma.

## Śledzenie aplikacji projektu w jego venv

Aplikacja z własnymi zależnościami powinna być śledzona narzędziami z jej własnego venv. Kolejność:

1. W katalogu projektu dodaj pakiety: `uv add opentelemetry-distro opentelemetry-exporter-otlp`.
2. Z venv projektu uruchom `opentelemetry-bootstrap -a install`, który doinstaluje instrumentacje pasujące do bibliotek projektu.
3. Z venv projektu uruchom `OTEL_SERVICE_NAME=sklep opentelemetry-instrument python aplikacja.py`.

Dlaczego z venv, a nie z `PATH`:

- wersja z `PATH` widzi tylko pakiety środowiska `semgrep`, więc lista instrumentacji nie odpowiada zależnościom aplikacji;
- `opentelemetry-bootstrap -a install` z `PATH` próbuje instalować do środowiska należącego do root i kończy się błędem uprawnień;
- ślady aplikacji w innym Pythonie nie powstaną, jeśli distro nie jest zainstalowane w jej środowisku.

## Czego ten plik nie obejmuje

- Uruchamiania samego odbiorcy śladów: to zadanie programu `jaeger`.
- Wyboru pakietów instrumentacji do pliku wymagań: to zadanie programu `opentelemetry-bootstrap` (`-a requirements`).
- Zarządzania venv i zależnościami: to zadanie programu `uv`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `opentelemetry-instrument` · danaco-id-0315 · plik `references/konfiguracja-i-eksport.md`
