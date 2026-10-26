---
skill: rabbitmq-plugins
danaco-id: danaco-id-0324
program: rabbitmq-plugins
plik: references/panel-zarzadzania.md
temat: "Panel rabbitmq_management: włączenie, nasłuch tylko na 127.0.0.1, port, API HTTP, użytkownik guest, sprawdzanie przez list -E"
---

# Panel zarządzania rabbitmq_management

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy włączasz panel WWW i API HTTP brokera, ustawiasz jego adres i port, sprawdzasz, że
nasłuchuje tylko lokalnie, albo diagnozujesz brak odpowiedzi panelu.

## Spis treści

1. Co daje wtyczka
2. Nasłuch panelu
3. Włączenie krok po kroku
4. Sprawdzenie włączenia
5. API HTTP
6. Dostęp użytkownika
7. Zatrzymanie i porządek
8. Typowe błędy

## 1. Co daje wtyczka

`rabbitmq_management` udostępnia panel WWW i API HTTP do zarządzania brokerem: kolejki, wymiany, użytkownicy,
vhosty, statystyki. API pozwala tworzyć kolejki, publikować i odbierać komunikaty zwykłym `curl`.

## 2. Nasłuch panelu

Domyślnie panel słucha na porcie 15672 na wszystkich adresach. Dla broker projektu ustaw w `rabbitmq.conf`
adres lokalny i własny wolny port:

```
management.tcp.port = 27675
management.tcp.ip = 127.0.0.1
```

Skrypt `wezel-projektu.sh uruchom` zapisuje te dwa wiersze (port panelu to port AMQP + 2). Panel poza
`127.0.0.1` jest dozwolony tylko za serwerem WWW z uwierzytelnianiem i za zgodą właściciela; domyślnie dostęp
człowieka do panelu odbywa się przez tunel SSH.

## 3. Włączenie krok po kroku

1. Utwórz katalog na plik wtyczek: `mkdir -p rabbit`.
2. Włącz wtyczkę offline:
   `RABBITMQ_ENABLED_PLUGINS_FILE=$PWD/rabbit/enabled_plugins rabbitmq-plugins --offline enable rabbitmq_management`.
3. Ustaw port i adres panelu w `rabbitmq.conf`.
4. Uruchom serwer z tą samą zmienną pliku wtyczek.
5. Poczekaj na `check_running` i sprawdź nasłuch (`rabbitmq-diagnostics -q listeners`).

Wszystko to robi `bash $SKILL_DIR/scripts/wezel-projektu.sh uruchom KATALOG PORT NAZWA z-panelem`.

## 4. Sprawdzenie włączenia

Na działającym węźle:

```
rabbitmq-plugins list -E
```

Zmierzony wynik zawiera wiersz `[E*] rabbitmq_management 4.3.6`: znacznik `E` oznacza wtyczkę włączoną jawnie, a
gwiazdka, że działa w węźle. `rabbitmq-plugins is_enabled rabbitmq_management` kończy się kodem 0, gdy wtyczka jest
włączona. W pliku offline wtyczki odczytasz `lista-wlaczonych.sh`.

## 5. API HTTP

Adres bazowy: `http://127.0.0.1:PORT_PANELU/api`. Przykład odczytu wersji:

```
curl -s -u guest:guest http://127.0.0.1:27675/api/overview
```

Odpowiedź JSON zawiera między innymi pole `rabbitmq_version` (`4.3.6`). Hasła do aplikacji podawaj z pliku
(`--netrc-file`), nie w wierszu poleceń zapisywanym w historii. Pełne operacje na kolejkach: skill o
poleceniach administracyjnych brokera (`rabbitmqctl`, `rabbitmq-queues`).

## 6. Dostęp użytkownika

Użytkownik `guest` łączy się tylko z `localhost` i ma pełne uprawnienia, więc nadaje się do prób na
węźle lokalnym, ale nie do aplikacji. Dla aplikacji załóż własnego użytkownika (`rabbitmqctl add_user`),
nadaj uprawnienia do vhosta (`set_permissions`) i znacznik `management` (bez administratora).

## 7. Zatrzymanie i porządek

Panel działa w procesie brokera, więc zatrzymanie węzła (`wezel-projektu.sh zatrzymaj KATALOG`) kończy panel.
Wyłączenie samej wtyczki: `rabbitmq-plugins --offline disable rabbitmq_management` i restart. Pliki
`enabled_plugins` i `rabbitmq.conf` zostają w katalogu projektu.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| panel nie odpowiada | wtyczka niewłączona albo serwer bez zmiennej pliku | włącz i zrestartuj z tą samą zmienną |
| panel słucha na wszystkich adresach | brak `management.tcp.ip` | `management.tcp.ip = 127.0.0.1` |
| port 15672 zajęty | domyślny port w użyciu | własny `management.tcp.port` |
| `401` z API | złe dane logowania albo użytkownik bez znacznika | `guest` lokalnie lub użytkownik z `management` |
| hasło w historii poleceń | hasło w wierszu | `--netrc-file` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rabbitmq-plugins` · danaco-id-0324 · plik `references/panel-zarzadzania.md`
