---
skill: carla-single
danaco-id: danaco-id-0490
program: carla-single
plik: references/serwer-jack-i-diagnostyka.md
temat: "Serwer JACK dummy dla carla-single, JACK_DEFAULT_SERVER, komunikaty błędów Failed to init engine, kody wyjścia, zatrzymywanie procesów po próbie"
---

# Serwer JACK i diagnostyka carla-single

## Kiedy czytać ten plik

Czytaj go, gdy uruchamiasz `carla-single` na serwerze bez karty dźwiękowej, gdy host kończy się błędem inicjalizacji silnika, gdy wtyczka nie jest znaleziona albo gdy
zatrzymujesz po pracy procesy próbne. Składnię i formaty opisuje `references/skladnia-i-formaty.md`.

## Serwer JACK do prób

`carla-single` jest klientem JACK, więc wymaga działającego serwera. Na tym serwerze nie ma karty dźwiękowej, dlatego używa się sterownika `dummy`:

```bash
export JACK_NO_AUDIO_RESERVATION=1
jackd -n danaco-proba -d dummy -r 48000 -p 1024 > "$TMPDIR/jackd-proba.log" 2>&1 &
export JACK_DEFAULT_SERVER=danaco-proba
```

Nazwany serwer (`-n`) chroni przed kolizją z cudzym serwerem, a `JACK_DEFAULT_SERVER` wskazuje go klientowi. Ostrzeżenia `Cannot use real-time scheduling` nie przeszkadzają
w pracy. Skrypt `scripts/host-na-serwerze-probnym.sh FORMAT WTYCZKA [SEKUNDY]` wykonuje całość: uruchamia serwer, host na zadany czas, wypisuje `kod_hosta=N` i zatrzymuje serwer.

## Komunikaty i kody wyjścia

| Komunikat lub kod | Znaczenie | Naprawa |
|---|---|---|
| `Failed to init engine` / `Failed to init temporary jack client` | brak działającego serwera JACK, kod 1 | uruchom serwer JACK, ustaw `JACK_DEFAULT_SERVER` |
| `Failed to find the requested plugin` | wtyczka niewidoczna dla hosta | ustaw `LV2_PATH` na katalogi systemowe lub bundel wtyczki |
| kod 124 | `timeout` przerwał działający host | wtyczka załadowana i działała; wynik pozytywny |
| kod 0 przy wywołaniu bez argumentów | wypisanie użycia | test obecności programu |

## Zatrzymywanie

Po pracy zatrzymaj wyłącznie procesy własne: serwer JACK (`kill PID`) i host. Nazwany serwer próbny rozpoznasz po nazwie w poleceniu (`ps -eo pid,cmd | grep 'jackd -n danaco-proba'`).
Cudzych serwerów JACK i hostów nie zatrzymuj bez polecenia właściciela. Dziennik serwera w `$TMPDIR` usuń po pracy.

## Zasady przy skryptach

1. Zawsze `timeout`: program działa do przerwania.
2. Zawsze nazwany serwer JACK, nigdy domyślny.
3. Zawsze zatrzymanie serwera po próbie, także po błędzie.
4. `LV2_PATH` ustawiaj tylko na czas polecenia.
5. Wynik próby opisz liczbowo (kod wyjścia), bez oceny brzmienia.

## Kolejność diagnozy przy niepowodzeniu

1. Sprawdź, czy polecenie bez argumentów wypisuje użycie: potwierdza to obecność programu.
2. Sprawdź, czy serwer JACK o wskazanej nazwie działa (`ps -eo pid,cmd | grep jackd`).
3. Sprawdź zmienną `JACK_DEFAULT_SERVER` w powłoce, z której uruchamiasz host.
4. Sprawdź `LV2_PATH` i widoczność wtyczki w `lv2ls`.
5. Powtórz próbę skryptem z paczki na innym URI, aby odróżnić problem wtyczki od problemu środowiska.
6. Zapisz w raporcie komunikat z wyjścia diagnostycznego, kod wyjścia i wykonane kroki.

## Czego carla-single nie robi

Program nie zapisuje dźwięku do pliku, nie łączy wtyczek w łańcuch i nie obsługuje sesji. Do przetwarzania plików służy `lv2apply`, do łańcucha i okna `carla`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `carla-single` · danaco-id-0490 · plik `references/serwer-jack-i-diagnostyka.md`
