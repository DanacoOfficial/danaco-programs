---
skill: jalv
danaco-id: danaco-id-0501
program: jalv
plik: references/serwer-jack-i-uruchamianie.md
temat: "Uruchamianie jalv na danaco-nexus: serwer JACK dummy, nazwany serwer próbny, JACK_DEFAULT_SERVER, tryb konsolowy i okno, kody wyjścia, zatrzymywanie"
---

# Uruchamianie jalv i serwer JACK bez karty dźwiękowej

## Kiedy czytać ten plik

Czytaj go, gdy uruchamiasz wtyczkę LV2 na żywo programem `jalv`, gdy potrzebujesz serwera JACK na serwerze bez karty dźwiękowej, gdy host kończy się błędem połączenia
albo gdy zatrzymujesz po pracy procesy, które sam uruchomiłeś. Dobór wtyczek i sterowanie opisuje `references/wtyczki-i-sterowanie.md`.

## Wersja i obecność programu

`jalv --version` wypisuje `jalv 1.8.0`, ale kończy się kodem 81, więc nie używaj kodu wyjścia jako dowodu. Sprawdzaj wynik tekstowy:

```bash
jalv --version 2>&1 | grep -o 'jalv 1.8.0'
```

## Dlaczego potrzebny jest serwer JACK

`jalv` jest klientem JACK: czyta i zapisuje dźwięk przez porty serwera JACK, a nie przez pliki. Bez działającego serwera kończy się kodem 1 z komunikatem o braku połączenia
z systemem audio (`Failed to connect to audio system`). Na tym serwerze nie ma karty dźwiękowej, więc używa się sterownika `dummy`, który zapewnia przetwarzanie bez
urządzenia.

## Serwer JACK do prób

```bash
export JACK_NO_AUDIO_RESERVATION=1
jackd -n danaco-proba -d dummy -r 48000 -p 1024 > "$TMPDIR/jackd-proba.log" 2>&1 &
export JACK_DEFAULT_SERVER=danaco-proba
```

| Element | Znaczenie |
|---|---|
| `-n nazwa` | nazwa serwera; chroni przed kolizją z cudzym serwerem JACK |
| `-d dummy` | sterownik bez karty dźwiękowej |
| `-r 48000` | częstotliwość próbkowania |
| `-p 1024` | rozmiar bufora w próbkach |
| `JACK_NO_AUDIO_RESERVATION=1` | brak rezerwacji urządzenia audio |
| `JACK_DEFAULT_SERVER` | wskazuje klientowi serwer o podanej nazwie |

Na serwerze bez uprawnień do planowania czasu rzeczywistego `jackd` wypisuje ostrzeżenia `Cannot use real-time scheduling`; nie przeszkadzają one w pracy.

Skrypt `scripts/host-na-serwerze-probnym.sh URI [SEKUNDY]` robi całość jednym poleceniem: startuje nazwany serwer, uruchamia `jalv` na zadany czas, wypisuje `kod_hosta=N`
i zatrzymuje serwer. Kod 124 oznacza, że host działał do końca przydzielonego czasu, czyli wtyczka załadowała się i pracowała.

## Uruchomienie hosta

```bash
jalv -i http://calf.sourceforge.net/plugins/Compressor
```

Opcja `-i` uruchamia tryb konsolowy bez okna. Host czeka na polecenia ze standardowego wejścia, więc w skryptach zawsze ustaw limit czasu (`timeout`) i podaj otwarte
standardowe wejście na czas próby. Bez opcji `-i` host próbuje otworzyć okno wtyczki, które na serwerze bez ekranu wymaga środowiska graficznego.

## Kody wyjścia

| Kod | Znaczenie |
|---|---|
| 124 | polecenie `timeout` przerwało działający host (wtyczka żyła do końca czasu) |
| 1 | brak serwera JACK albo wtyczka nie została znaleziona |
| 81 | kod wyjścia `--version`; nie oznacza błędu |

## Zatrzymywanie

Po pracy zatrzymaj wyłącznie procesy, które sam uruchomiłeś: serwer JACK (`kill PID`) i hosty. Serwer o nazwie próbnej łatwo rozpoznać po nazwie w wierszu polecenia
(`ps -eo pid,cmd | grep 'jackd -n danaco-proba'`). Cudzych serwerów JACK nie zatrzymuj bez polecenia właściciela.

## Czego jalv nie robi

`jalv` nie zapisuje dźwięku do pliku. Wynik pracy wtyczki trzeba nagrać z portów JACK, na przykład programem `jack_capture`, którego na serwerze nie ma. Do przetwarzania
plików służy `lv2apply`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jalv` · danaco-id-0501 · plik `references/serwer-jack-i-uruchamianie.md`
