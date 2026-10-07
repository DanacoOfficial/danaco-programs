---
name: audiocpp-audiocpp-server
description: "audiocpp-audiocpp_server: serwer HTTP silnika audio.cpp (ggml, wagi GGUF, tylko CPU) z opcjonalnym interfejsem WWW (ui), który trzyma modele dźwięku w pamięci i obsługuje te same zadania co wiersz poleceń: synteza i rozpoznawanie mowy, wykrywanie mowy, separacja, a także limity pamięci i wyładowanie bezczynnych modeli. Użyj, gdy pada: uruchom lokalny serwer modeli dźwięku audio.cpp, usługa dźwiękowa AI dla aplikacji, wiele zadań pod rząd bez ponownego ładowania modelu, podgląd modeli audio.cpp w przeglądarce, sprawdź health serwera audio.cpp. Zawsze z backend cpu i na adresie lokalnym, bez uwierzytelniania. Pakiet MiniMax Music 3 przez serwer nie działa, a muzykę generuje audiocpp-audiocpp_cli. Szybka muzyka z opisu to acestep-ace-server."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program audio.cpp: licencja projektu w src/LICENSE (zgodna z MIT); wagi każdego modelu mają własną licencję (docs/model_licenses.md)"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dzwiek, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0486
  program: audiocpp-audiocpp_server
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "dev"
---

# audiocpp-audiocpp_server

Skill opisuje polecenie `audiocpp-audiocpp_server`, czyli serwer HTTP silnika audio.cpp. Trzyma modele w pamięci między żądaniami, udostępnia punkty kontrolne
i opcjonalny interfejs WWW. Wiersz poleceń tego samego silnika opisuje skill `audiocpp-audiocpp-cli`, a konwerter wag skill `audiocpp-audiocpp-gguf`.

## Do czego służy

Serwer obsługuje te same zadania dźwiękowe co `audiocpp-audiocpp_cli`, ale ładuje model raz i odpowiada na kolejne żądania bez ponownego czytania wag. Zastosowania:

- usługa dźwiękowa dla aplikacji na tym samym serwerze (synteza mowy, rozpoznawanie, wykrywanie mowy),
- wiele zadań pod rząd na tym samym modelu bez ponownego ładowania,
- podgląd modeli audio.cpp w przeglądarce przez interfejs `--ui`,
- kontrola zasobów: limit liczby załadowanych modeli, wyładowanie bezczynnych modeli, próg wolnej pamięci.

Na dysku nie ma dziś wag rodzin z jednym plikiem GGUF, które nadawałyby się do konfiguracji serwera, więc serwer uruchomiony z `--ui` ma 0 modeli. Jest to nadal
poprawny test środowiska i podgląd interfejsu.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Dlaczego |
|---|---|---|
| usługa HTTP modeli dźwięku audio.cpp | `audiocpp-audiocpp_server` | modele w pamięci między żądaniami |
| jednorazowe zadanie dźwiękowe | `audiocpp-audiocpp_cli` | bez zasobów trzymanych w tle |
| muzyka z opisu modelem MiniMax Music 3 | `audiocpp-audiocpp_cli` | serwer nie przyjmuje pakietu z wieloma plikami |
| usługa generowania muzyki w rozsądnym czasie | `acestep-ace-server` | szybsza na CPU |
| podgląd lub kwantyzacja GGUF | `audiocpp-audiocpp_gguf` | konwerter i inspektor wag |
| transkrypcja | `whisperx` | model na dysku |
| lektor | `lektor-audio8`, `lektor-moss-nano`, `lektor-omnivoice` | gotowe nakładki |

Zasada rozstrzygania: serwer wybieraj, gdy kilka zadań ma korzystać z tego samego modelu albo gdy aplikacja potrzebuje interfejsu HTTP. Przy jednorazowym zadaniu
prostszy i bezpieczniejszy jest wiersz poleceń.

### Czego serwer nie robi na tym serwerze

- Nie ma uwierzytelniania, więc nie wolno go wystawiać poza adres lokalny.
- Nie przyjmuje pakietu MiniMax Music 3: start kończy się błędem o wielu plikach GGUF w katalogu modelu.
- Nie zarządza modelami: opcja `--ui-management` i ścieżka `/v1/models/load` nie są wkompilowane.
- Nie pobiera modeli i niczego nie instaluje.
- Nie korzysta z GPU.

## Instalacja i ścieżki na serwerze

| Co | Gdzie |
|---|---|
| Polecenie | `/danaco/programy/bin/audiocpp-audiocpp_server` (binarium, nie czytaj go `cat`) |
| Źródła i dokumentacja | `/danaco/programy/dzwiek/audio-cpp/src` |
| Wzór konfiguracji | `src/examples/browser_extension/supertonic_speaker/server.cpu.json` |
| Dzienniki prób | `$TMPDIR` |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |

Serwer bez `--ui-management` niczego nie zapisuje poza plikami tymczasowymi, które wysyła interfejs. Konfigurację i dzienniki trzymaj w katalogu projektu lub w
`$TMPDIR`; katalog programu jest tylko do odczytu.

## Zasady uruchamiania

1. **`--backend cpu` zawsze.** Domyślny backend zakłada GPU.
2. **Adres tylko lokalny.** `--host 127.0.0.1`; nigdy `0.0.0.0`, bo serwer nie ma uwierzytelniania.
3. **Konfiguracja albo interfejs.** Bez `--config` i bez `--ui` serwer kończy się od razu błędem.
4. **Wolny port powyżej 20000 do prób.** Port 8080 bywa zajęty.
5. **Serwer w tle z dziennikiem.** Wyjście do pliku w `$TMPDIR`.
6. **Zatrzymuj po pracy.** Tylko serwer, który sam uruchomiłeś.
7. **Limity pamięci.** `--max-loaded-models`, `--idle-unload-ms`, `--min-free-memory-mb`.
8. **`--cors-origins "*"` tylko do lokalnych prób.**
9. **Pakiet z wieloma plikami wag generuj poleceniem wiersza poleceń.**
10. **Licencja wag modelu przed użyciem komercyjnym.**

## Opcje

| Opcja | Działanie |
|---|---|
| `--host ADRES` | adres nasłuchu; domyślnie 127.0.0.1 |
| `--port N` | port; domyślnie 8080 |
| `--backend cpu` | backend obliczeń |
| `--ui` | włącza interfejs WWW |
| `--config PLIK` | plik konfiguracji z modelami |
| `--cors-origins ŹRÓDŁA` | dozwolone źródła CORS |
| `--max-loaded-models N` | liczba jednocześnie załadowanych modeli |
| `--idle-unload-ms N` | wyładowanie modelu po bezczynności |
| `--min-free-memory-mb N` | minimalna wolna pamięć przy ładowaniu |
| `--busy-timeout-ms N` | czas oczekiwania na zajęty model |

Opcji spoza tabeli nie dopisuj z pamięci: sprawdź `--help`. Szczegóły konfiguracji: `references/konfiguracja-serwera.md`.

## Przepisy

Przepisy uruchamiane używają portu próbnego na adresie lokalnym i zatrzymują serwer po teście.

### Przepis 1: pomoc zawiera opcję portu

```bash przepis
audiocpp-audiocpp_server --help 2>&1 | grep -o -e '--port' | sort -u
# oczekiwane: --port
```

### Przepis 2: pomoc zawiera opcję interfejsu

```bash przepis
audiocpp-audiocpp_server --help 2>&1 | grep -o -e '--ui' | sort -u
# oczekiwane: --ui
```

### Przepis 3: pomoc zawiera opcję konfiguracji

```bash przepis
audiocpp-audiocpp_server --help 2>&1 | grep -o -e '--config' | sort -u
# oczekiwane: --config
```

### Przepis 4: start bez konfiguracji i bez interfejsu

```bash przepis
timeout 20 audiocpp-audiocpp_server --backend cpu 2>&1 | grep -o 'missing required --config'
# oczekiwane: missing required --config
```

### Przepis 5: serwer próbny, stan usługi

```bash przepis
sh "$SKILL_DIR/scripts/serwer-probny.sh" 28090 | grep -o '"status":"ok"'
# oczekiwane: "status":"ok"
```

### Przepis 6: serwer próbny, interfejs WWW

```bash przepis
sh "$SKILL_DIR/scripts/serwer-probny.sh" 28091 | grep '^interfejs='
# oczekiwane: interfejs=200
```

### Przepis 7: ręczny start z interfejsem w tle

```bash przepis-bez-uruchomienia
# powód: zostawia proces w tle, który trzeba zatrzymać; dla testu paczki wystarcza skrypt serwer-probny.sh
audiocpp-audiocpp_server --host 127.0.0.1 --port 28090 --backend cpu --ui > "$TMPDIR/serwer.log" 2>&1 &
curl -s http://127.0.0.1:28090/health
curl -s http://127.0.0.1:28090/v1/models
kill %1
```

### Przepis 8: serwer z plikiem konfiguracji

```bash przepis-bez-uruchomienia
# powód: wymaga pakietu wag rodziny z jednym plikiem GGUF, którego na serwerze nie ma
audiocpp-audiocpp_server --config server.json > "$TMPDIR/serwer.log" 2>&1 &
curl -s http://127.0.0.1:28091/health
```

## Scenariusze zleceń

### A. Sprawdzenie środowiska serwera

1. Uruchom `scripts/serwer-probny.sh` na wolnym porcie.
2. Sprawdź wiersz `health=` (status ok, backend cpu) i `interfejs=200`.
3. Potwierdź w raporcie, że serwer został zatrzymany.

### B. Podgląd interfejsu w przeglądarce

1. Uruchom serwer z `--ui` na adresie lokalnym i wolnym porcie powyżej 20000.
2. Poinformuj zamawiającego o adresie i o tym, że dostęp z innego komputera wymaga tunelu SSH po jego stronie.
3. Po zakończeniu podglądu zatrzymaj serwer.

### C. Usługa z modelem syntezy lub rozpoznawania

1. Ustal rodzinę i sprawdź, czy wagi z jednym plikiem GGUF są na serwerze.
2. Przygotuj `server.json` według wzoru z `references/konfiguracja-serwera.md`, z `lazy_load: true`.
3. Ustaw limity pamięci i bezczynności.
4. Uruchom serwer w tle z dziennikiem w `$TMPDIR`.
5. Sprawdź `/health` i `/v1/models`, a po pierwszym żądaniu ponownie `/health`.
6. Zatrzymaj serwer po pracy albo zgłoś właścicielowi, że ma działać stale.

### D. Muzyka z modelu MiniMax Music 3

1. Nie używaj serwera; pakiet z wieloma plikami wag go nie obsługuje.
2. Użyj skilla `audiocpp-audiocpp-cli` i skryptu generowania w tle.

## Najczęstsze pułapki

1. **Brak `--ui` i `--config`.** Błąd `missing required --config`.
2. **Brak `--backend cpu`.** Błąd inicjalizacji GPU.
3. **`--host 0.0.0.0`.** Serwer bez uwierzytelniania dostępny dla sieci.
4. **Port 8080.** Często zajęty.
5. **Pakiet MiniMax Music 3 w konfiguracji.** Błąd `model directory contains 5 GGUF files`.
6. **Oczekiwanie zarządzania modelami z interfejsu.** `--ui-management` nie jest wkompilowane.
7. **Pozostawiony serwer próbny.** Zajmuje port i pamięć; zatrzymuj po teście.
8. **Brak limitów pamięci.** Modele zostają w pamięci między żądaniami.
9. **Odpowiedź 503.** Model zajęty dłużej niż `--busy-timeout-ms`.
10. **Dziennik z treścią żądań.** Usuń po pracy.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `missing required --config` | brak trybu uruchomienia | `--ui` albo `--config server.json` |
| błąd inicjalizacji GPU | domyślny backend | `--backend cpu` |
| `model directory contains 5 GGUF files` | pakiet MiniMax Music 3 | użyj wiersza poleceń |
| port zajęty | inny proces | wybierz inny port powyżej 20000 |
| brak odpowiedzi `/health` | serwer się nie uruchomił | dziennik w `$TMPDIR` |
| `/health` zwraca `models: 0` | `lazy_load` lub tryb `--ui` | model ładuje się przy pierwszym żądaniu |
| odpowiedź 503 | zajęty model | zwiększ `--busy-timeout-ms` albo ogranicz równoległość |
| interfejs niedostępny z innego komputera | adres lokalny | tunel SSH po stronie użytkownika |
| brak miejsca w pamięci | zbyt wiele modeli | `--max-loaded-models 1`, `--min-free-memory-mb` |

## Weryfikacja wyniku

1. `/health` zwraca `"status":"ok"` i `"backend":"cpu"`.
2. `/v1/models` zwraca poprawny JSON z listą modeli.
3. `/` zwraca kod 200 przy włączonym interfejsie.
4. Po teście serwer jest zatrzymany, a port wolny.
5. W raporcie: polecenie, port, adres, limity, wynik kontroli stanu i informacja o zatrzymaniu.

## Łączenie z innymi programami

1. `curl` sprawdza stan i wywołuje punkty serwera.
2. `ss` sprawdza zajętość portu.
3. `audiocpp-audiocpp_cli` wykonuje zadania jednorazowe i generuje muzykę z pakietu MiniMax Music 3.
4. `audiocpp-audiocpp_gguf` opisuje i konwertuje wagi używane w konfiguracji.
5. `acestep-ace-server` zastępuje serwer przy usłudze muzyki.
6. `whisperx` zastępuje rozpoznawanie mowy, dopóki nie ma wag asr dla audio.cpp.

## Listy kontrolne

### Przed startem

- [ ] `--backend cpu` i `--host 127.0.0.1`.
- [ ] Wolny port powyżej 20000.
- [ ] Tryb `--ui` albo `--config` wybrany.
- [ ] Dziennik w `$TMPDIR`.

### Po pracy

- [ ] Serwer zatrzymany.
- [ ] Dziennik usunięty, jeśli zawierał treść żądań.
- [ ] Raport z wynikiem kontroli stanu.

## Wzór raportu

| Pole | Treść |
|---|---|
| Polecenie | pełne polecenie uruchomienia |
| Adres i port | host i port |
| Stan | odpowiedź `/health` |
| Modele | zawartość `/v1/models` |
| Limity | opcje pamięci i bezczynności |
| Zatrzymanie | czy serwer został zatrzymany |

## Rozstrzyganie niejasności w zleceniu

- „Uruchom serwer audio.cpp”: ustal, czy ma być interfejs próbny, czy usługa z konkretnym modelem.
- „Udostępnij serwer w sieci”: nie wystawiaj portu; zaproponuj tunel SSH.
- „Generuj muzykę przez API”: wskaż `acestep-ace-server`, bo pakiet MiniMax Music 3 nie działa w serwerze.
- „Załaduj model z interfejsu”: zarządzanie modelami jest wyłączone; modele wskazuje plik konfiguracji.

## Najczęstsze pytania

**Dlaczego `/health` pokazuje 0 modeli?**
W trybie interfejsu nie ładuje się żadnych modeli, a przy `lazy_load` model ładuje się dopiero przy pierwszym żądaniu.

**Czy mogę wystawić serwer na zewnątrz?**
Nie; nie ma uwierzytelniania.

**Czy serwer obsłuży MiniMax Music 3?**
Nie, użyj wiersza poleceń.

**Jak zwolnić pamięć?**
Ustaw `--idle-unload-ms` albo zatrzymaj serwer.

**Czy serwer pobiera modele?**
Nie; menedżer modeli nie jest wkompilowany.

## Słownik pojęć

- **Interfejs WWW:** strona do prób, włączana opcją `--ui`.
- **Plik konfiguracji:** JSON z adresem, backendem i listą modeli.
- **Leniwe ładowanie:** model ładuje się przy pierwszym żądaniu.
- **Wyładowanie bezczynnych modeli:** zwolnienie pamięci po czasie bez żądań.
- **Tunel SSH:** bezpieczne przekierowanie portu z komputera użytkownika.

## Granice zastosowania

Serwer jest narzędziem do prób i do usług lokalnych na adresie 127.0.0.1. Nie jest gotową usługą produkcyjną: brak uwierzytelniania i zarządzania modelami wymaga
osłony po stronie wdrożenia. Gdy zlecenie dotyczy usługi dostępnej dla klientów, zgłoś to właścicielowi jako osobne zadanie architektury.

## Kolejność działań przy zleceniu

1. Ustal cel: test środowiska, podgląd interfejsu albo usługa z modelem.
2. Ustal, czy potrzebne wagi są na dysku; jeśli nie, zgłoś to zamawiającemu.
3. Sprawdź, czy zadanie nie jest jednorazowe; wtedy prostszy jest wiersz poleceń.
4. Sprawdź wolną pamięć i obciążenie serwera.
5. Wybierz wolny port powyżej 20000 i adres lokalny.
6. Uruchom serwer w tle, z dziennikiem w `$TMPDIR`.
7. Sprawdź `/health`, `/v1/models` i `/`.
8. Wykonaj zadanie albo przekaż adres zamawiającemu.
9. Zatrzymaj serwer, jeśli nie ma działać stale.
10. Opisz w raporcie parametry, wynik kontroli i stan końcowy.

## Odczyt odpowiedzi punktów kontrolnych

| Pole odpowiedzi `/health` | Znaczenie |
|---|---|
| `status` | `ok`, gdy serwer przyjmuje żądania |
| `backend` | `cpu` na tym serwerze |
| `models` | liczba modeli załadowanych w tej chwili |
| `ui` | `true`, gdy uruchomiono z `--ui` |
| `ui_management` | `false`, bo zarządzanie modelami nie jest wkompilowane |

Odpowiedź `/v1/models` ma postać listy: `{"object":"list","data":[]}`, a w polu `data` pojawiają się załadowane modele. Odpowiedź na stronie głównej `/` z kodem
200 potwierdza, że interfejs jest włączony. Brak odpowiedzi w ciągu kilkunastu sekund po starcie oznacza, że serwer się nie uruchomił; przyczynę podaje dziennik.

## Różnice między serwerem a wierszem poleceń

| Cecha | `audiocpp-audiocpp_server` | `audiocpp-audiocpp_cli` |
|---|---|---|
| ładowanie modelu | raz, model zostaje w pamięci | przy każdym uruchomieniu |
| interfejs | HTTP i strona WWW | argumenty wiersza poleceń |
| pakiet MiniMax Music 3 | nie działa | działa |
| opis pakietu `--inspect` | nie dotyczy | tak |
| zasoby po zadaniu | zajęte, dopóki serwer działa | zwolnione |
| ryzyko bezpieczeństwa | port sieciowy bez uwierzytelniania | brak |
| zastosowanie | wiele zadań pod rząd, aplikacje | zadania jednorazowe |

Serwer opłaca się, gdy zadań jest wiele i dotyczą tego samego modelu, bo oszczędza czas ładowania wag. Przy pojedynczym zadaniu koszt pamięci zajętej w tle i ryzyko
pozostawionego procesu przeważają.

## Wskazówki do pliku konfiguracji

1. Każdy model ma unikalne `id`, którym posługuje się klient.
2. `path` wskazuje katalog pakietu z jednym plikiem GGUF; katalog z wieloma plikami wag powoduje błąd startu.
3. `lazy_load: true` skraca start i zmniejsza zajętość pamięci, ale pierwsze żądanie jest wolniejsze.
4. `threads` ustaw według wolnych rdzeni; przy obciążonym serwerze 8.
5. Konfigurację trzymaj w katalogu projektu i nie wpisuj do niej sekretów.
6. Przed pierwszym użyciem sprawdź licencję modelu.

## Plan awaryjny

| Sytuacja | Działanie |
|---|---|
| serwer nie startuje | odczytaj dziennik, zweryfikuj tryb uruchomienia i port |
| serwer nie odpowiada na `/health` | sprawdź, czy proces żyje (`ps -p PID`) i czy port nie jest zajęty |
| serwer zajmuje zbyt dużo pamięci | zatrzymaj go i uruchom z `--max-loaded-models 1` oraz `--idle-unload-ms` |
| zamawiający prosi o dostęp z zewnątrz | nie zmieniaj adresu; zaproponuj tunel SSH |
| model nie ładuje się z pliku konfiguracji | sprawdź katalog pakietu: jeden plik GGUF, poprawna rodzina |
| zadanie wymaga MiniMax Music 3 | przejdź na wiersz poleceń |

## Dane i prywatność

- Interfejs przyjmuje od użytkownika pliki i teksty; serwer przetwarza je lokalnie i nie wysyła na zewnątrz.
- Dziennik serwera może zawierać treść żądań; po pracy usuń go z `$TMPDIR`.
- Nie uruchamiaj serwera na adresie dostępnym dla sieci, bo nie ma uwierzytelniania.
- Nie przekazuj przez interfejs poufnych nagrań bez potrzeby; dane zostają w pamięci procesu do jego zatrzymania.

## Zasady oddawania wyniku

1. Podaj polecenie, adres i port, a przy konfiguracji ścieżkę pliku.
2. Podaj odpowiedź `/health` i listę modeli.
3. Zaznacz, że serwer jest zatrzymany albo że ma działać stale z wyraźnym powodem.
4. Wskaż ograniczenia: brak uwierzytelniania, brak zarządzania modelami, brak pakietu MiniMax Music 3.
5. Wskaż licencję wag załadowanych modeli.

## Granice odpowiedzialności wykonawcy

- Wykonawca uruchamia i zatrzymuje serwer próbny oraz raportuje jego stan.
- Wykonawca nie wystawia serwera na zewnątrz i nie zmienia ustawień sieci.
- Wykonawca nie zatrzymuje cudzych procesów bez polecenia właściciela.
- Wykonawca zgłasza właścicielowi, że usługa stała wymaga osobnej decyzji o zabezpieczeniach.

## Pytania do zamawiającego przed uruchomieniem usługi

1. Jaką rodzinę modelu i jakie zadanie ma obsługiwać serwer?
2. Czy wagi modelu są już na serwerze, a jeśli nie, skąd je dostarczyć?
3. Kto będzie wywoływał serwer: aplikacja na tym samym serwerze czy człowiek w przeglądarce?
4. Jak długo ma działać: na czas testu czy stale?
5. Jakie są oczekiwania co do czasu odpowiedzi na CPU?
6. Czy treść żądań jest poufna i czy wolno zapisywać dziennik?

Odpowiedzi decydują, czy serwer w ogóle jest właściwym narzędziem. Gdy zadanie jest jednorazowe, a treści poufne, wybierz wiersz poleceń i zadbaj o usunięcie
plików tymczasowych.

## Znaczenie kodów odpowiedzi HTTP

| Kod | Znaczenie dla tego serwera | Działanie |
|---|---|---|
| 200 | żądanie obsłużone, interfejs dostępny | brak |
| 404 | nieistniejąca ścieżka, na przykład zarządzanie modelami | sprawdź listę punktów serwera |
| 503 | model zajęty dłużej niż limit oczekiwania | zwiększ `--busy-timeout-ms` albo ogranicz równoległość |
| brak połączenia | serwer nie działa lub zły port | sprawdź proces, port i dziennik |

## Zasoby serwera a usługa

| Zasób | Jak sprawdzić | Uwaga |
|---|---|---|
| pamięć | `free -g` | modele zostają w pamięci między żądaniami |
| procesor | `uptime`, `ps -eo pid,ni,pcpu,rss,etime,cmd --sort=-pcpu` | obliczenia na CPU zajmują wątki z `threads` |
| port | `ss -ltn` | kolizja kończy się błędem startu |
| miejsce tymczasowe | `df -h $TMPDIR` | interfejs zapisuje przesłane pliki tymczasowo |

Serwer jest współdzielony z innymi usługami, więc nie zajmuj wszystkich wątków. Dla serwera próbnego wystarczą ustawienia domyślne, a dla usługi stałej dobierz
`threads` do wolnych rdzeni.

## Przykładowy przebieg zlecenia: sprawdzenie środowiska

1. Zlecenie: "sprawdź, czy serwer audio.cpp uruchamia się na naszym serwerze".
2. Wybór portu próbnego powyżej 20000 i sprawdzenie, że jest wolny.
3. Uruchomienie `scripts/serwer-probny.sh` z tym portem.
4. Odczyt wierszy `health=` i `interfejs=`.
5. Raport: backend cpu, status ok, liczba modeli 0 (tryb interfejsu), interfejs 200, serwer zatrzymany.

## Co zgłosić poza zakresem zlecenia

- Brak wag rodzin z jednym plikiem GGUF na serwerze, więc usługa dźwiękowa na audio.cpp nie ma jeszcze czego obsługiwać.
- Brak uwierzytelniania w serwerze, który wymagałby osłony przy każdym wdrożeniu poza adresem lokalnym.
- Brak zarządzania modelami w tej kompilacji.

## Dobre praktyki przy usłudze działającej dłużej

1. Zapisz polecenie uruchomienia i konfigurację w katalogu projektu, aby można było odtworzyć usługę.
2. Ustaw `--idle-unload-ms`, żeby bezczynny model nie blokował pamięci.
3. Ustaw `--min-free-memory-mb`, żeby serwer nie ładował modelu przy braku pamięci.
4. Ogranicz `--max-loaded-models` do liczby faktycznie potrzebnej.
5. Dziennik kieruj do pliku i regularnie go czyść.
6. Zgłoś właścicielowi, że stała usługa wymaga osobnej jednostki zarządzającej procesem.
7. Po każdej zmianie konfiguracji powtórz kontrolę stanu.

## Pliki paczki

- `references/konfiguracja-serwera.md`: sięgnij po nią, gdy uruchamiasz serwer z interfejsem lub plikiem konfiguracji, ustawiasz limity pamięci albo analizujesz błąd startu.
- `references/eksploatacja-i-diagnostyka.md`: sięgnij po nią, gdy sprawdzasz stan serwera, wybierasz port, zatrzymujesz serwer albo diagnozujesz błędy.
- `scripts/serwer-probny.sh`: uruchom go, żeby wystartować serwer próbny na adresie lokalnym, odczytać stan i zatrzymać serwer.

## Licencja programu

audio.cpp jest wydawany na licencji projektu (plik `src/LICENSE`, zgodna z MIT). Każdy model ma własną licencję w `src/docs/model_licenses.md`; sprawdź ją przed użyciem
komercyjnym.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `audiocpp-audiocpp-server` · danaco-id-0486 · plik `SKILL.md`
