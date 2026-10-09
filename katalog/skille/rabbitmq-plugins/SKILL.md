---
name: rabbitmq-plugins
description: "rabbitmq-plugins: włącza, wyłącza i wypisuje wtyczki węzła RabbitMQ 4.3.6 (panel rabbitmq_management, MQTT, STOMP); --offline zmienia plik enabled_plugins bez działającego węzła. Domyślny plik leży w katalogu programu tylko do odczytu, więc ustaw RABBITMQ_ENABLED_PLUGINS_FILE w projekcie. Sięgaj po ten skill przy zleceniach: włącz panel WWW RabbitMQ, obsługa MQTT albo STOMP w brokerze projektu, które wtyczki są włączone, EACCES przy rabbitmq-plugins, Invalid options przy list --offline, panel słucha na wszystkich adresach. Stan węzła i kolejek sprawdza rabbitmq-diagnostics, a wtyczki to wyłącznie konfiguracja brokera."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program rabbitmq-plugins (RabbitMQ): MPL-2.0; Erlang/OTP: Apache-2.0"
compatibility: "danaco-nexus: uruchamianie po nazwie rabbitmq-plugins; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0324
  program: rabbitmq-plugins
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "4.3.6"
---

# rabbitmq-plugins — wtyczki brokera RabbitMQ

Polecenie `rabbitmq-plugins` włącza, wyłącza i wypisuje wtyczki węzła RabbitMQ: panel zarządzania
(`rabbitmq_management`), obsługę MQTT i STOMP. Opcja `--offline` zmienia plik `enabled_plugins` bez działającego
węzła, więc wtyczki włącza się przed startem brokera.

Najważniejsza wiedza: domyślny plik `enabled_plugins` leży w katalogu programu tylko do odczytu, więc ustaw
`RABBITMQ_ENABLED_PLUGINS_FILE` w katalogu projektu (tę samą zmienną musi mieć serwer); `--offline` działa
tylko z `enable`, `disable` i `set`; a panel domyślnie słucha na wszystkich adresach, więc w `rabbitmq.conf`
ustaw `management.tcp.ip = 127.0.0.1` i wolny port.

Ten plik jest rdzeniem paczki: mówi, kiedy użyć `rabbitmq-plugins`, jak go uruchamiać, jakie są pułapki i gdzie
szukać szczegółów. Pliki tematyczne i skrypty są wymienione w sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `rabbitmq-plugins`

- Włączenie panelu WWW RabbitMQ i API HTTP (`rabbitmq_management`).
- Obsługa MQTT albo STOMP w brokerze projektu.
- Sprawdzenie, które wtyczki są włączone (`list`).
- Zmiana zestawu wtyczek przed startem brokera (`--offline`).

## 2. Kiedy inny program zamiast `rabbitmq-plugins`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Stan węzła, alarmy, nasłuch | `rabbitmq-diagnostics` | wtyczki to tylko konfiguracja |
| Użytkownicy, vhosty, kolejki, polityki | `rabbitmqctl` | zmiany stanu brokera |
| Kolejki kworum | `rabbitmq-queues` | operacje na kolejkach replikowanych |
| Start i zatrzymanie brokera | `rabbitmq-server`, `rabbitmqctl shutdown` | cykl życia |
| Porty i adresy nasłuchu | plik `rabbitmq.conf` | konfiguracja, nie wtyczki |

Wybierz `rabbitmq-plugins`, gdy zmienia się zestaw funkcji brokera.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `rabbitmq-plugins`, plik `/danaco-nexus/danaco-programs/bin/rabbitmq-plugins` |
| Wersja | RabbitMQ 4.3.6 (`rabbitmq-plugins version`) |
| Dział | devops |
| Wywołanie | `RABBITMQ_ENABLED_PLUGINS_FILE=$PWD/rabbit/enabled_plugins rabbitmq-plugins --offline enable rabbitmq_management` |
| Sprawdzenie działania | `rabbitmq-plugins version` |
| Powiązane | `rabbitmq-server`, `rabbitmqctl`, `rabbitmq-diagnostics` |
| Serwer | tylko danaco-nexus |

Pliki wtyczek i konfiguracji trzymaj w katalogu projektu albo w `$TMPDIR`. Katalog domowy konta jest zamknięty
do zapisu, a `/danaco-nexus/danaco-programs` (w tym domyślny plik wtyczek) służy tylko do odczytu.

## 4. Szybki start

```bash
bash $SKILL_DIR/scripts/wlacz-wtyczki.sh rabbit/enabled_plugins rabbitmq_management
bash $SKILL_DIR/scripts/lista-wlaczonych.sh rabbit/enabled_plugins
```

Pierwsze polecenie włącza panel offline w pliku projektu i wypisuje jego zawartość. Drugie wypisuje nazwy
włączonych wtyczek po jednej w wierszu (dwie dodatkowe wtyczki to zależności panelu).

## 5. Podpolecenia i opcje

| Podpolecenie | Działanie | `--offline` |
|---|---|---|
| `list` | wypisuje wtyczki; `list -E` tylko włączone | nie |
| `enable NAZWA...` | włącza wtyczki z zależnościami | tak |
| `disable NAZWA...` | wyłącza wtyczki | tak |
| `set NAZWA...` | ustawia dokładnie podany zestaw | tak |
| `is_enabled NAZWA` | kod 0, gdy włączona | nie |
| `directories` | katalogi wtyczek | nie |

| Opcja | Znaczenie |
|---|---|
| `--offline` | zmiana pliku bez węzła (tylko `enable`, `disable`, `set`) |
| `-n WĘZEŁ` | węzeł docelowy, np. `projekt@localhost` |
| `-t SEKUNDY` | limit czasu |
| `-q` | bez komunikatów pomocniczych |

Szczegóły poleceń, wtyczki protokołów i ograniczenia: `references/polecenia-i-ograniczenia.md`.

## 6. Cztery pułapki

1. **Bez `RABBITMQ_ENABLED_PLUGINS_FILE` pojawia się `EACCES`.** `--offline enable` próbuje pisać do katalogu
   programu tylko do odczytu. Ustaw plik w projekcie.
2. **`--offline` tylko z `enable`, `disable`, `set`.** `list --offline` kończy się `Invalid options for this
   command`. Listę z pliku wypisze `lista-wlaczonych.sh`.
3. **Panel słucha na wszystkich adresach** na porcie 15672. W `rabbitmq.conf` ustaw `management.tcp.ip =
   127.0.0.1` i wolny `management.tcp.port`.
4. **Domyślny węzeł `rabbit@danaco-nexus` nie istnieje.** Przy działającym brokerze podawaj `-n projekt@localhost`
   (to samo co `RABBITMQ_NODENAME` serwera).

Plik wtyczek i tryb offline: `references/plik-enabled-plugins.md`. Panel: `references/panel-zarzadzania.md`.

## 7. Skrypty paczki

| Skrypt | Argumenty | Działanie |
|---|---|---|
| `scripts/wlacz-wtyczki.sh` | `PLIK WTYCZKA...` | `--offline enable` z plikiem projektu; odmawia pliku w `/danaco-nexus/danaco-programs`; wypisuje zawartość pliku |
| `scripts/lista-wlaczonych.sh` | `PLIK` | nazwy wtyczek z pliku, po jednej w wierszu |
| `scripts/wezel-projektu.sh` | `uruchom KATALOG PORT [NAZWA] [z-panelem]`, `zatrzymaj KATALOG` | izolowany węzeł prób na `127.0.0.1`, port panelu to PORT+2 |

## 8. Przepisy

Przepisy bez węzła działają od razu, a przepisy z węzłem uruchamiają własny, izolowany węzeł i zatrzymują go na
końcu (start około 2 s). Wszystkie działają w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki.

### Przepis 1: wersja narzędzia

```bash przepis
rabbitmq-plugins version
# oczekiwane: 4.3.6
```

### Przepis 2: włączenie panelu bez węzła

Zmiana trafia do pliku projektu. Panel dodaje dwie wtyczki zależne, razem trzy.

```bash przepis
mkdir -p rabbit
RABBITMQ_ENABLED_PLUGINS_FILE=$PWD/rabbit/enabled_plugins rabbitmq-plugins --offline enable rabbitmq_management
grep -q rabbitmq_management rabbit/enabled_plugins && echo plik-zawiera-panel
# oczekiwane: Set 3 plugins
# oczekiwane: plik-zawiera-panel
# limit: 300
```

### Przepis 3: skrypt włączający i lista z pliku

```bash przepis
S=$SKILL_DIR/scripts
bash $S/wlacz-wtyczki.sh rabbit/enabled_plugins rabbitmq_management
bash $S/lista-wlaczonych.sh rabbit/enabled_plugins
# oczekiwane: zawartość:
# oczekiwane: rabbitmq_management
# oczekiwane: rabbitmq_management_agent
# oczekiwane: rabbitmq_web_dispatch
# limit: 300
```

### Przepis 4: wyłączenie panelu bez węzła

```bash przepis
S=$SKILL_DIR/scripts
bash $S/wlacz-wtyczki.sh rabbit/enabled_plugins rabbitmq_management > /dev/null
RABBITMQ_ENABLED_PLUGINS_FILE=$PWD/rabbit/enabled_plugins rabbitmq-plugins --offline disable rabbitmq_management
grep -q rabbitmq_management rabbit/enabled_plugins || echo panel-wylaczony
# oczekiwane: panel-wylaczony
# limit: 300
```

### Przepis 5: list nie działa z --offline

```bash przepis
mkdir -p rabbit
RABBITMQ_ENABLED_PLUGINS_FILE=$PWD/rabbit/enabled_plugins rabbitmq-plugins list --offline 2>&1 || echo "kod-niezerowy"
# oczekiwane: Invalid options
# oczekiwane: kod-niezerowy
# limit: 300
```

### Przepis 6: skrypt odmawia pliku w katalogu programów

```bash przepis
bash $SKILL_DIR/scripts/wlacz-wtyczki.sh /danaco-nexus/danaco-programs/rabbit/enabled_plugins rabbitmq_management || echo "kod-$?"
# oczekiwane: plik nie może leżeć w /danaco-nexus/danaco-programs
# oczekiwane: kod-1
```

### Przepis 7: wtyczki działającego węzła

Węzeł startuje z panelem; `list -E` pokazuje panel jako włączony i działający.

```bash przepis
S=$SKILL_DIR/scripts
bash $S/wezel-projektu.sh uruchom wezel 27673 wtyczki z-panelem > /dev/null
. wezel/rabbit.env
rabbitmq-plugins -q list -E
rabbitmq-plugins -q is_enabled rabbitmq_management && echo panel-wlaczony
bash $S/wezel-projektu.sh zatrzymaj wezel
# oczekiwane: [E*] rabbitmq_management
# oczekiwane: panel-wlaczony
# limit: 300
```

### Przepis 8: panel odpowiada na 127.0.0.1

API zwraca wersję brokera. Użytkownik `guest` działa tylko lokalnie.

```bash przepis
S=$SKILL_DIR/scripts
bash $S/wezel-projektu.sh uruchom wezel 27673 wtyczki z-panelem > /dev/null
. wezel/rabbit.env
curl -s -u guest:guest http://127.0.0.1:27675/api/overview | python3 -c "import json,sys; print('wersja:', json.load(sys.stdin)['rabbitmq_version'])"
bash $S/wezel-projektu.sh zatrzymaj wezel
# oczekiwane: wersja: 4.3.6
# limit: 300
```

### Przepis 9: panel nasłuchuje tylko lokalnie

```bash przepis
S=$SKILL_DIR/scripts
bash $S/wezel-projektu.sh uruchom wezel 27673 wtyczki z-panelem > /dev/null
. wezel/rabbit.env
rabbitmq-diagnostics -q listeners | grep 'protocol: http'
bash $S/wezel-projektu.sh zatrzymaj wezel
# oczekiwane: Interface: 127.0.0.1, port: 27675, protocol: http
# limit: 300
```

### Przepis 10: włączenie bez pliku projektu

```bash przepis-bez-uruchomienia
# powód: bez RABBITMQ_ENABLED_PLUGINS_FILE polecenie próbuje pisać do katalogu programu (tylko odczyt)
rabbitmq-plugins --offline enable rabbitmq_management
```

### Przepis 11: wtyczka protokołu w działającym węźle

```bash przepis-bez-uruchomienia
# powód: otwiera dodatkowy nasłuch; adres i port ustaw najpierw w rabbitmq.conf
rabbitmq-plugins -n projekt@localhost enable rabbitmq_stomp
```

## 9. Wzorce użycia

| Chcę | Zapis |
|---|---|
| włączyć panel przed startem | `bash $SKILL_DIR/scripts/wlacz-wtyczki.sh PLIK rabbitmq_management` |
| wyłączyć wtyczkę przed startem | `RABBITMQ_ENABLED_PLUGINS_FILE=PLIK rabbitmq-plugins --offline disable NAZWA` |
| ustawić dokładny zestaw | `... --offline set NAZWA1 NAZWA2` |
| listę z pliku | `bash $SKILL_DIR/scripts/lista-wlaczonych.sh PLIK` |
| włączone wtyczki węzła | `rabbitmq-plugins -n projekt@localhost list -E` |
| czy wtyczka włączona | `rabbitmq-plugins is_enabled rabbitmq_management` |
| izolowany węzeł z panelem | `bash $SKILL_DIR/scripts/wezel-projektu.sh uruchom KATALOG PORT NAZWA z-panelem` |

## 10. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `EACCES` przy `--offline enable` | domyślny plik tylko do odczytu | `RABBITMQ_ENABLED_PLUGINS_FILE` |
| `Invalid options for this command` | `--offline` z `list` | `lista-wlaczonych.sh` |
| Panel nie działa po starcie | serwer bez tej samej zmiennej pliku | ta sama zmienna u serwera |
| Panel na wszystkich adresach | brak `management.tcp.ip` | `127.0.0.1` w `rabbitmq.conf` |
| Port 15672 zajęty | domyślny port w użyciu | własny `management.tcp.port` |
| `Target node is not running` | zła nazwa węzła | `-n projekt@localhost` |
| Zmiana offline nie działa | broker nie został zrestartowany | zatrzymaj i uruchom węzeł |
| Wtyczka protokołu na wszystkich adresach | domyślny nasłuch | adres w `rabbitmq.conf` |
| `401` z API | złe dane logowania | `guest` lokalnie albo użytkownik z `management` |
| Hasło w historii poleceń | hasło w wierszu | `--netrc-file` |

## 11. Weryfikacja wyniku

1. Plik `enabled_plugins` leży w katalogu projektu i zawiera oczekiwane wtyczki (`lista-wlaczonych.sh`).
2. Serwer został uruchomiony z tą samą zmienną pliku wtyczek.
3. Na działającym węźle `list -E` pokazuje `[E*]` przy wtyczce.
4. `rabbitmq-diagnostics -q listeners` pokazuje nasłuch panelu tylko na `127.0.0.1` i właściwy port.
5. API HTTP zwraca wersję brokera.
6. Węzeł prób zatrzymano, porty są wolne, nic nie zapisano w `~` ani w `/danaco-nexus/danaco-programs`.

## 12. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Włącz panel RabbitMQ projektu” | `wlacz-wtyczki.sh`, adres i port w `rabbitmq.conf`, start z tą samą zmienną |
| „Włącz MQTT” | ustaw nasłuch w `rabbitmq.conf`, włącz wtyczkę, sprawdź `listeners` |
| „Jakie wtyczki są włączone?” | `list -E` na węźle albo `lista-wlaczonych.sh` na pliku |
| „`EACCES` przy włączaniu” | `RABBITMQ_ENABLED_PLUGINS_FILE` w projekcie |
| „Panel jest dostępny z sieci” | `management.tcp.ip = 127.0.0.1` i restart |
| „Wyłącz panel” | `--offline disable rabbitmq_management`, restart |

## 13. Raport z użycia

Raport dla właściciela zawiera: plik `enabled_plugins` i jego zawartość, włączone i wyłączone wtyczki, porty i adresy
nasłuchu nowych wtyczek, wynik `list -E` albo `lista-wlaczonych.sh`, informację o restarcie brokera i zastrzeżenia
(wtyczki protokołów, dostęp do panelu).

## 14. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| wtyczka | moduł dodający funkcję brokerowi (panel, MQTT, STOMP) |
| `enabled_plugins` | plik z listą wtyczek uruchamianych przy starcie |
| `--offline` | zmiana pliku bez działającego węzła |
| zależność wtyczki | wtyczka wymagana przez inną, włączana razem z nią |
| `[E*]` | wtyczka włączona jawnie i działająca |
| panel zarządzania | WWW i API HTTP brokera (`rabbitmq_management`) |

## 15. Czego nie robić

- Nie pisz do domyślnego pliku wtyczek w katalogu programu.
- Nie zostawiaj panelu na wszystkich adresach.
- Nie włączaj wtyczek protokołów bez zlecenia i bez ustawienia adresu.
- Nie zmieniaj wtyczek węzłów, których nie uruchomiłeś.
- Nie podawaj haseł w wierszu poleceń.
- Nie zapisuj w `~` ani w `/danaco-nexus/danaco-programs`.
- Nie zakładaj, że `--offline` zadziała z `list`; użyj skryptu do odczytu pliku.
- Nie uruchamiaj serwera bez zmiennej pliku wtyczek, jeśli włączałeś wtyczki w pliku projektu.
- Nie uznawaj wtyczki za aktywną po zmianie offline, dopóki broker nie został zrestartowany.
- Nie włączaj wtyczek „na zapas”; każda wtyczka to dodatkowy nasłuch lub zużycie zasobów.
- Nie kopiuj `rabbit.env` ani `enabled_plugins` z innego projektu bez sprawdzenia ścieżek.
- Nie zostawiaj węzła prób uruchomionego po zakończeniu zadania.

## 16. Lista kontrolna przed oddaniem wyniku

1. Plik wtyczek w katalogu projektu, ta sama zmienna u serwera.
2. Nasłuch panelu i wtyczek tylko na `127.0.0.1`, własne porty.
3. Wynik sprawdzony na węźle (`list -E`, API).
4. Węzeł prób zatrzymany, porty wolne.
5. Zmiany opisane w raporcie.

## 17. Konfiguracja nasłuchu w rabbitmq.conf

Plik `rabbitmq.conf` ustawia adresy i porty, które muszą być zgodne z włączonymi wtyczkami. Przykład z węzła prób
(porty wynikają z `wezel-projektu.sh`: AMQP 27673, dystrybucja 27674, panel 27675):

```
listeners.tcp.default = 127.0.0.1:27673
management.tcp.port = 27675
management.tcp.ip = 127.0.0.1
distribution.listener.interface = 127.0.0.1
```

Zasady: każdy nasłuch na `127.0.0.1`, własne porty projektu, `distribution.listener.interface` ustawione, bo
inaczej port dystrybucji Erlanga nasłuchuje na `[::]`. Zmiany konfiguracji wymagają restartu brokera.

## 18. Scenariusze krok po kroku

### 18.1. Panel dla projektu

1. `mkdir -p rabbit` i ustalenie portów (AMQP, panel).
2. `bash $SKILL_DIR/scripts/wlacz-wtyczki.sh rabbit/enabled_plugins rabbitmq_management`.
3. W `rabbit/rabbitmq.conf` ustaw nasłuch panelu na `127.0.0.1` i własny port.
4. Uruchom serwer z `RABBITMQ_ENABLED_PLUGINS_FILE=$PWD/rabbit/enabled_plugins` (ta sama zmienna).
5. Sprawdź `rabbitmq-diagnostics -q listeners` i `curl -s -u guest:guest http://127.0.0.1:PORT/api/overview`.
6. Zapisz porty i adres w raporcie; człowiek wchodzi do panelu przez tunel SSH.

### 18.2. Diagnoza „panel nie działa”

1. `rabbitmq-plugins -n projekt@localhost list -E`: czy wtyczka jest włączona i działa (`[E*]`).
2. Jeśli nie ma jej w wyniku, sprawdź plik wtyczek serwera: czy serwer miał `RABBITMQ_ENABLED_PLUGINS_FILE`.
3. `rabbitmq-diagnostics -q listeners`: czy jest wiersz z protokołem `http` i właściwym portem.
4. Jeśli port jest zajęty, ustaw inny `management.tcp.port` i zrestartuj.

### 18.3. Zmiana zestawu wtyczek

1. Zatrzymaj węzeł (własny): `wezel-projektu.sh zatrzymaj KATALOG`.
2. Zmień plik: `--offline enable`, `disable` albo `set`.
3. Uruchom węzeł ponownie z tą samą zmienną.
4. Sprawdź `list -E` i nasłuchy.

### 18.4. Wyłączenie niepotrzebnej wtyczki

1. `RABBITMQ_ENABLED_PLUGINS_FILE=PLIK rabbitmq-plugins --offline disable NAZWA`.
2. `lista-wlaczonych.sh PLIK`: wtyczka zniknęła z listy.
3. Zrestartuj węzeł, żeby zmiana zaczęła działać.

## 19. Pytania i odpowiedzi

**Czy `rabbitmq-plugins` wymaga działającego węzła?** Nie dla `enable`, `disable` i `set` z `--offline`; dla
`list` i `is_enabled` tak.

**Dlaczego `list --offline` nie działa?** `--offline` obowiązuje tylko dla `enable`, `disable`, `set`. Listę z pliku
daje `lista-wlaczonych.sh`.

**Dlaczego włączenie panelu dodaje trzy wtyczki?** Panel wymaga `rabbitmq_management_agent` i
`rabbitmq_web_dispatch`.

**Czy zmiana offline działa od razu?** Nie, po (ponownym) starcie brokera.

**Czy mogę włączyć panel w węźle innego projektu?** Nie bez zlecenia; wtyczki to konfiguracja cudzego brokera.

**Jak wejść do panelu przez przeglądarkę?** Przez tunel SSH na `127.0.0.1:PORT_PANELU`; wystawienie panelu do sieci
wymaga serwera WWW z uwierzytelnianiem i zgody właściciela.

**Czy `guest` nadaje się dla aplikacji?** Nie. Działa tylko lokalnie; dla aplikacji załóż własnego użytkownika.

**Gdzie zapisuje wtyczki `rabbitmq-plugins`?** W pliku wskazanym zmienną `RABBITMQ_ENABLED_PLUGINS_FILE`; bez niej
w domyślnym pliku w katalogu programu, który jest tylko do odczytu.

**Czy trzeba restartować węzeł po `enable` na działającym węźle?** Nie, wtyczka uruchamia się od razu; po zmianie
offline restart jest konieczny.

**Czy można mieć panel na innym porcie niż 15672?** Tak, `management.tcp.port` w `rabbitmq.conf`; dla projektu
zawsze własny, wolny port.

**Jak sprawdzić, że panel nie jest dostępny z sieci?** `rabbitmq-diagnostics -q listeners`: wiersz `http` ma
interfejs `127.0.0.1`, a nie `[::]` ani `0.0.0.0`.

**Czy wtyczki mają własne licencje?** Wtyczki dostarczane z brokerem podlegają licencji RabbitMQ (MPL 2.0); wtyczki
zewnętrzne sprawdź osobno.

## 20. Kolejność działań przy każdym zleceniu

1. Ustal węzeł projektu, jego nazwę i katalog.
2. Ustal plik `enabled_plugins` w katalogu projektu i zmienną `RABBITMQ_ENABLED_PLUGINS_FILE`.
3. Zmień zestaw wtyczek (`--offline`, gdy węzeł nie działa).
4. Ustaw nasłuchy nowych wtyczek na `127.0.0.1` w `rabbitmq.conf`.
5. Uruchom lub zrestartuj węzeł z tymi samymi zmiennymi.
6. Sprawdź `list -E`, nasłuchy i API.
7. Opisz zmiany w raporcie.

## 21. Dane i miejsca zapisu

| Rzecz | Gdzie |
|---|---|
| plik `enabled_plugins` | katalog projektu, np. `rabbit/enabled_plugins` |
| `rabbitmq.conf`, dane i logi węzła | katalog projektu (`KATALOG/baza`) |
| wyniki i raporty | katalog projektu |
| katalog domowy konta `~` | zamknięty do zapisu |
| `/danaco-nexus/danaco-programs` | tylko odczyt (także domyślny plik wtyczek) |

## 22. Ryzyka

- Wtyczka z nasłuchem na wszystkich adresach wystawia broker w sieci serwera.
- Włączenie wtyczki protokołu zwiększa powierzchnię ataku i zużycie zasobów.
- Zmiana wtyczek przy działającym węźle zmienia pracę brokera natychmiast.
- Domyślny użytkownik `guest` ma pełne uprawnienia lokalnie; nie używaj go w aplikacjach.
- Plik wtyczek w katalogu programu jest niedostępny do zapisu; próba obejścia (zapis do katalogu programu) jest
  zabroniona.

## 23. Powiązane polecenia

| Polecenie | Po co w kontekście wtyczek |
|---|---|
| `rabbitmq-server` | start brokera z plikiem wtyczek |
| `rabbitmqctl` | użytkownicy dla panelu, zatrzymanie węzła |
| `rabbitmq-diagnostics` | nasłuchy i stan po włączeniu wtyczki |
| `rabbitmq-queues` | kolejki kworum zarządzane także przez panel |
| `curl` | odpytywanie API HTTP panelu |

## 24. Licencja programu

- RabbitMQ (w tym `rabbitmq-plugins`): Mozilla Public License 2.0; Erlang/OTP: Apache 2.0.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 25. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/plik-enabled-plugins.md](references/plik-enabled-plugins.md) | gdy włączasz wtyczki przed startem, widzisz `EACCES` albo potrzebujesz listy z pliku |
| [references/panel-zarzadzania.md](references/panel-zarzadzania.md) | gdy włączasz panel, ustawiasz jego adres i port albo używasz API HTTP |
| [references/polecenia-i-ograniczenia.md](references/polecenia-i-ograniczenia.md) | gdy wybierasz podpolecenie, włączasz MQTT lub STOMP albo sprawdzasz granice narzędzia |
| [scripts/wlacz-wtyczki.sh](scripts/wlacz-wtyczki.sh) | gdy włączasz wtyczki w pliku projektu bez węzła |
| [scripts/lista-wlaczonych.sh](scripts/lista-wlaczonych.sh) | gdy chcesz listę wtyczek z pliku bez węzła |
| [scripts/wezel-projektu.sh](scripts/wezel-projektu.sh) | gdy uruchamiasz lub zatrzymujesz izolowany węzeł prób |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rabbitmq-plugins` · danaco-id-0324 · plik `SKILL.md`
