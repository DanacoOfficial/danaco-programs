---
skill: rabbitmq-upgrade
danaco-id: danaco-id-0328
program: rabbitmq-upgrade
plik: references/aktualizacja-wezla.md
temat: "Bezpieczna aktualizacja węzła RabbitMQ: drain i revive, await_online_quorum_plus_one, post_upgrade, has_reached_target_cluster_size, pojedynczy węzeł a klaster"
---

# Aktualizacja węzła RabbitMQ: tryb serwisowy i kworum

**Kiedy czytać ten plik.** Sięgnij po niego, gdy planujesz aktualizację węzła RabbitMQ w klastrze, chcesz odciąć klientów od węzła przed jego wyłączeniem, sprawdzasz, czy wyłączenie nie zerwie kworum kolejek albo zastanawiasz się, czy `rabbitmq-upgrade` w ogóle ma sens w Twojej konfiguracji. Fakty z rejestru (RabbitMQ 4.3.6, zweryfikowano 2026-10-01).

## Podpolecenia

| Podpolecenie | Do czego |
|---|---|
| `drain` | przełącza węzeł w tryb serwisowy: odcina od niego klientów |
| `revive` | przywraca węzeł do pracy po trybie serwisowym |
| `await_online_quorum_plus_one` | czeka na zapas kworum kolejek przed wyłączeniem węzła |
| `post_upgrade` | wykonuje zadania po aktualizacji |
| `has_reached_target_cluster_size` | sprawdza, czy klaster osiągnął docelową liczbę węzłów |

Wspólne opcje poleceń RabbitMQ: `--node WĘZEŁ` (`-n`), `--timeout SEKUNDY` (`-t`), `--longnames`, `--quiet`.
Pomoc: `rabbitmq-upgrade help` (lista) i `rabbitmq-upgrade help PODPOLECENIE` (opcje).

## Kiedy `rabbitmq-upgrade` ma sens

- Polecenie jest przeznaczone dla klastra, w którym wyłączenie jednego węzła nie może przerwać pracy pozostałych.
- Węzeł projektu na tym serwerze zwykle po prostu zatrzymaj (`rabbitmqctl shutdown`) i uruchom ponownie.
- Na pojedynczym węźle `await_online_quorum_plus_one` odpowiada `the command does not apply` i kończy się kodem 0 (sprawdzono z `-t 5`).

## Tryb serwisowy: `drain` i `revive`

- `drain` odcina klientów od węzła, więc wolno go użyć wyłącznie na własnym węźle projektu, nigdy na cudzym brokerze.
- Po zakończeniu prac `revive` przywraca węzeł do pracy.
- Zawsze podawaj węzeł jawnie: `rabbitmq-upgrade -n projekt@localhost drain`.
- Przed wyłączeniem węzła w klastrze sprawdź zapas kworum (`await_online_quorum_plus_one`).

## Zapas kworum

- Kolejki kworum działają, dopóki większość replik jest dostępna.
- `await_online_quorum_plus_one` czeka, aż każda kolejka kworum będzie miała jedną replikę więcej niż wymagane minimum, żeby wyłączenie węzła nie zerwało kworum.
- Opcja `-t SEKUNDY` ogranicza czas oczekiwania.
- Na pojedynczym węźle polecenie jest bez znaczenia i zgłasza `the command does not apply`.

## Po aktualizacji

- `post_upgrade` wykonuje zadania po aktualizacji.
- `has_reached_target_cluster_size` pozwala sprawdzić, czy klaster ma oczekiwaną liczbę węzłów.
- Po aktualizacji sprawdź węzeł: `rabbitmq-diagnostics -q check_running` i `check_alarms`.

## Kolejność dla klastra

Kolejność wynika z przeznaczenia podpoleceń opisanych w rejestrze; to nie jest sprawdzona na tym serwerze procedura klastra (serwer ma węzły pojedyncze).

1. Sprawdź stan klastra i alarmy (`rabbitmq-diagnostics`).
2. Odczekaj zapas kworum: `rabbitmq-upgrade await_online_quorum_plus_one`.
3. Przełącz węzeł w tryb serwisowy: `drain`.
4. Zaktualizuj i uruchom ponownie węzeł (`rabbitmqctl shutdown`, nowa wersja, `rabbitmq-server -detached`).
5. Poczekaj na start (`rabbitmqctl await_startup`).
6. Przywróć węzeł do pracy: `revive`.
7. Wykonaj `post_upgrade` i sprawdź stan.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Target node is not running` | domyślny węzeł `rabbit@danaco-nexus` nie istnieje | `-n projekt@localhost` |
| `the command does not apply` | polecenie dla klastra uruchomione na pojedynczym węźle | to oczekiwane; zatrzymaj węzeł i uruchom ponownie |
| klienci odcięci od węzła | `drain` odcina klientów | `revive` po zakończeniu prac |
| wyłączenie węzła zrywa kworum | brak odczekania na zapas kworum | `await_online_quorum_plus_one` przed wyłączeniem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rabbitmq-upgrade` · danaco-id-0328 · plik `references/aktualizacja-wezla.md`
