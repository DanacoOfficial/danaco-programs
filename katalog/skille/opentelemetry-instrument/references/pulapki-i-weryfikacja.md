---
skill: opentelemetry-instrument
danaco-id: danaco-id-0315
program: opentelemetry-instrument
plik: references/pulapki-i-weryfikacja.md
temat: "Objaw, przyczyna, naprawa dla opentelemetry-instrument oraz lista kontrolna weryfikacji śledzenia"
---

# Pułapki i weryfikacja

**Kiedy czytać ten plik.** Sięgnij po niego, gdy ślady nie docierają do odbiorcy, mają złą nazwę usługi, nie ma ich wcale albo log zapełnia się błędami połączenia, oraz przed oddaniem wyniku, żeby sprawdzić śledzenie realnymi poleceniami.

## Objaw, przyczyna, naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| ślady w Jaegerze pod nazwą `unknown_service` | nie ustawiono `OTEL_SERVICE_NAME` | ustaw `OTEL_SERVICE_NAME=nazwa` przed poleceniem |
| log pełen błędów połączenia | brak `OTEL_TRACES_EXPORTER`, więc wysyłka OTLP na `127.0.0.1:4317` bez odbiorcy | ustaw `console` albo `none`, albo uruchom odbiorcę i podaj `OTEL_EXPORTER_OTLP_ENDPOINT` |
| skrypt działa, ale śladów brak | aplikacja uruchomiona innym Pythonem niż środowiska `semgrep` | użyj interpretera środowiska `semgrep` albo zainstaluj distro w venv projektu |
| `No module named opentelemetry` | Python spoza środowiska, który importuje pakiet | zainstaluj `opentelemetry-distro` w venv projektu |
| brak spanów dla jednej biblioteki | brak pakietu `opentelemetry-instrumentation-<biblioteka>` | wypisz brakujące przez `opentelemetry-bootstrap -a requirements` i doinstaluj w venv projektu |
| `opentelemetry-bootstrap -a install` kończy się błędem uprawnień | polecenie z `PATH` próbuje instalować do środowiska root | uruchom z venv projektu |
| liczba spanów mniejsza niż liczba operacji | część operacji poza śledzoną biblioteką | porównaj z listą instrumentowanych bibliotek |
| zero bloków `"trace_id"` | `OTEL_TRACES_EXPORTER=none` | ustaw `console` do podglądu |
| wynik zawiera bloki JSON mieszane z wyjściem aplikacji | eksporter `console` pisze na standardowe wyjście | przekieruj wyjście do pliku i filtruj `grep` |
| polecenie zniknęło z `PATH` | to skrypt z zależności środowiska `semgrep`; zniknie przy przebudowie środowiska | użyj wersji z venv projektu |

Pięć najczęstszych pułapek z objaśnieniem leży w `SKILL.md`, w rozdziale 7.

## Weryfikacja wyniku

Śledzenie uznaj za działające, gdy zachodzą wszystkie warunki:

1. Dostawca śladów ma klasę `TracerProvider` (próba z `skrypt-probny.py`).
2. Liczba spanów równa się liczbie śledzonych operacji (`grep -c '"trace_id"'`).
3. Spany mają oczekiwaną nazwę usługi, a nie `unknown_service`.
4. Atrybuty HTTP (`http.method`, `http.url`, `http.status_code`) są obecne dla żądań `requests`.
5. Przy wysyłce OTLP ślady widać w odbiorcy pod właściwą nazwą usługi.

Polecenia kontrolne:

```
S=/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin
opentelemetry-instrument --traces_exporter console --metrics_exporter none --logs_exporter none $S/python skrypt-probny.py
grep -c '"trace_id"' wynik.txt
grep -o 'unknown_service' wynik.txt | sort -u
```

## Lista kontrolna przed oddaniem

- [ ] Użyto interpretera środowiska `semgrep` albo venv z zainstalowanym distro.
- [ ] Ustawiono `OTEL_SERVICE_NAME`.
- [ ] Eksporter ustawiono jawnie (`console`, `otlp` albo `none`).
- [ ] Przy `otlp` odbiorca nasłuchuje pod podanym adresem.
- [ ] Liczba spanów zgadza się z liczbą operacji.
- [ ] Wiadomo, jakich bibliotek instrumentacja nie obejmuje.
- [ ] Serwery próbne zatrzymano po numerze procesu, a porty zwolniono.
- [ ] Pliki próbne usunięto poleceniem `rm`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `opentelemetry-instrument` · danaco-id-0315 · plik `references/pulapki-i-weryfikacja.md`
