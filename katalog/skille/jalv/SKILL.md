---
name: jalv
description: "jalv 1.8.0: minimalny host jednej wtyczki LV2 (podanej URI albo presetem) jako klient serwera JACK, z oknem albo w trybie konsolowym (opcja i), do uruchamiania i sterowania wtyczką na żywo, na przykład Calf Compressor lub Reverb. Wymaga działającego serwera JACK, a na serwerze bez karty dźwiękowej jackd ze sterownikiem dummy. Użyj, gdy pada: uruchom wtyczkę LV2 na żywo, steruj wtyczką LV2 z konsoli, sprawdź, czy wtyczka LV2 ładuje się w hoście JACK, uruchom serwer JACK do prób. Nie zapisuje dźwięku do pliku. Efekt LV2 na plik WAV bez JACK to lv2apply, wtyczki wielu formatów jako klient JACK to carla-single, host z oknem i łańcuchem to carla."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program jalv: licencja ISC; wtyczki mają własne licencje"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dzwiek, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0501
  program: jalv
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "1.8.0"
---

# jalv

Skill opisuje polecenie `jalv` w wersji 1.8.0: minimalny host jednej wtyczki LV2, który uruchamia wtyczkę jako klienta serwera JACK. Wsadowe nakładanie efektu LV2 na plik
opisuje skill `lv2apply`, a hosta wielu formatów wtyczek skill `carla-single`.

## Do czego służy

`jalv` ładuje jedną wtyczkę LV2, wskazaną przez URI albo preset, łączy ją z serwerem JACK i pozwala nią sterować z okna lub z konsoli. Zastosowania:

- uruchomienie wtyczki LV2 na żywo z wejściem i wyjściem w portach JACK,
- sterowanie parametrami wtyczki z konsoli (`-i`), bez okna, na serwerze bez ekranu,
- szybki test, czy wtyczka LV2 ładuje się w pełnym hoście z obsługą funkcji, których nie ma `lv2apply`,
- sprawdzenie środowiska JACK z serwerem bez karty dźwiękowej (sterownik dummy).

Program nie zapisuje dźwięku do pliku i nie przetwarza plików: pracuje na strumieniu portów JACK.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Dlaczego |
|---|---|---|
| wtyczka LV2 na żywo, minimalny host | `jalv` | prosty host jednej wtyczki |
| efekt LV2 na plik WAV, wsadowo | `lv2apply` | bez JACK i bez okna |
| wtyczki LV2, VST2, VST3, LADSPA, SF2 jako klient JACK | `carla-single` | wiele formatów |
| host z oknem, łańcuch wtyczek | `carla` | pełny zestaw funkcji |
| łańcuch efektów VST3 w skrypcie | `python-dzwiek` (pedalboard) | programowy łańcuch |
| lista wtyczek i opis portów | `lv2ls`, `lv2info` | rozeznanie |
| nagranie wyjścia JACK do pliku | `jack_capture` | nie ma go na serwerze |

Zasada rozstrzygania: `jalv` wybieraj, gdy potrzebny jest host na żywo jednej wtyczki LV2. Dla plików wybierz `lv2apply`, a dla wtyczek innych formatów `carla-single`.

### Czego program nie robi

- Nie działa bez serwera JACK: kończy się kodem 1.
- Nie zapisuje dźwięku do pliku.
- Nie łączy wtyczek w łańcuch: jedna wtyczka na proces.
- Nie obsługuje formatów innych niż LV2.
- Nie ma okna na serwerze bez środowiska graficznego (użyj trybu `-i`).

## Instalacja i ścieżki na serwerze

| Co | Gdzie |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/bin/jalv` (w `PATH`) |
| Wersja | `jalv 1.8.0` (`--version` kończy się kodem 81, to nie błąd) |
| Wtyczki systemowe | `/usr/lib/lv2`, `/usr/lib/x86_64-linux-gnu/lv2` (360 sztuk widocznych bez `LV2_PATH`) |
| Serwer JACK | `jackd` ze sterownikiem `dummy` |
| Narzędzia pomocnicze | `lv2ls`, `lv2info` |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |

Program jest klientem: nie zapisuje plików i nie ma stanu. Dzienniki serwera JACK trzymaj w `$TMPDIR`.

## Zasady uruchamiania

1. **Najpierw serwer JACK.** Bez niego `jalv` kończy się kodem 1.
2. **Nazwany serwer próbny.** `jackd -n nazwa -d dummy`, potem `JACK_DEFAULT_SERVER=nazwa`; chroni przed kolizją z cudzym serwerem.
3. **`JACK_NO_AUDIO_RESERVATION=1`** przed uruchomieniem hosta.
4. **Tryb `-i` na serwerze bez ekranu.** Okno wymaga środowiska graficznego.
5. **Zawsze `timeout` w skryptach.** Host działa do przerwania; kod 124 oznacza, że żył do końca czasu.
6. **Kontrolowane standardowe wejście.** Tryb konsolowy czeka na polecenia ze standardowego wejścia.
7. **Zatrzymuj tylko swoje procesy.** Serwer próbny i host po pracy; cudzych serwerów JACK nie ruszaj.
8. **URI sprawdzone w `lv2ls`.** Nie zgaduj; `lv2info` pokazuje porty.
9. **Nie oczekuj pliku wynikowego.** Do plików służy `lv2apply`.
10. **Wyniki prób w `$TMPDIR`.** Nie w katalogu domowym konta.

## Opcje

| Opcja | Działanie |
|---|---|
| `-i` | tryb konsolowy bez okna |
| `-h` | pomoc programu |
| `--version` | wersja; kończy się kodem 81 |
| `URI` lub preset | wtyczka do załadowania |

Opcji spoza tabeli nie dopisuj z pamięci; sprawdź pomoc programu. Serwer JACK i uruchamianie: `references/serwer-jack-i-uruchamianie.md`. Wybór wtyczek i sterowanie:
`references/wtyczki-i-sterowanie.md`.

## Przepisy

Przepisy uruchamiane używają nazwanego serwera JACK ze sterownikiem dummy, zakładanego i zatrzymywanego przez skrypt z paczki.

### Przepis 1: wersja programu

```bash przepis
jalv --version 2>&1 | grep -o 'jalv 1.8.0'
# oczekiwane: jalv 1.8.0
```

### Przepis 2: wtyczka Calf Compressor jest widoczna

```bash przepis
lv2ls | grep -o 'http://calf.sourceforge.net/plugins/Compressor' | sort -u
# oczekiwane: http://calf.sourceforge.net/plugins/Compressor
```

### Przepis 3: wtyczka Calf Reverb jest widoczna

```bash przepis
lv2ls | grep -o 'http://calf.sourceforge.net/plugins/Reverb' | sort -u
# oczekiwane: http://calf.sourceforge.net/plugins/Reverb
```

### Przepis 4: opis portów wtyczki

```bash przepis
lv2info http://calf.sourceforge.net/plugins/Compressor | grep -o 'http://calf.sourceforge.net/plugins/Compressor' | sort -u
# oczekiwane: http://calf.sourceforge.net/plugins/Compressor
```

### Przepis 5: brak serwera JACK

Wskazanie nieistniejącego serwera i zakaz jego uruchamiania daje błąd połączenia.

```bash przepis
JACK_NO_START_SERVER=1 JACK_DEFAULT_SERVER=nie-ma-takiego-serwera timeout 10 jalv -i http://calf.sourceforge.net/plugins/Compressor < /dev/null > /dev/null 2>&1
echo "kod=$?"
# oczekiwane: kod=1
```

### Przepis 6: host działa na serwerze próbnym

```bash przepis
sh "$SKILL_DIR/scripts/host-na-serwerze-probnym.sh" http://calf.sourceforge.net/plugins/Compressor 8
# oczekiwane: kod_hosta=124
```

### Przepis 7: nieistniejąca wtyczka na serwerze próbnym

```bash przepis-bez-uruchomienia
# powód: kod wyjścia hosta dla nieznanego URI nie jest ustalony w źródłach skilla; sprawdź go na własnym środowisku
sh "$SKILL_DIR/scripts/host-na-serwerze-probnym.sh" http://example.invalid/nie-ma 5
```

### Przepis 8: ręczny serwer JACK i host w tle

```bash przepis-bez-uruchomienia
# powód: zostawia w tle serwer JACK i host, które trzeba zatrzymać; dla testu paczki wystarcza skrypt
export JACK_NO_AUDIO_RESERVATION=1
jackd -n danaco-proba -d dummy -r 48000 -p 1024 > "$TMPDIR/jackd-proba.log" 2>&1 &
export JACK_DEFAULT_SERVER=danaco-proba
timeout 8 jalv -i http://calf.sourceforge.net/plugins/Reverb
```

## Scenariusze zleceń

### A. Sprawdzenie, czy wtyczka LV2 ładuje się w pełnym hoście

1. Znajdź URI (`lv2ls -n`, `lv2ls`) i obejrzyj porty (`lv2info URI`).
2. Uruchom `scripts/host-na-serwerze-probnym.sh URI 8`.
3. Kod 124 oznacza, że wtyczka załadowała się i działała do końca czasu; inny kod opisz w raporcie.
4. Porównaj z wynikiem `lv2apply` na krótkim pliku, jeśli zlecenie dotyczy też przetwarzania plików.

### B. Sterowanie wtyczką z konsoli

1. Uruchom nazwany serwer JACK (`jackd -n nazwa -d dummy`).
2. Uruchom `jalv -i URI` z kontrolowanym standardowym wejściem i limitem czasu.
3. Poznaj dostępne polecenia z pomocy hosta przed ich użyciem.
4. Po pracy zatrzymaj host i serwer.

### C. Przygotowanie środowiska JACK do prób

1. Wybierz nazwę serwera próbnego.
2. Uruchom `jackd` ze sterownikiem dummy i sprawdź, że proces działa.
3. Ustaw `JACK_DEFAULT_SERVER` dla kolejnych poleceń.
4. Po zakończeniu prób zatrzymaj serwer i usuń dziennik.

### D. Wybór między hostami

1. Ustal, czy zadanie dotyczy pliku (wtedy `lv2apply`) czy strumienia na żywo.
2. Ustal format wtyczki: LV2 (wtedy `jalv`), inny (wtedy `carla-single`).
3. Przy potrzebie okna i łańcucha wskaż `carla`.

## Najczęstsze pułapki

1. **Brak serwera JACK.** Kod 1 i komunikat o braku połączenia z systemem audio.
2. **Użycie kodu wyjścia `--version`.** Wynosi 81; sprawdzaj tekst.
3. **Host bez limitu czasu.** Tryb konsolowy czeka na stdin bez końca.
4. **Okno na serwerze bez ekranu.** Użyj trybu `-i`.
5. **Oczekiwanie pliku z dźwiękiem.** `jalv` go nie zapisuje.
6. **Kolizja z cudzym serwerem JACK.** Używaj nazwanego serwera próbnego.
7. **Pozostawiony serwer JACK.** Zajmuje zasoby; zatrzymaj po pracy.
8. **URI zgadnięte z pamięci.** Sprawdź w `lv2ls`.
9. **Wtyczka spoza katalogów systemowych.** Ustaw `LV2_PATH`.
10. **Użycie do wsadowego przetwarzania plików.** Właściwy jest `lv2apply`.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod 1, brak połączenia z systemem audio | brak serwera JACK | uruchom `jackd -n nazwa -d dummy` |
| wtyczka nie została znaleziona | zły URI lub niewidoczny katalog | `lv2ls`, `LV2_PATH` |
| ostrzeżenie `Cannot use real-time scheduling` | brak uprawnień do czasu rzeczywistego | zignoruj, nie przeszkadza |
| host nie kończy pracy | brak `timeout` | dodaj limit czasu |
| brak okna wtyczki | brak środowiska graficznego | tryb `-i` |
| `--version` zwraca kod 81 | zachowanie programu | sprawdzaj tekst `jalv 1.8.0` |
| kolizja nazwy serwera | już działa serwer o tej nazwie | inna nazwa |

## Weryfikacja wyniku

1. Wersja programu potwierdzona tekstem `jalv 1.8.0`.
2. URI wtyczki występuje w wyniku `lv2ls`.
3. Host na serwerze próbnym kończy się kodem 124 (żył do końca czasu).
4. Serwer próbny zatrzymany, a proces `jackd` o nazwie próbnej nie istnieje.
5. W raporcie: URI, nazwa serwera próbnego, kod hosta, informacja o zatrzymaniu procesów.

## Łączenie z innymi programami

1. `lv2ls` i `lv2info` służą do znajdowania wtyczek i opisu portów.
2. `lv2apply` nakłada efekt LV2 na plik, bez JACK.
3. `carla-single` uruchamia wtyczki wielu formatów jako klient JACK.
4. `carla` jest hostem z oknem i łańcuchem.
5. `jackd` zapewnia serwer dla hosta.
6. `python-dzwiek` (pedalboard) buduje łańcuchy efektów w skrypcie.

## Listy kontrolne

### Przed uruchomieniem

- [ ] Serwer JACK działa lub zostanie uruchomiony skryptem.
- [ ] URI wtyczki sprawdzone w `lv2ls`.
- [ ] Limit czasu ustawiony.
- [ ] Wybrany tryb: konsola (`-i`) lub okno.

### Po pracy

- [ ] Host zatrzymany.
- [ ] Serwer próbny zatrzymany.
- [ ] Dziennik serwera usunięty z `$TMPDIR`.
- [ ] Wynik prób opisany w raporcie.

## Wzór raportu

| Pole | Treść |
|---|---|
| Wtyczka | URI |
| Serwer JACK | nazwa i sterownik |
| Host | polecenie i tryb |
| Wynik | kod wyjścia i czas pracy |
| Zatrzymanie | czy procesy zostały zatrzymane |
| Uwagi | ograniczenia (brak pliku wynikowego) |

## Rozstrzyganie niejasności w zleceniu

- „Uruchom wtyczkę LV2”: ustal, czy chodzi o plik (wtedy `lv2apply`) czy o pracę na żywo (wtedy `jalv`).
- „Nagraj wynik wtyczki”: `jalv` nie zapisuje dźwięku; wskaż `lv2apply` albo ustal sposób nagrania z portów JACK.
- „Przetestuj wtyczkę VST”: `carla-single`.
- „Potrzebuję okna wtyczki”: wskaż `carla` i środowisko graficzne.

## Najczęstsze pytania

**Dlaczego `jalv` kończy się kodem 1?**
Nie ma serwera JACK; uruchom `jackd` ze sterownikiem dummy.

**Dlaczego `--version` zwraca kod 81?**
Tak zachowuje się program; sprawdzaj tekst.

**Czy `jalv` zapisze wynik do pliku?**
Nie; użyj `lv2apply`.

**Jak uruchomić host bez okna?**
Opcją `-i`.

**Ile wtyczek jest dostępnych?**
360 widocznych bez `LV2_PATH`.

## Słownik pojęć

- **JACK:** serwer dźwięku do łączenia aplikacji audio.
- **Sterownik dummy:** sterownik JACK bez karty dźwiękowej.
- **Host:** program uruchamiający wtyczkę.
- **URI wtyczki:** unikalny adres wtyczki LV2.
- **Preset:** zapisany zestaw ustawień wtyczki.
- **Port JACK:** punkt połączenia dźwięku między klientami.

## Kolejność działań przy zleceniu

1. Ustal cel: test środowiska, uruchomienie wtyczki na żywo albo wybór hosta.
2. Znajdź URI wtyczki i obejrzyj jej porty.
3. Przygotuj nazwany serwer JACK ze sterownikiem dummy.
4. Uruchom `jalv -i` z limitem czasu i kontrolowanym wejściem.
5. Odczytaj kod wyjścia i zinterpretuj go.
6. Zatrzymaj host i serwer próbny.
7. Opisz wynik w raporcie.

## Dane i prywatność

- Program działa lokalnie i niczego nie wysyła na zewnątrz.
- Dziennik serwera JACK nie zawiera treści dźwięku; usuń go po pracy.
- Wtyczki mają własne licencje; sprawdź je przed użyciem w produkcie komercyjnym.

## Granice zastosowania

`jalv` potwierdza, że wtyczka ładuje się i pracuje w hoście JACK, ale nie ocenia jakości jej brzmienia i nie tworzy plików. Do obróbki plików użyj `lv2apply`, a do
produkcji z oknem i łańcuchem `carla`. Ocena brzmienia należy do człowieka.

## Rola serwera JACK

JACK jest serwerem, do którego klienci dźwięku podłączają się przez porty. Host `jalv` jest jednym klientem: tworzy porty wejścia i wyjścia wtyczki, a zewnętrzne
połączenia między klientami wykonuje się po stronie serwera. Na tym serwerze nie ma karty dźwiękowej, więc serwer ze sterownikiem `dummy` zapewnia wyłącznie
przetwarzanie w rytmie zegara, bez wyjścia do głośników.

| Parametr serwera | Znaczenie | Wartość z przepisów |
|---|---|---|
| `-n nazwa` | nazwa serwera | `danaco-proba` lub nazwa z numerem procesu |
| `-d dummy` | sterownik bez urządzenia | zawsze na tym serwerze |
| `-r` | częstotliwość próbkowania | 48000 |
| `-p` | rozmiar bufora w próbkach | 1024 |

Zmiana częstotliwości lub bufora zmienia opóźnienie i obciążenie procesora; dla prób wystarczą wartości z tabeli.

## Typowe zlecenia i sposób ich wykonania

| Zlecenie | Sposób | Uwaga |
|---|---|---|
| "sprawdź, czy wtyczka X ładuje się w pełnym hoście" | scenariusz A | kod 124 oznacza powodzenie |
| "uruchom Calf Reverb na żywo" | serwer próbny, `jalv -i URI` z limitem czasu | brak wyjścia do głośników |
| "przetwórz plik wtyczką LV2" | wskaż `lv2apply` | `jalv` nie pracuje na plikach |
| "zapisz wynik wtyczki do pliku" | wskaż `lv2apply` albo ustal nagranie z portów JACK | `jack_capture` nie jest zainstalowany |
| "uruchom wtyczkę VST" | wskaż `carla-single` | `jalv` obsługuje tylko LV2 |
| "pokaż okno wtyczki" | wskaż `carla` i środowisko graficzne | tryb `-i` jest bez okna |

## Interpretacja kodów wyjścia

| Kod | Znaczenie | Działanie |
|---|---|---|
| 124 | `timeout` przerwał działający host | wtyczka załadowana i działała; wynik pozytywny |
| 1 | brak serwera JACK lub brak wtyczki | uruchom serwer, sprawdź URI |
| 81 | kod `--version` | nie jest błędem |
| 0 | host zakończył się sam | polecenie zakończenia ze standardowego wejścia lub koniec wejścia |

Przy kodzie innym niż wymienione zapisz w raporcie dokładny komunikat z wyjścia diagnostycznego i polecenie, którym go uzyskano.

## Plan awaryjny

| Sytuacja | Działanie |
|---|---|
| serwer JACK nie startuje | odczytaj dziennik w `$TMPDIR`, sprawdź, czy nazwa nie jest zajęta, wybierz inną |
| host kończy się natychmiast kodem 1 | sprawdź `JACK_DEFAULT_SERVER` i czy serwer o tej nazwie działa |
| wtyczka nie jest znaleziona | `lv2ls | grep nazwa`, ewentualnie `LV2_PATH` dla bundla spoza systemu |
| host zawisł | przerwij go limitem czasu; zapisz, że brak limitu w poleceniu był przyczyną |
| na serwerze została stara instancja `jackd` | zatrzymaj tylko instancję o własnej nazwie próbnej |
| zamawiający oczekuje pliku wyniku | wyjaśnij ograniczenie i zaproponuj `lv2apply` |

## Przykładowy przebieg zlecenia: test wtyczki

1. Zlecenie: "sprawdź, czy Calf Compressor działa na żywo".
2. Sprawdzenie widoczności wtyczki w `lv2ls`.
3. Uruchomienie `scripts/host-na-serwerze-probnym.sh http://calf.sourceforge.net/plugins/Compressor 8`.
4. Odczyt wiersza `kod_hosta=124`.
5. Raport: wtyczka ładuje się w hoście, serwer próbny zatrzymany, plik wynikowy nie powstaje z założenia.

## Przykładowy przebieg zlecenia: wybór hosta dla produkcji

1. Zlecenie: "mamy 40 nagrań lektora, które trzeba przepuścić przez kompresor LV2".
2. Ustalenie, że zadanie dotyczy plików, więc `jalv` nie jest właściwy.
3. Wskazanie `lv2apply` i sprawdzenie zgodności wtyczki.
4. Jeżeli wtyczka nie działa w `lv2apply`, wskazanie `carla` albo `pedalboard`.
5. Raport z uzasadnieniem wyboru narzędzia.

## Pytania do zamawiającego

1. Czy wtyczka ma pracować na żywo, czy ma przetwarzać pliki?
2. Jakiego formatu jest wtyczka: LV2 czy inny?
3. Czy potrzebne jest okno wtyczki, czy wystarczy sterowanie z konsoli?
4. Czy wynik ma być zapisany do pliku?
5. Czy zamawiający zna URI wtyczki?

Odpowiedzi decydują o wyborze hosta; w większości zleceń dotyczących plików właściwym narzędziem jest `lv2apply`.

## Zasady oddawania wyniku

1. Podaj URI wtyczki, nazwę serwera próbnego i polecenie hosta.
2. Podaj kod wyjścia i jego znaczenie.
3. Potwierdź, że procesy próbne zostały zatrzymane.
4. Wskaż ograniczenia: brak pliku wynikowego, brak wyjścia do głośników.
5. Wskaż licencję wtyczki, jeśli wynik ma być użyty komercyjnie.

## Bezpieczeństwo i higiena procesów

- Serwer JACK i host uruchamiaj w tle z dziennikiem, a po pracy zatrzymuj je tym samym identyfikatorem procesu.
- Nie zatrzymuj procesów cudzych kont ani cudzych serwerów JACK; sprawdź właściciela (`ps -o pid,user,cmd -p PID`).
- Nie zostawiaj procesów w tle po zakończeniu zlecenia.
- Dzienniki z `$TMPDIR` usuń po pracy.

## Dobre praktyki

1. Zawsze używaj nazwanego serwera JACK, aby uniknąć kolizji.
2. Zapisuj w raporcie pełne polecenie hosta, aby próbę można było powtórzyć.
3. Dla wtyczek spoza systemu ustawiaj `LV2_PATH` tylko na czas polecenia.
4. Sprawdzaj URI w `lv2ls`, zanim uruchomisz host.
5. Traktuj kod 124 jako sukces próby ładowania, a nie jako błąd.
6. Do przetwarzania plików nie używaj `jalv`.

## Granice odpowiedzialności wykonawcy

- Wykonawca uruchamia i zatrzymuje serwer próbny oraz host, a wynik prób opisuje liczbowo.
- Wykonawca nie ocenia brzmienia wtyczki ani jakości efektu.
- Wykonawca nie zatrzymuje cudzych procesów i nie zmienia ustawień dźwięku serwera.
- Wykonawca zgłasza, gdy zlecenie wymaga pliku wyniku, którego `jalv` nie tworzy.

## Porównanie hostów LV2 na serwerze

| Cecha | `jalv` | `lv2apply` | `carla-single` |
|---|---|---|---|
| tryb pracy | na żywo przez JACK | wsadowy, plik na plik | na żywo przez JACK |
| wymaga serwera JACK | tak | nie | tak |
| formaty wtyczek | LV2 | LV2 | LV2, VST2, VST3, LADSPA, DSSI, SF2 |
| okno wtyczki | tak, bez `-i` | nie | zależnie od wtyczki |
| zapis dźwięku do pliku | nie | tak | nie |
| złożone wtyczki z funkcjami hosta | obsługiwane | część kończy się błędem | obsługiwane |
| zastosowanie | test i praca jednej wtyczki | obróbka serii plików | test wtyczek różnych formatów |

Tabela pomaga wybrać narzędzie przed uruchomieniem: gdy zlecenie dotyczy pliku, zacznij od `lv2apply`; gdy wtyczka nie działa w `lv2apply`, a ma być użyta na
strumieniu, wybierz `jalv` lub `carla-single`.

## Co zapisać w raporcie z próby

1. URI wtyczki i jej nazwę.
2. Nazwę serwera JACK, sterownik i parametry (`-r`, `-p`).
3. Polecenie hosta z limitem czasu.
4. Kod wyjścia i jego znaczenie.
5. Informację o zatrzymaniu serwera i hosta.
6. Ograniczenia próby, czyli brak oceny brzmienia i brak pliku wyniku.

## Pliki paczki

- `references/serwer-jack-i-uruchamianie.md`: sięgnij po nią, gdy uruchamiasz serwer JACK bez karty dźwiękowej, host w trybie konsolowym albo analizujesz kody wyjścia.
- `references/wtyczki-i-sterowanie.md`: sięgnij po nią, gdy wybierasz wtyczkę, sprawdzasz jej URI i porty albo decydujesz między `jalv`, `lv2apply` i `carla-single`.
- `scripts/host-na-serwerze-probnym.sh`: uruchom go z URI wtyczki, żeby sprawdzić ją w hoście na nazwanym serwerze JACK i zatrzymać serwer po teście.

## Licencja programu

`jalv` jest wydawany na licencji ISC, bez ograniczeń komercyjnych. Wtyczki mają własne licencje; sprawdź je przed użyciem wyniku w produkcie komercyjnym.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jalv` · danaco-id-0501 · plik `SKILL.md`
