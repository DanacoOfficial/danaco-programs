---
name: carla-single
description: "carla-single (Carla 2.5.10): uruchamia jedną wtyczkę audio (LV2, VST2, VST3, LADSPA, DSSI albo sfont SF2) jako osobnego klienta serwera JACK, składnia carla-single architektura format nazwa-albo-URI etykieta. Wymaga działającego serwera JACK, na serwerze bez karty dźwiękowej jackd ze sterownikiem dummy, i dla wtyczek LV2 ustawionego LV2_PATH. Użyj, gdy pada: uruchom wtyczkę VST lub LV2 jako klienta JACK, szybki test wtyczki VST3 albo LV2 w hoście, sprawdź czy wtyczka się ładuje. Działa do przerwania, więc w skryptach z timeout. Efekt na plik bez JACK to lv2apply, wtyczka LV2 w minimalnym hoście to jalv, a host z oknem i łańcuchem to carla."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program Carla: licencja GPL-2.0 lub nowsza; wtyczki mają własne licencje"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dzwiek, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0490
  program: carla-single
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "2.5.10"
---

# carla-single

Skill opisuje polecenie `carla-single` z pakietu Carla 2.5.10: host jednej wtyczki audio jako osobnego klienta serwera JACK, dla wielu formatów. Minimalny host wtyczek LV2
opisuje skill `jalv`, a wsadowe nakładanie efektu LV2 na plik skill `lv2apply`.

## Do czego służy

`carla-single` ładuje jedną wtyczkę wskazanego formatu i uruchamia ją jako samodzielnego klienta JACK, bez pełnego okna hosta Carla. Zastosowania:

- szybki test wtyczki VST2, VST3 lub LV2 w pełnym hoście, który obsługuje funkcje niedostępne w `lv2apply`,
- uruchomienie jednej wtyczki jako osobnego programu JACK z wejściem i wyjściem w portach serwera,
- sprawdzenie, czy wtyczka (także LADSPA, DSSI, SF2) ładuje się w środowisku serwera.

Program nie zapisuje dźwięku do pliku, nie łączy wtyczek w łańcuch i nie pracuje bez serwera JACK.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Dlaczego |
|---|---|---|
| jedna wtyczka dowolnego formatu jako klient JACK | `carla-single` | wiele formatów w jednym poleceniu |
| minimalny host wtyczki LV2 na żywo | `jalv` | prosty, tryb konsolowy |
| efekt LV2 na plik WAV, wsadowo | `lv2apply` | bez JACK i bez okna |
| host z oknem i łańcuchem wtyczek | `carla` | pełne środowisko |
| łańcuch efektów VST3 w skrypcie | `python-dzwiek` (pedalboard) | programowy łańcuch |
| lista wtyczek LV2 i opis portów | `lv2ls`, `lv2info` | rozeznanie |

Zasada rozstrzygania: `carla-single` wybieraj, gdy wtyczka ma format inny niż LV2 albo gdy chcesz ją sprawdzić w hoście z pełną obsługą funkcji. Dla plików wybierz `lv2apply`.

### Czego program nie robi

- Nie działa bez serwera JACK: kończy się kodem 1.
- Nie zapisuje dźwięku do pliku.
- Nie łączy wtyczek w łańcuch.
- Nie szuka wtyczek LV2 w katalogu `/usr/lib/x86_64-linux-gnu/lv2` bez ustawionego `LV2_PATH`.
- Nie kończy się sam: działa do przerwania.

## Instalacja i ścieżki na serwerze

| Co | Gdzie |
|---|---|
| Polecenie | `/danaco/programy/bin/carla-single` (w `PATH`) |
| Wersja | Carla 2.5.10 |
| Wtyczki LV2 systemowe | `/usr/lib/lv2`, `/usr/lib/x86_64-linux-gnu/lv2` (wtyczki Calf w drugim katalogu) |
| Serwer JACK | `jackd` ze sterownikiem `dummy` |
| Narzędzia pomocnicze | `lv2ls`, `lv2info` |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |

Program nie zapisuje plików ani nie ma stanu trwałego. Dzienniki serwera JACK trzymaj w `$TMPDIR`.

## Zasady uruchamiania

1. **Najpierw serwer JACK.** Bez niego kod 1 i komunikat o błędzie inicjalizacji silnika.
2. **Nazwany serwer próbny.** `jackd -n nazwa -d dummy`, potem `JACK_DEFAULT_SERVER=nazwa`.
3. **`LV2_PATH` dla wtyczek LV2.** `/usr/lib/lv2:/usr/lib/x86_64-linux-gnu/lv2`.
4. **Zawsze `timeout`.** Program działa do przerwania; kod 124 oznacza, że host żył do końca czasu.
5. **Format i nazwa z wyniku polecenia bez argumentów.** Nie zakładaj ich z pamięci.
6. **Zatrzymuj po pracy tylko swoje procesy.** Serwer próbny i host.
7. **Nie oczekuj pliku wynikowego.** Do plików służy `lv2apply`.
8. **Wtyczki spoza systemu w `LV2_PATH` tylko na czas polecenia.**
9. **Dzienniki w `$TMPDIR`.** Usuń je po pracy.
10. **Licencje wtyczek przed użyciem komercyjnym.**

## Składnia

```
carla-single [architektura] format nazwa-albo-URI [etykieta]
```

Wywołanie bez argumentów wypisuje użycie wraz z wierszem `Possible archs` i kończy się kodem 0. Szczegóły składni i porównanie z innymi hostami:
`references/skladnia-i-formaty.md`. Serwer JACK i diagnostykę opisuje `references/serwer-jack-i-diagnostyka.md`.

## Przepisy

Przepisy uruchamiane używają nazwanego serwera JACK ze sterownikiem dummy, zakładanego i zatrzymywanego przez skrypt z paczki.

### Przepis 1: użycie programu

```bash przepis
timeout 10 carla-single 2>&1 | grep -o 'Possible archs' | sort -u
# oczekiwane: Possible archs
```

### Przepis 2: wtyczka Calf Reverb jest widoczna

```bash przepis
lv2ls | grep -o 'http://calf.sourceforge.net/plugins/Reverb' | sort -u
# oczekiwane: http://calf.sourceforge.net/plugins/Reverb
```

### Przepis 3: wtyczka Calf Compressor jest widoczna

```bash przepis
lv2ls | grep -o 'http://calf.sourceforge.net/plugins/Compressor' | sort -u
# oczekiwane: http://calf.sourceforge.net/plugins/Compressor
```

### Przepis 4: brak serwera JACK

Wskazanie nieistniejącego serwera i zakaz jego uruchamiania daje błąd inicjalizacji.

```bash przepis
LV2_PATH=/usr/lib/lv2:/usr/lib/x86_64-linux-gnu/lv2 JACK_NO_START_SERVER=1 JACK_DEFAULT_SERVER=nie-ma-takiego-serwera timeout 20 carla-single lv2 http://calf.sourceforge.net/plugins/Reverb > /dev/null 2>&1
echo "kod=$?"
# oczekiwane: kod=1
```

### Przepis 5: host działa na serwerze próbnym

```bash przepis
sh "$SKILL_DIR/scripts/host-na-serwerze-probnym.sh" lv2 http://calf.sourceforge.net/plugins/Reverb 8
# oczekiwane: kod_hosta=124
```

### Przepis 6: druga wtyczka na serwerze próbnym

```bash przepis
sh "$SKILL_DIR/scripts/host-na-serwerze-probnym.sh" lv2 http://calf.sourceforge.net/plugins/Compressor 8
# oczekiwane: kod_hosta=124
```

### Przepis 7: wtyczka niewidoczna bez LV2_PATH

```bash przepis-bez-uruchomienia
# powód: komunikat Failed to find the requested plugin i kod wyjścia zależą od kolejności inicjalizacji silnika i nie są ustalone w źródłach skilla
env -u LV2_PATH JACK_DEFAULT_SERVER=danaco-proba timeout 20 carla-single lv2 http://calf.sourceforge.net/plugins/Reverb
```

### Przepis 8: wtyczka VST3

```bash przepis-bez-uruchomienia
# powód: wymaga zainstalowanej wtyczki VST3, a jej nazwa i architektura zależą od instalacji; sprawdź użycie przepisem 1
JACK_DEFAULT_SERVER=danaco-proba timeout 20 carla-single vst3 NAZWA_WTYCZKI
```

## Scenariusze zleceń

### A. Test, czy wtyczka LV2 ładuje się w pełnym hoście

1. Znajdź URI (`lv2ls`) i obejrzyj porty (`lv2info URI`).
2. Uruchom `scripts/host-na-serwerze-probnym.sh lv2 URI 8`.
3. Kod 124 oznacza, że wtyczka załadowała się i działała; inny kod opisz w raporcie.
4. Dla zleceń dotyczących plików porównaj z wynikiem `lv2apply` na krótkim pliku.

### B. Test wtyczki innego formatu

1. Odczytaj użycie (`carla-single` bez argumentów) i listę architektur.
2. Ustal nazwę wtyczki i jej format.
3. Uruchom na nazwanym serwerze JACK z limitem czasu.
4. Odczytaj kod wyjścia; opisz komunikaty z wyjścia diagnostycznego.

### C. Przygotowanie środowiska JACK do prób

1. Wybierz nazwę serwera próbnego.
2. Uruchom `jackd` ze sterownikiem dummy i sprawdź, że proces działa.
3. Ustaw `JACK_DEFAULT_SERVER`.
4. Po próbach zatrzymaj serwer i usuń dziennik.

### D. Wybór hosta

1. Gdy zadanie dotyczy plików, wybierz `lv2apply`.
2. Gdy wtyczka to LV2 i wystarczy minimalny host, wybierz `jalv`.
3. Gdy wtyczka ma inny format, wybierz `carla-single`.
4. Gdy potrzebne są okno i łańcuch, wybierz `carla`.

## Najczęstsze pułapki

1. **Brak serwera JACK.** Kod 1 i komunikat o błędzie inicjalizacji.
2. **Brak `LV2_PATH`.** Komunikat o niewidocznej wtyczce.
3. **Brak `timeout`.** Program działa bez końca.
4. **Cudzy serwer JACK.** Używaj nazwanego serwera próbnego.
5. **Oczekiwanie pliku wyniku.** Program go nie tworzy.
6. **Pozostawione procesy.** Serwer i host zajmują zasoby po pracy.
7. **Format zgadywany z pamięci.** Odczytaj go z użycia programu.
8. **Użycie do przetwarzania plików.** Właściwy jest `lv2apply`.
9. **Wtyczka wymagająca okna.** Na serwerze bez ekranu wybierz inny sposób sprawdzenia.
10. **Ustawienie `LV2_PATH` na stałe.** Ustawiaj na czas polecenia.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod 1, błąd inicjalizacji silnika | brak serwera JACK | uruchom `jackd -n nazwa -d dummy` |
| `Failed to find the requested plugin` | wtyczka niewidoczna | `LV2_PATH` lub poprawna nazwa |
| host nie kończy pracy | brak limitu czasu | `timeout` |
| ostrzeżenie `Cannot use real-time scheduling` | brak uprawnień do czasu rzeczywistego | zignoruj |
| kolizja nazwy serwera | już działa serwer o tej nazwie | inna nazwa |
| brak pliku z dźwiękiem | program go nie zapisuje | `lv2apply` albo nagranie z portów JACK |
| nieznany format | błędna nazwa formatu | odczytaj użycie programu |

## Weryfikacja wyniku

1. Użycie programu wypisuje wiersz `Possible archs` (program obecny).
2. URI wtyczki występuje w wyniku `lv2ls` (dla LV2).
3. Host na serwerze próbnym kończy się kodem 124.
4. Serwer próbny zatrzymany, a proces `jackd` o nazwie próbnej nie istnieje.
5. W raporcie: format, wtyczka, nazwa serwera, kod hosta, informacja o zatrzymaniu procesów.

## Łączenie z innymi programami

1. `lv2ls` i `lv2info` służą do rozeznania wtyczek LV2.
2. `jalv` jest minimalnym hostem wtyczek LV2.
3. `lv2apply` nakłada efekt LV2 na plik bez JACK.
4. `carla` jest hostem z oknem i łańcuchem.
5. `jackd` zapewnia serwer dla hosta.
6. `python-dzwiek` (pedalboard) buduje łańcuchy efektów w skrypcie.

## Listy kontrolne

### Przed uruchomieniem

- [ ] Serwer JACK działa lub zostanie uruchomiony skryptem.
- [ ] Format i nazwa wtyczki sprawdzone.
- [ ] `LV2_PATH` ustawiony dla wtyczek LV2.
- [ ] Limit czasu ustawiony.

### Po pracy

- [ ] Host zatrzymany.
- [ ] Serwer próbny zatrzymany.
- [ ] Dziennik usunięty z `$TMPDIR`.
- [ ] Wynik prób opisany w raporcie.

## Wzór raportu

| Pole | Treść |
|---|---|
| Wtyczka | format i nazwa lub URI |
| Serwer JACK | nazwa i sterownik |
| Polecenie | pełne polecenie hosta |
| Wynik | kod wyjścia i jego znaczenie |
| Zatrzymanie | czy procesy zostały zatrzymane |
| Uwagi | ograniczenia (brak pliku wynikowego, brak oceny brzmienia) |

## Rozstrzyganie niejasności w zleceniu

- „Uruchom wtyczkę VST”: `carla-single vst2` lub `vst3` z nazwą wtyczki; ustal, czy zamawiający oczekuje pliku wyniku (wtedy inny program).
- „Przepuść plik przez wtyczkę”: `lv2apply` dla LV2; dla innych formatów `pedalboard`.
- „Potrzebuję okna wtyczki”: `carla` i środowisko graficzne.
- „Sprawdź, czy wtyczka działa”: próba na serwerze próbnym z kodem 124 jako wynikiem pozytywnym.

## Najczęstsze pytania

**Dlaczego host kończy się kodem 1?**
Nie ma serwera JACK; uruchom `jackd` ze sterownikiem dummy.

**Dlaczego wtyczka Calf nie jest znaleziona?**
Brakuje `LV2_PATH` z katalogiem `/usr/lib/x86_64-linux-gnu/lv2`.

**Czy program zapisze wynik do pliku?**
Nie; użyj `lv2apply`.

**Co oznacza kod 124?**
Limit czasu przerwał działający host: wtyczka załadowała się i pracowała.

**Czy mogę uruchomić kilka wtyczek naraz?**
Jedna instancja programu uruchamia jedną wtyczkę; łańcuch zbuduje `carla`.

## Słownik pojęć

- **JACK:** serwer dźwięku do łączenia aplikacji audio.
- **Sterownik dummy:** sterownik JACK bez karty dźwiękowej.
- **Host:** program uruchamiający wtyczkę.
- **SF2:** format banków dźwięków (SoundFont).
- **LV2_PATH:** zmienna wskazująca katalogi wtyczek LV2.
- **Klient JACK:** program podłączony do serwera przez porty.

## Kolejność działań przy zleceniu

1. Ustal cel: test ładowania wtyczki, uruchomienie na żywo albo wybór hosta.
2. Ustal format i nazwę wtyczki.
3. Przygotuj nazwany serwer JACK ze sterownikiem dummy.
4. Uruchom `carla-single` z limitem czasu.
5. Odczytaj kod wyjścia i zinterpretuj go.
6. Zatrzymaj host i serwer próbny.
7. Opisz wynik w raporcie.

## Dane i prywatność

- Program działa lokalnie i niczego nie wysyła na zewnątrz.
- Dziennik serwera JACK nie zawiera treści dźwięku; usuń go po pracy.
- Wtyczki mają własne licencje; sprawdź je przed użyciem w produkcie komercyjnym.

## Rola serwera JACK

JACK jest serwerem, do którego klienci dźwięku podłączają się przez porty. `carla-single` tworzy porty wejścia i wyjścia wtyczki, a połączenia między klientami wykonuje się
po stronie serwera. Na tym serwerze nie ma karty dźwiękowej, więc sterownik `dummy` zapewnia wyłącznie przetwarzanie w rytmie zegara, bez wyjścia do głośników.

| Parametr serwera | Znaczenie | Wartość z przepisów |
|---|---|---|
| `-n nazwa` | nazwa serwera | `danaco-proba` lub nazwa z numerem procesu |
| `-d dummy` | sterownik bez urządzenia | zawsze na tym serwerze |
| `-r` | częstotliwość próbkowania | 48000 |
| `-p` | rozmiar bufora w próbkach | 1024 |

## Interpretacja kodów wyjścia

| Kod | Znaczenie | Działanie |
|---|---|---|
| 124 | `timeout` przerwał działający host | wtyczka załadowana i działała; wynik pozytywny |
| 1 | brak serwera JACK lub brak wtyczki | uruchom serwer, sprawdź `LV2_PATH` i nazwę |
| 0 | host zakończył się sam, albo wypisano użycie | sprawdź, czy wywołanie miało argumenty |

Przy kodzie innym niż wymienione zapisz w raporcie dokładny komunikat z wyjścia diagnostycznego i polecenie, którym go uzyskano.

## Plan awaryjny

| Sytuacja | Działanie |
|---|---|
| serwer JACK nie startuje | odczytaj dziennik w `$TMPDIR`, wybierz inną nazwę |
| host kończy się natychmiast kodem 1 | sprawdź `JACK_DEFAULT_SERVER` i czy serwer o tej nazwie działa |
| wtyczka nie jest znaleziona | sprawdź `lv2ls` i `LV2_PATH` |
| host zawisł | przerwij limitem czasu i zapisz, że brak limitu był przyczyną |
| na serwerze została stara instancja `jackd` | zatrzymaj tylko instancję o własnej nazwie próbnej |
| zamawiający oczekuje pliku wyniku | wyjaśnij ograniczenie i zaproponuj `lv2apply` |

## Typowe zlecenia i sposób ich wykonania

| Zlecenie | Sposób | Uwaga |
|---|---|---|
| "sprawdź, czy wtyczka X ładuje się w pełnym hoście" | scenariusz A | kod 124 oznacza powodzenie |
| "uruchom wtyczkę VST3 na żywo" | scenariusz B | nazwa zależy od instalacji |
| "przetwórz plik wtyczką" | wskaż `lv2apply` lub `pedalboard` | `carla-single` nie pracuje na plikach |
| "pokaż okno wtyczki" | wskaż `carla` | wymaga środowiska graficznego |
| "zbuduj łańcuch efektów" | wskaż `carla` lub `pedalboard` | jedna wtyczka na proces |

## Bezpieczeństwo i higiena procesów

- Serwer JACK i host uruchamiaj w tle z dziennikiem, a po pracy zatrzymuj je tym samym identyfikatorem procesu.
- Nie zatrzymuj procesów cudzych kont ani cudzych serwerów JACK; sprawdź właściciela (`ps -o pid,user,cmd -p PID`).
- Nie zostawiaj procesów w tle po zakończeniu zlecenia.
- Dzienniki z `$TMPDIR` usuń po pracy.

## Zasady oddawania wyniku

1. Podaj format, wtyczkę, nazwę serwera próbnego i polecenie hosta.
2. Podaj kod wyjścia i jego znaczenie.
3. Potwierdź, że procesy próbne zostały zatrzymane.
4. Wskaż ograniczenia: brak pliku wynikowego, brak wyjścia do głośników.
5. Wskaż licencję wtyczki, jeśli wynik ma być użyty komercyjnie.

## Granice odpowiedzialności wykonawcy

- Wykonawca uruchamia i zatrzymuje serwer próbny oraz host, a wynik prób opisuje liczbowo.
- Wykonawca nie ocenia brzmienia wtyczki ani jakości efektu.
- Wykonawca nie zatrzymuje cudzych procesów i nie zmienia ustawień dźwięku serwera.
- Wykonawca zgłasza, gdy zlecenie wymaga pliku wyniku, którego `carla-single` nie tworzy.

## Granice zastosowania

`carla-single` potwierdza, że wtyczka ładuje się i pracuje w hoście JACK, ale nie ocenia jakości jej brzmienia i nie tworzy plików. Do obróbki plików użyj `lv2apply`, a do
produkcji z oknem i łańcuchem `carla`. Ocena brzmienia należy do człowieka.

## Porównanie hostów na serwerze

| Cecha | `carla-single` | `jalv` | `lv2apply` | `carla` |
|---|---|---|---|---|
| formaty wtyczek | LV2, VST2, VST3, LADSPA, DSSI, SF2 | LV2 | LV2 | wiele formatów |
| tryb pracy | klient JACK na żywo | klient JACK na żywo | plik na plik | host z oknem |
| wymaga serwera JACK | tak | tak | nie | tak |
| łańcuch wtyczek | nie | nie | nie | tak |
| zapis dźwięku do pliku | nie | nie | tak | zależnie od sesji |
| złożone wtyczki z funkcjami hosta | obsługiwane | obsługiwane | część kończy się błędem | obsługiwane |

Tabela pomaga wybrać narzędzie przed uruchomieniem: gdy zlecenie dotyczy pliku, zacznij od `lv2apply`; gdy wtyczka ma format inny niż LV2, wybierz `carla-single`.

## Przykładowy przebieg zlecenia: test wtyczki

1. Zlecenie: "sprawdź, czy Calf Reverb działa w hoście z pełną obsługą funkcji".
2. Sprawdzenie widoczności wtyczki w `lv2ls`.
3. Uruchomienie `scripts/host-na-serwerze-probnym.sh lv2 http://calf.sourceforge.net/plugins/Reverb 8`.
4. Odczyt wiersza `kod_hosta=124`.
5. Raport: wtyczka ładuje się w hoście, serwer próbny zatrzymany, plik wynikowy nie powstaje z założenia.

## Pytania do zamawiającego

1. Czy wtyczka ma pracować na żywo, czy ma przetwarzać pliki?
2. Jakiego formatu jest wtyczka i jak się nazywa w instalacji?
3. Czy potrzebne jest okno wtyczki, czy wystarczy test ładowania?
4. Czy wynik ma być zapisany do pliku?
5. Czy zamawiający zna ograniczenia licencyjne wtyczki?

Odpowiedzi decydują o wyborze hosta; w większości zleceń dotyczących plików właściwym narzędziem jest `lv2apply`.

## Co zapisać w raporcie z próby

1. Format i nazwę lub URI wtyczki.
2. Nazwę serwera JACK, sterownik i parametry (`-r`, `-p`).
3. Wartość `LV2_PATH`, jeśli była ustawiana.
4. Polecenie hosta z limitem czasu.
5. Kod wyjścia i jego znaczenie.
6. Informację o zatrzymaniu serwera i hosta.
7. Ograniczenia próby: brak oceny brzmienia i brak pliku wyniku.

## Dobre praktyki

1. Zawsze używaj nazwanego serwera JACK, aby uniknąć kolizji.
2. Zapisuj w raporcie pełne polecenie hosta, aby próbę można było powtórzyć.
3. Dla wtyczek spoza systemu ustawiaj `LV2_PATH` tylko na czas polecenia.
4. Traktuj kod 124 jako sukces próby ładowania, a nie jako błąd.
5. Do przetwarzania plików nie używaj `carla-single`.
6. Po każdej próbie sprawdź, że nie został żaden proces `jackd` o nazwie próbnej.

## Przykładowy przebieg zlecenia: wybór hosta dla produkcji

1. Zlecenie: "mamy 40 nagrań lektora, które trzeba przepuścić przez kompresor".
2. Ustalenie, że zadanie dotyczy plików, więc `carla-single` nie jest właściwy.
3. Wskazanie `lv2apply` i sprawdzenie zgodności wtyczki.
4. Jeżeli wtyczka nie działa w `lv2apply`, wskazanie `carla` albo `pedalboard`.
5. Raport z uzasadnieniem wyboru narzędzia.

## Wskazówki dla wtyczek innych formatów

| Format | Uwaga |
|---|---|
| LV2 | URI z `lv2ls`; wymaga `LV2_PATH` dla katalogu Calf |
| VST2, VST3 | nazwa pliku wtyczki zależy od instalacji; sprawdź użycie programu |
| LADSPA, DSSI | etykieta wtyczki w pakiecie bywa wymagana jako ostatni argument |
| SF2 | bank dźwięków wskazany nazwą pliku |

Szczegółowe nazwy i architektury odczytaj z wyniku polecenia bez argumentów. Jeśli wtyczka innego formatu nie jest zainstalowana na serwerze, zgłoś to jako blokadę zlecenia,
a nie instaluj jej na własną rękę.

## Kiedy zgłosić blokadę

1. Brak serwera JACK i brak możliwości uruchomienia sterownika dummy.
2. Brak wtyczki wskazanego formatu na serwerze.
3. Zlecenie wymaga pliku wyniku, którego program nie tworzy.
4. Zlecenie wymaga okna wtyczki na serwerze bez środowiska graficznego.

W każdym z tych przypadków opisz przyczynę i wskaż najbliższą działającą drogę do celu, na przykład `lv2apply` dla plików albo `carla` dla okna.

## Pliki paczki

- `references/skladnia-i-formaty.md`: sięgnij po nią, gdy ustalasz składnię polecenia, format i nazwę wtyczki, `LV2_PATH` albo wybierasz między `carla-single`, `jalv`, `lv2apply` i `carla`.
- `references/serwer-jack-i-diagnostyka.md`: sięgnij po nią, gdy uruchamiasz serwer JACK bez karty dźwiękowej, analizujesz komunikaty błędów albo zatrzymujesz procesy próbne.
- `scripts/host-na-serwerze-probnym.sh`: uruchom go z formatem i wtyczką, żeby sprawdzić ją w hoście na nazwanym serwerze JACK i zatrzymać serwer po teście.

## Licencja programu

Carla jest wydawana na licencji GPL w wersji 2 lub nowszej. Wtyczki mają własne licencje; sprawdź je przed użyciem wyniku w produkcie komercyjnym.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `carla-single` · danaco-id-0490 · plik `SKILL.md`
