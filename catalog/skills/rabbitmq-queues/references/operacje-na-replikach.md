---
skill: rabbitmq-queues
danaco-id: danaco-id-0325
program: rabbitmq-queues
plik: references/operacje-na-replikach.md
temat: "Operacje zmieniające klaster: grow, shrink, add_member, delete_member, transfer_leadership, rebalance, reclaim_quorum_memory; zasady ostrożności"
---

# Operacje na replikach kolejek

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy rozważasz zmianę liczby replik, przeniesienie lidera, równoważenie liderów albo
przygotowanie węzła klastra do wyłączenia, i musisz wiedzieć, które polecenia są bezpieczne, a które zmieniają
stan.

## Spis treści

1. Podział poleceń
2. Polecenia zmieniające klaster
3. Zasady ostrożności
4. Przygotowanie węzła do wyłączenia
5. Węzeł pojedynczy
6. Kroki kontrolne
7. Typowe błędy

## 1. Podział poleceń

| Polecenie | Rodzaj | Zastosowanie |
|---|---|---|
| `quorum_status` | odczyt | stan Raft kolejki |
| `stream_status` | odczyt | stan strumienia |
| `peek` | odczyt | podgląd komunikatu |
| `grow` | zmiana | dodanie replik na węzłach |
| `shrink` | zmiana | usunięcie replik z węzła |
| `add_member` | zmiana | dodanie repliki konkretnej kolejki |
| `delete_member` | zmiana | usunięcie repliki konkretnej kolejki |
| `transfer_leadership` | zmiana | przeniesienie liderów |
| `rebalance` | zmiana | równoważenie liderów między węzłami |
| `reclaim_quorum_memory` | zmiana | odzyskanie pamięci logu kworum |

Pełna lista i opcje: `rabbitmq-queues help` oraz `rabbitmq-queues help PODPOLECENIE`.

## 2. Polecenia zmieniające klaster

Polecenia `grow`, `shrink`, `rebalance`, `delete_member` i podobne zmieniają klaster. Wykonuj je wyłącznie na
własnym węźle projektu, nigdy na węźle uruchomionym przez kogoś innego. Przed każdą zmianą zapisz stan wyjściowy
(`quorum_status`) i zaplanuj sposób powrotu.

## 3. Zasady ostrożności

1. Zmieniaj repliki jednej kolejki naraz, nie wszystkich.
2. Po każdej zmianie sprawdź `quorum_status`: liczba członków i obecność lidera.
3. Nie usuwaj repliki, jeśli zostanie mniej niż kworum: kolejka przestanie przyjmować zapisy.
4. Nie wykonuj operacji w szczycie ruchu; przenoszenie danych obciąża dysk i sieć.
5. Dla klastra produkcyjnego innego projektu nie wykonuj żadnych zmian bez zlecenia.

## 4. Przygotowanie węzła do wyłączenia

Przed wyłączeniem węzła klastra (aktualizacja, konserwacja):

1. `quorum_status` dla ważnych kolejek: sprawdź, gdzie są liderzy.
2. Przenieś liderów z wyłączanego węzła (`transfer_leadership`), jeśli polecenie jest dostępne w tej wersji
   (`help transfer_leadership`).
3. Sprawdź, że pozostałe repliki są aktualne (indeksy zatwierdzenia nadążają).
4. Dopiero potem wyłącz węzeł.
5. Po powrocie węzła sprawdź ponownie stan Raft.

Polecenia aktualizacji węzła (`drain`, `revive`) należą do `rabbitmq-upgrade`, nie do tego narzędzia.

## 5. Węzeł pojedynczy

Na jednym węźle operacje replik nie mają sensu: `quorum_status` pokazuje jednego członka, a `grow`, `shrink`,
`rebalance` nic nie zmieniają albo kończą się błędem o braku innych węzłów. To oczekiwane. Paczka nie uruchamia
operacji zmieniających w przepisach; jedyne przepisy odczytowe to `quorum_status` i pomoc.

## 6. Kroki kontrolne

| Krok | Polecenie |
|---|---|
| stan przed zmianą | `rabbitmq-queues -n projekt@localhost quorum_status NAZWA` |
| lista poleceń | `rabbitmq-queues help` |
| opis polecenia | `rabbitmq-queues help grow` |
| stan po zmianie | `quorum_status NAZWA` |
| ogólny stan węzła | `rabbitmq-diagnostics -n projekt@localhost check_running` |

## 7. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| operacja replik „nic nie robi” | pojedynczy węzeł | to norma; potrzebny klaster |
| kolejka przestała przyjmować zapisy | usunięto zbyt wiele replik | przywróć repliki, sprawdź kworum |
| długie przenoszenie danych | duża kolejka | wykonuj w godzinach niskiego ruchu |
| `Target node is not running` | zła nazwa węzła | `-n projekt@localhost` |
| zmiana na cudzym klastrze | brak zlecenia | zatrzymaj; zgłoś właścicielowi |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rabbitmq-queues` · danaco-id-0325 · plik `references/operacje-na-replikach.md`
