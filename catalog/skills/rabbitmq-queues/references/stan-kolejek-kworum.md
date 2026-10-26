---
skill: rabbitmq-queues
danaco-id: danaco-id-0325
program: rabbitmq-queues
plik: references/stan-kolejek-kworum.md
temat: "Odczyt stanu kolejek kworum: quorum_status, pola Raft, JSON, peek, kolejka na jednym węźle, opóźnienie statystyk"
---

# Stan kolejek kworum

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy sprawdzasz stan replik kolejki kworum, czytasz tabelę `quorum_status`, chcesz podejrzeć
komunikat w kolejce (`peek`) albo zastanawiasz się, dlaczego liczba komunikatów w innych poleceniach jest
opóźniona.

## Spis treści

1. Kolejki kworum
2. Polecenie quorum_status
3. Pola wyniku
4. Wynik w JSON
5. Peek
6. Kolejka na jednym węźle
7. Opóźnienie statystyk
8. Typowe błędy

## 1. Kolejki kworum

Kolejka kworum to kolejka replikowana protokołem Raft: komunikaty są zapisywane w logu na większości replik
(kworum), co daje trwałość i spójność. Jest bezpieczniejsza niż klasyczna, ale wolniejsza przy zapisie (log
Raft na dysku). Typ kolejki ustawia argument `x-queue-type: quorum` przy deklaracji. Kolejki kworum i strumienie
obsługuje `rabbitmq-queues`; zwykłe kolejki klasyczne i listę kolejek `rabbitmqctl list_queues`.

## 2. Polecenie quorum_status

```
rabbitmq-queues -n projekt@localhost quorum_status faktury
rabbitmq-queues quorum_status faktury --vhost sklep
```

Polecenie wypisuje tabelę stanu Raft dla każdej repliki kolejki. Domyślnie dotyczy vhosta `/`; inny vhost
podaj opcją `--vhost`. Węzeł podaj przez `-n projekt@localhost` albo zmienną `RABBITMQ_NODENAME`. Pomoc:
`rabbitmq-queues help quorum_status`.

## 3. Pola wyniku

| Pole | Znaczenie |
|---|---|
| `Node Name` | nazwa węzła repliki, np. `kolejki@localhost` |
| `Raft State` | rola repliki: `leader`, `follower` lub inna |
| `Commit Index` | indeks ostatniego zatwierdzonego wpisu w logu |

Tabela zawiera także inne pola Raft (indeks logu, kadencja i inne). W zdrowej kolejce jest jeden lider, a
indeksy zatwierdzenia replik nadążają za liderem.

## 4. Wynik w JSON

```
rabbitmq-queues quorum_status faktury --formatter json
```

Wynik JSON to lista obiektów, po jednym na replikę. Odczyt stanu lidera:

```
rabbitmq-queues quorum_status faktury --formatter json | python3 -c "import json,sys; print(json.load(sys.stdin)[0]['Raft State'])"
```

Bez `--formatter json` tabela jest rysowana znakami ramek i kodami terminala, nieczytelnymi w dziennikach.

## 5. Peek

`rabbitmq-queues peek NAZWA N` podgląda N-ty komunikat kolejki kworum bez jego pobierania. Format wyniku nie był
sprawdzany w tej paczce; przed użyciem w skrypcie uruchom `rabbitmq-queues help peek` i sprawdź wynik na
kolejce prób. Do pobrania komunikatu z usunięciem służy klient AMQP albo API HTTP panelu.

## 6. Kolejka na jednym węźle

Na pojedynczym węźle `quorum_status` pokazuje jednego członka (lidera), a operacje replik (`grow`, `shrink`,
`delete_member`, `rebalance`) nic nie dają. Kolejki kworum mają sens produkcyjny w klastrze o co najmniej trzech
węzłach; na jednym węźle wybierasz je dla trwałości i semantyki, nie dla redundancji.

## 7. Opóźnienie statystyk

`rabbitmqctl list_queues` dla kolejek kworum pokazuje liczbę komunikatów z opóźnieniem kilku sekund: zaraz po
publikacji trzech komunikatów widać `messages 0`, po około 6 sekundach poprawną liczbę. Do pewnego odczytu stanu
kolejki użyj `quorum_status` albo poczekaj kilka sekund.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Target node is not running` | zła nazwa węzła albo węzeł zatrzymany | `-n projekt@localhost` |
| błąd o nieistniejącej kolejce | zła nazwa lub vhost | `--vhost`, sprawdź `rabbitmqctl list_queues` |
| tabela z ramkami w logu | formatowanie terminalowe | `--formatter json` |
| liczba komunikatów 0 tuż po publikacji | opóźnienie statystyk | odczekaj lub `quorum_status` |
| polecenie dotyczy klasycznej kolejki | `quorum_status` działa tylko dla kworum | `rabbitmqctl list_queues` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rabbitmq-queues` · danaco-id-0325 · plik `references/stan-kolejek-kworum.md`
