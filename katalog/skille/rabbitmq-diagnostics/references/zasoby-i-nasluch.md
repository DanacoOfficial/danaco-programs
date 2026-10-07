---
skill: rabbitmq-diagnostics
danaco-id: danaco-id-0323
program: rabbitmq-diagnostics
plik: references/zasoby-i-nasluch.md
temat: "Diagnostyka zasobów i nasłuchu węzła RabbitMQ: listeners, alarms, memory_breakdown, status, environment, interpretacja i granice"
---

# Zasoby i nasłuch węzła RabbitMQ

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy sprawdzasz, na jakich portach nasłuchuje węzeł, czy są alarmy pamięci lub dysku, na co
zużywana jest pamięć brokera albo gdy zbierasz stan węzła do raportu.

## Spis treści

1. Nasłuch
2. Alarmy
3. Pamięć
4. Status węzła
5. Wyjście maszynowe
6. Pamięć procesu po starcie
7. Zbieranie stanu do raportu
8. Typowe błędy

## 1. Nasłuch

```
rabbitmq-diagnostics -q listeners
```

Przykładowy wynik dla węzła z panelem (zmierzony):

```
Interface: 127.0.0.1, port: 25675, protocol: http, purpose: HTTP API
Interface: 127.0.0.1, port: 25674, protocol: clustering, purpose: inter-node and CLI tool communication
Interface: 127.0.0.1, port: 25673, protocol: amqp, purpose: AMQP 0-9-1 and AMQP 1.0
```

Każdy wiersz ma interfejs, port, protokół i przeznaczenie. Wszystkie interfejsy powinny mieć `127.0.0.1`;
wiersz z `[::]` albo `0.0.0.0` oznacza nasłuch na wszystkich adresach i wymaga poprawy konfiguracji.

## 2. Alarmy

`rabbitmq-diagnostics alarms` wypisuje aktywne alarmy (pamięci lub miejsca na dysku). `check_alarms` kończy się
kodem różnym od zera, gdy alarm jest aktywny. Alarmy blokują wydawców, więc ich obecność oznacza problem
wymagający zwolnienia zasobów. Polecenia `check_local_alarms` nie używaj: alarmy lokalne usunięto, służą
`alarms` i `check_alarms`.

## 3. Pamięć

```
rabbitmq-diagnostics -q memory_breakdown --unit mb
```

Polecenie pokazuje podział pamięci węzła na kategorie (tablice, kolejki, połączenia, wtyczki i inne). Używaj go,
gdy pamięć brokera rośnie, żeby ustalić, która kategoria odpowiada. Jednostkę wybiera `--unit`.

## 4. Status węzła

`rabbitmq-diagnostics status` zbiera w jednym wyniku wersję RabbitMQ i Erlanga, czas pracy, pamięć, nasłuch,
włączone wtyczki i alarmy. Jest właściwym poleceniem do dołączenia do zgłoszenia lub raportu. Wersja narzędzi:
`rabbitmq-diagnostics version` (4.3.6), działa bez węzła.

## 5. Wyjście maszynowe

W skryptach używaj `-q` (bez komunikatów pomocniczych), kodów wyjścia poleceń `check_*` i prostego parsowania
tekstu (np. `grep -c 'protocol: amqp'` policzy nasłuchy AMQP). Opcji formatera JSON dla `rabbitmq-diagnostics`
nie ma w jego pomocy; obsługują ją inne polecenia RabbitMQ (`rabbitmqctl`, `rabbitmq-queues`).

## 6. Pamięć procesu po starcie

Pomiar na serwerze: węzeł po starcie z panelem zarządzania zajmuje około 200 MB RSS procesu `beam.smp`, z czego około
110 MB jest zarezerwowane, ale nieprzydzielone. Start węzła do gotowości trwa około 1,8–2 s.

## 7. Zbieranie stanu do raportu

1. `version`: wersja narzędzia.
2. `status`: wersje, czas pracy, pamięć, wtyczki.
3. `listeners`: porty i interfejsy.
4. `alarms`: alarmy (powinno być puste).
5. `memory_breakdown --unit mb`: podział pamięci.
6. Zapisz wyniki z nazwą węzła i czasem; nie dołączaj haseł ani zawartości kolejek.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| nasłuch na `[::]` | brak `distribution.listener.interface` | konfiguracja `127.0.0.1` |
| alarm pamięci | zbyt wiele komunikatów lub połączeń | `memory_breakdown`, opróżnienie kolejek, więcej pamięci |
| `check_local_alarms` nic nie robi | polecenie przestarzałe | `check_alarms` |
| wynik pusty | węzeł nie działa | `ping`, `check_running` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rabbitmq-diagnostics` · danaco-id-0323 · plik `references/zasoby-i-nasluch.md`
