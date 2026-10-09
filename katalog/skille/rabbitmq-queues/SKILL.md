---
name: rabbitmq-queues
description: "rabbitmq-queues: operacje na kolejkach kworum i strumieniach RabbitMQ 4.3.6: stan kworum i replik (quorum_status), podgląd komunikatu (peek), dodawanie i usuwanie replik, równoważenie liderów, kontrole przed wyłączeniem węzła klastra; węzeł podaj przez -n projekt@localhost. Sięgaj po ten skill przy zleceniach: stan kolejki kworum, kto jest liderem kolejki, podejrzyj komunikat w kolejce kworum, przenieś repliki przed wyłączeniem węzła klastra, Target node is not running przy rabbitmq-queues. Zwykłe kolejki klasyczne i listę kolejek obsługuje rabbitmqctl list_queues, strumienie także rabbitmq-streams."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program rabbitmq-queues (RabbitMQ): MPL-2.0; Erlang/OTP: Apache-2.0"
compatibility: "danaco-nexus: uruchamianie po nazwie rabbitmq-queues; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0325
  program: rabbitmq-queues
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "4.3.6"
---

# rabbitmq-queues — kolejki kworum i strumienie RabbitMQ

Polecenie `rabbitmq-queues` obsługuje kolejki replikowane RabbitMQ: pokazuje stan kworum i replik
(`quorum_status`), podgląda komunikat (`peek`), dodaje i usuwa repliki, równoważy liderów oraz pomaga przygotować
węzeł klastra do wyłączenia. Węzeł podaje się przez `-n projekt@localhost`.

Najważniejsza wiedza: domyślny węzeł `rabbit@danaco-nexus` nie istnieje, więc zawsze `-n projekt@localhost`;
polecenia `grow`, `shrink`, `rebalance` i `delete_member` zmieniają klaster, więc wykonuje się je tylko na własnym
węźle projektu; a na pojedynczym węźle operacje replik nic nie dają, bo `quorum_status` pokaże jednego członka.

Ten plik jest rdzeniem paczki: mówi, kiedy użyć `rabbitmq-queues`, jak go uruchamiać, jakie są pułapki i gdzie
szukać szczegółów. Pliki tematyczne i skrypty są wymienione w sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `rabbitmq-queues`

- Stan kolejki kworum: członkowie, lider, indeksy Raft (`quorum_status`).
- Podgląd komunikatu w kolejce kworum (`peek`).
- Przeniesienie replik przed wyłączeniem węzła klastra.
- Dodawanie i usuwanie replik, równoważenie liderów (klaster).
- Stan strumieni (`stream_status`).

## 2. Kiedy inny program zamiast `rabbitmq-queues`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Zwykłe kolejki klasyczne, lista kolejek | `rabbitmqctl list_queues` | `rabbitmq-queues` dotyczy kworum i strumieni |
| Strumienie (zarządzanie) | `rabbitmq-streams` | dedykowane polecenie |
| Stan i zdrowie węzła | `rabbitmq-diagnostics` | diagnostyka węzła, nie kolejek |
| Wtyczki | `rabbitmq-plugins` | konfiguracja brokera |
| Użytkownicy, vhosty, polityki | `rabbitmqctl` | zmiany stanu brokera |
| Aktualizacja węzła klastra | `rabbitmq-upgrade` | `drain`, `revive` |

Wybierz `rabbitmq-queues`, gdy pytanie dotyczy replik i liderów kolejek kworum.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `rabbitmq-queues`, plik `/danaco-nexus/danaco-programs/bin/rabbitmq-queues` |
| Wersja | RabbitMQ 4.3.6 |
| Dział | devops |
| Wywołanie | `rabbitmq-queues -n projekt@localhost quorum_status faktury` |
| Sprawdzenie działania | `rabbitmq-queues help quorum_status` |
| Powiązane | `rabbitmqctl`, `rabbitmq-streams`, `rabbitmq-diagnostics` |
| Serwer | tylko danaco-nexus |

Dane węzła i pliki konfiguracyjne trzymaj w katalogu projektu albo w `$TMPDIR`. Katalog domowy konta jest zamknięty
do zapisu, a `/danaco-nexus/danaco-programs` służy tylko do odczytu. Ciasteczko Erlanga musi być to samo co węzła: nakładka
bierze `~/.erlang.cookie` albo `/danaco-nexus/danaco-cache/konta/<konto>/rabbitmq-dom`, więc uruchamiaj narzędzie z tego samego
konta co serwer.

## 4. Szybki start

```bash
rabbitmq-queues help quorum_status
bash $SKILL_DIR/scripts/wezel-projektu.sh uruchom wezel 28673 kolejki z-panelem
. wezel/rabbit.env
bash $SKILL_DIR/scripts/kolejka-kworum.sh 28675 faktury 3
rabbitmq-queues quorum_status faktury
bash $SKILL_DIR/scripts/wezel-projektu.sh zatrzymaj wezel
```

Pierwsze polecenie działa bez węzła. Kolejne uruchamiają izolowany węzeł z panelem, zakładają kolejkę kworum z trzema
komunikatami, pokazują jej stan Raft i zatrzymują węzeł.

## 5. Podpolecenia

| Podpolecenie | Rodzaj | Działanie |
|---|---|---|
| `quorum_status NAZWA` | odczyt | stan Raft kolejki kworum |
| `stream_status NAZWA` | odczyt | stan strumienia |
| `peek NAZWA N` | odczyt | podgląd komunikatu |
| `grow`, `add_member` | zmiana | dodanie replik |
| `shrink`, `delete_member` | zmiana | usunięcie replik |
| `transfer_leadership` | zmiana | przeniesienie liderów |
| `rebalance` | zmiana | równoważenie liderów |
| `reclaim_quorum_memory` | zmiana | odzyskanie pamięci logu kworum |
| `help`, `help PODPOLECENIE` | pomoc | lista i opcje |

| Opcja | Znaczenie |
|---|---|
| `-n WĘZEŁ` | węzeł docelowy, np. `projekt@localhost` |
| `-t SEKUNDY` | limit czasu |
| `--vhost VHOST` | vhost kolejki (domyślnie `/`) |
| `--formatter json` | wynik w JSON |
| `-q` | bez komunikatów pomocniczych |

Odczyt stanu, pola Raft i `peek`: `references/stan-kolejek-kworum.md`. Operacje zmieniające klaster:
`references/operacje-na-replikach.md`.

## 6. Cztery pułapki

1. **Domyślny węzeł nie istnieje.** Zawsze `-n projekt@localhost` (to samo co `RABBITMQ_NODENAME` serwera).
2. **Operacje zmieniające klaster tylko na własnym węźle.** `grow`, `shrink`, `rebalance`, `delete_member` zmieniają
   klaster; nie wykonuj ich na cudzym.
3. **Pojedynczy węzeł.** Operacje replik nic nie dają, a `quorum_status` pokaże jednego członka.
4. **Ciasteczko Erlanga.** To samo konto co serwer, inaczej połączenie się nie uda.

## 7. Skrypty paczki

| Skrypt | Argumenty | Działanie |
|---|---|---|
| `scripts/wezel-projektu.sh` | `uruchom KATALOG PORT [NAZWA] [z-panelem]`, `zatrzymaj KATALOG` | izolowany węzeł prób na `127.0.0.1` (panel na PORT+2) |
| `scripts/kolejka-kworum.sh` | `PORT_PANELU NAZWA [LICZBA]` | zakłada kolejkę kworum w vhoście `/` przez API HTTP i publikuje komunikaty |

Opis zakładania kolejki przez API: `references/kolejka-prob-przez-api.md`.

## 8. Przepisy

Przepisy uruchamiają własny, izolowany węzeł z panelem (porty 28673–28675) i zatrzymują go na końcu. Wszystkie
działają w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki. Start węzła trwa około 2 sekund.

### Przepis 1: pomoc polecenia

```bash przepis
rabbitmq-queues help quorum_status 2>&1 | grep -q quorum_status && echo pomoc-dostepna
# oczekiwane: pomoc-dostepna
# limit: 300
```

### Przepis 2: lista podpoleceń

```bash przepis
rabbitmq-queues help
# oczekiwane: quorum_status
# oczekiwane: peek
# oczekiwane: rebalance
# limit: 300
```

### Przepis 3: kolejka kworum z komunikatami

Skrypt zakłada kolejkę i publikuje trzy komunikaty; każdy trafia do kolejki.

```bash przepis
S=$SKILL_DIR/scripts
bash $S/wezel-projektu.sh uruchom wezel 28673 kolejki z-panelem > /dev/null
. wezel/rabbit.env
bash $S/kolejka-kworum.sh 28675 faktury 3
bash $S/wezel-projektu.sh zatrzymaj wezel
# oczekiwane: kolejka faktury: kod HTTP 201
# oczekiwane: publikacja 3: {"routed":true}
# limit: 300
```

### Przepis 4: stan Raft kolejki

Na jednym węźle widać jednego członka z rolą lidera.

```bash przepis
S=$SKILL_DIR/scripts
bash $S/wezel-projektu.sh uruchom wezel 28673 kolejki z-panelem > /dev/null
. wezel/rabbit.env
bash $S/kolejka-kworum.sh 28675 faktury 3 > /dev/null
rabbitmq-queues quorum_status faktury
bash $S/wezel-projektu.sh zatrzymaj wezel
# oczekiwane: kolejki@localhost
# oczekiwane: leader
# limit: 300
```

### Przepis 5: stan w JSON

```bash przepis
S=$SKILL_DIR/scripts
bash $S/wezel-projektu.sh uruchom wezel 28673 kolejki z-panelem > /dev/null
. wezel/rabbit.env
bash $S/kolejka-kworum.sh 28675 faktury 1 > /dev/null
rabbitmq-queues quorum_status faktury --formatter json | python3 -c "import json,sys; d = json.load(sys.stdin); print('członkowie:', len(d), 'stan:', d[0]['Raft State'])"
bash $S/wezel-projektu.sh zatrzymaj wezel
# oczekiwane: członkowie: 1 stan: leader
# limit: 300
```

### Przepis 6: nieistniejąca kolejka

Dla nazwy, której nie ma, polecenie kończy się błędem.

```bash przepis
S=$SKILL_DIR/scripts
bash $S/wezel-projektu.sh uruchom wezel 28673 kolejki z-panelem > /dev/null
. wezel/rabbit.env
rabbitmq-queues quorum_status nie-ma-takiej > /dev/null 2>&1 || echo "kod-niezerowy"
bash $S/wezel-projektu.sh zatrzymaj wezel
# oczekiwane: kod-niezerowy
# limit: 300
```

### Przepis 7: domyślny węzeł nie istnieje

Bez nazwy węzła projektu narzędzie próbuje połączyć się z `rabbit@danaco-nexus`.

```bash przepis
env -u RABBITMQ_NODENAME rabbitmq-queues -t 5 quorum_status faktury > /dev/null 2>&1 || echo "kod-niezerowy"
# oczekiwane: kod-niezerowy
# limit: 300
```

### Przepis 8: kolejka w innym vhoście wymaga --vhost

Kolejka założona w vhoście `/` nie jest widoczna w nieistniejącym vhoście `sklep`.

```bash przepis
S=$SKILL_DIR/scripts
bash $S/wezel-projektu.sh uruchom wezel 28673 kolejki z-panelem > /dev/null
. wezel/rabbit.env
bash $S/kolejka-kworum.sh 28675 faktury 1 > /dev/null
rabbitmq-queues quorum_status faktury --vhost sklep > /dev/null 2>&1 || echo "brak-w-vhoscie-sklep"
bash $S/wezel-projektu.sh zatrzymaj wezel
# oczekiwane: brak-w-vhoscie-sklep
# limit: 300
```

### Przepis 9: podgląd komunikatu

```bash przepis-bez-uruchomienia
# powód: format wyniku polecenia peek nie został sprawdzony na serwerze
rabbitmq-queues -n projekt@localhost peek faktury 1
```

### Przepis 10: dodanie replik w klastrze

```bash przepis-bez-uruchomienia
# powód: polecenie zmienia klaster i wymaga co najmniej dwóch węzłów; tylko na własnym klastrze projektu
rabbitmq-queues -n projekt@localhost grow projekt-2@localhost all
```

## 9. Wzorce użycia

| Chcę | Zapis |
|---|---|
| stan kolejki kworum | `rabbitmq-queues -n projekt@localhost quorum_status NAZWA` |
| stan kolejki w innym vhoście | `... quorum_status NAZWA --vhost VHOST` |
| stan w JSON | `... quorum_status NAZWA --formatter json` |
| lista podpoleceń | `rabbitmq-queues help` |
| opis podpolecenia | `rabbitmq-queues help PODPOLECENIE` |
| kolejka prób z komunikatami | `bash $SKILL_DIR/scripts/kolejka-kworum.sh PORT_PANELU NAZWA 3` |
| izolowany węzeł prób | `bash $SKILL_DIR/scripts/wezel-projektu.sh uruchom KATALOG PORT NAZWA z-panelem` |
| stan strumienia | `rabbitmq-queues -n projekt@localhost stream_status NAZWA` |

## 10. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Target node is not running` | zła nazwa węzła albo węzeł zatrzymany | `-n projekt@localhost` |
| Błąd mimo działającego węzła | inne konto, inne ciasteczko | to samo konto co serwer |
| Błąd o nieistniejącej kolejce | zła nazwa lub vhost | `--vhost`, `rabbitmqctl list_queues` |
| Tabela z ramkami w dzienniku | formatowanie terminalowe | `--formatter json` |
| Operacje replik nic nie dają | pojedynczy węzeł | to norma |
| `messages 0` zaraz po publikacji | opóźnienie statystyk | odczekaj kilka sekund |
| Zmiana na cudzym klastrze | brak zlecenia | zatrzymaj; zgłoś właścicielowi |
| Kolejka przestała przyjmować zapisy | usunięto za dużo replik | przywróć repliki |
| `quorum_status` dla kolejki klasycznej | polecenie tylko dla kworum | `rabbitmqctl list_queues` |
| Port panelu nie odpowiada | węzeł bez panelu | `z-panelem` |

## 11. Weryfikacja wyniku

1. Węzeł i kolejka są właściwe: nazwa `-n` i `--vhost` zgadzają się z konfiguracją.
2. `quorum_status` pokazuje oczekiwaną liczbę członków i jednego lidera.
3. Po zmianie replik stan sprawdzono ponownie.
4. Operacje zmieniające wykonano tylko na własnym węźle.
5. Własny węzeł prób zatrzymano, porty wolne, nic nie zapisano w `~` ani w `/danaco-nexus/danaco-programs`.
6. Wynik zapisano w raporcie z nazwą węzła i kolejki.

## 12. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Jaki jest stan kolejki kworum?” | `quorum_status` z `-n` i, jeśli trzeba, `--vhost` |
| „Kto jest liderem?” | `quorum_status --formatter json` i pole `Raft State` |
| „Zrób kolejkę próbną” | `wezel-projektu.sh ... z-panelem`, `kolejka-kworum.sh` |
| „Przed wyłączeniem węzła klastra” | stan Raft, przeniesienie liderów, kontrola replik |
| „Podejrzyj komunikat” | `peek` po sprawdzeniu pomocy |
| „Narzędzie nie łączy się z węzłem” | nazwa węzła, konto, ciasteczko |
| „Dodaj repliki” | tylko na własnym klastrze; `help grow` |
| „Stan strumienia” | `stream_status` albo `rabbitmq-streams` |

## 13. Raport z użycia

Raport dla właściciela zawiera: nazwę węzła i vhost, nazwy kolejek, wynik `quorum_status` (członkowie, lider,
indeksy), wykonane operacje zmieniające z uzasadnieniem, stan po zmianie i zastrzeżenia (pojedynczy węzeł,
opóźnienie statystyk).

## 14. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| kolejka kworum | kolejka replikowana protokołem Raft |
| kworum | większość replik potrzebna do zatwierdzenia zapisu |
| lider | replika obsługująca zapisy kolejki |
| replika, członek | kopia kolejki na węźle |
| Raft | protokół zgodności używany przez kolejki kworum |
| vhost | wirtualny host RabbitMQ; domyślny to `/` |
| strumień | trwały log komunikatów z możliwością wielokrotnego odczytu |

## 15. Czego nie robić

- Nie zmieniaj replik na klastrze, którego nie uruchomiłeś.
- Nie usuwaj replik tak, żeby zostało mniej niż kworum.
- Nie używaj `ack_requeue_false` w API na kolejkach z danymi użytkownika; usuwa komunikaty.
- Nie zakładaj domyślnej nazwy węzła.
- Nie zostawiaj węzła prób uruchomionego po pracy.
- Nie wystawiaj portów brokera poza `127.0.0.1`.
- Nie zapisuj w `~` ani w `/danaco-nexus/danaco-programs`.

## 16. Dane i miejsca zapisu

| Rzecz | Gdzie |
|---|---|
| dane i logi węzła prób | `KATALOG/baza` w katalogu projektu lub `$TMPDIR` |
| plik zmiennych węzła | `KATALOG/rabbit.env` |
| katalog domowy konta `~` | zamknięty do zapisu |
| `/danaco-nexus/danaco-programs` | tylko odczyt |

## 17. Wydajność kolejek kworum

Pomiar na serwerze (klient `pika`, komunikat 200 B, trwały, potwierdzenia wydawcy):

| Kolejka | Publikacja (synchroniczne potwierdzenia) | Odbiór (prefetch 500, ack pojedynczy) |
|---|---|---|
| klasyczna | około 16 000 na sekundę | około 60 000 na sekundę |
| kworum | około 6 500 na sekundę | około 64 000 na sekundę |

Wnioski:

- Kolejki kworum są wolniejsze przy zapisie (log Raft na dysku), ale bezpieczniejsze; to domyślny wybór dla danych
  biznesowych. Klasyczne zostaw dla danych tymczasowych.
- Szybsza publikacja: potwierdzenia asynchroniczne lub w paczkach, łączenie małych komunikatów w paczki.
- `prefetch_count` od 10 do 500: mały dla długich zadań (równy podział między konsumentów), duży dla szybkich.
- Start węzła trwa około 2 sekund, w spoczynku z panelem około 200 MB RSS.

## 18. Mapa poleceń administracyjnych RabbitMQ

| Polecenie | Zakres |
|---|---|
| `rabbitmqctl` | węzeł i wszystko, co w nim jest: użytkownicy, vhosty, uprawnienia, kolejki, polityki |
| `rabbitmq-diagnostics` | diagnostyka i kontrole zdrowia (tylko odczyt) |
| `rabbitmq-plugins` | wtyczki |
| `rabbitmq-queues` | kolejki replikowane (kworum) i strumienie |
| `rabbitmq-streams` | strumienie |
| `rabbitmq-upgrade` | aktualizacja węzła |

Wszystkie przyjmują wspólne opcje `--node`, `--timeout`, `--longnames`, `--quiet`. Pomoc: `POLECENIE help`.

## 19. Scenariusze krok po kroku

### 19.1. Stan kolejki kworum po wdrożeniu

1. Ustal węzeł projektu i vhost kolejki.
2. `rabbitmq-queues -n projekt@localhost quorum_status NAZWA --vhost VHOST`.
3. Sprawdź, czy jest jeden lider i oczekiwana liczba członków.
4. Dla zapisu w raporcie użyj `--formatter json`.

### 19.2. Przygotowanie węzła klastra do konserwacji

1. `quorum_status` dla ważnych kolejek: gdzie są liderzy.
2. Przenieś liderów z węzła (`transfer_leadership`, po sprawdzeniu `help transfer_leadership`).
3. Sprawdź, że repliki na pozostałych węzłach są aktualne.
4. Wyłącz węzeł, wykonaj konserwację, uruchom go ponownie.
5. Sprawdź stan Raft po powrocie.

### 19.3. Kolejka próbna do ćwiczeń

1. `bash $SKILL_DIR/scripts/wezel-projektu.sh uruchom wezel 28673 kolejki z-panelem`.
2. `. wezel/rabbit.env`.
3. `bash $SKILL_DIR/scripts/kolejka-kworum.sh 28675 proba 5`.
4. `rabbitmq-queues quorum_status proba`.
5. Zatrzymaj węzeł i usuń katalog (`rm`).

### 19.4. Diagnoza „kolejka nie przyjmuje zapisów”

1. `rabbitmq-diagnostics -n projekt@localhost check_alarms`: alarm pamięci lub dysku blokuje wydawców.
2. `quorum_status`: czy jest lider i czy kworum jest zachowane.
3. Sprawdź polityki limitu długości kolejki (`rabbitmqctl`), które mogą odrzucać zapisy.
4. Zapisz wyniki w raporcie.

## 20. Pytania i odpowiedzi

**Czy `rabbitmq-queues` działa na kolejkach klasycznych?** Nie. Listę kolejek klasycznych daje
`rabbitmqctl list_queues`.

**Czy na pojedynczym węźle mogę dodać repliki?** Nie ma dokąd; `quorum_status` pokaże jednego członka.

**Czy `quorum_status` zmienia stan?** Nie, to odczyt.

**Skąd wziąć nazwę węzła?** To `RABBITMQ_NODENAME` serwera, np. `projekt@localhost`.

**Jak podejrzeć komunikat bez jego pobrania?** `peek`; format wyniku sprawdź na kolejce prób przed użyciem w
skrypcie.

**Dlaczego liczba komunikatów jest zerowa tuż po publikacji?** Statystyki kolejek kworum odświeżają się z
opóźnieniem; odczekaj kilka sekund albo użyj `quorum_status`.

**Czy mogę zmieniać repliki na produkcyjnym klastrze innego projektu?** Nie bez zlecenia.

## 21. Ryzyka

- Pojedyncza kolejka kworum na pojedynczym węźle nie daje odporności na awarię tego węzła; trwałość zapewnia
  tylko zapis na dysk.
- Rozmiar logu kworum rośnie z liczbą niepotwierdzonych komunikatów; duże zaległości zużywają pamięć, a
  `reclaim_quorum_memory` odzyskuje ją dopiero po sprawdzeniu pomocy polecenia.
- Zmiana typu istniejącej kolejki nie jest możliwa przez politykę; wymaga założenia nowej kolejki i przeniesienia
  danych.
- Usunięcie repliki poniżej kworum zatrzymuje zapisy do kolejki.
- Przenoszenie dużych kolejek obciąża dysk i sieć.
- Operacje na cudzym klastrze mogą uszkodzić dane innego zespołu.
- `ack_requeue_false` w API kasuje komunikaty.
- Węzeł prób zostawiony uruchomiony zajmuje porty i pamięć.

## 22. Kolejność działań przy każdym zleceniu

1. Ustal węzeł projektu, vhost i nazwy kolejek.
2. Ustal rodzaj operacji: odczyt czy zmiana.
3. Dla zmiany potwierdź, że węzeł jest własny i zapisz stan wyjściowy.
4. Wykonaj polecenie z `-n` i `-t`.
5. Sprawdź `quorum_status` po operacji.
6. Zapisz wyniki w raporcie.

## 23. Licencja programu

- RabbitMQ (w tym `rabbitmq-queues`): Mozilla Public License 2.0; Erlang/OTP: Apache 2.0.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 24. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/stan-kolejek-kworum.md](references/stan-kolejek-kworum.md) | gdy czytasz `quorum_status`, pola Raft, JSON albo `peek` |
| [references/operacje-na-replikach.md](references/operacje-na-replikach.md) | gdy rozważasz `grow`, `shrink`, `rebalance` lub przygotowanie węzła do wyłączenia |
| [references/kolejka-prob-przez-api.md](references/kolejka-prob-przez-api.md) | gdy zakładasz kolejkę kworum z komunikatami przez API HTTP |
| [scripts/wezel-projektu.sh](scripts/wezel-projektu.sh) | gdy uruchamiasz lub zatrzymujesz izolowany węzeł prób |
| [scripts/kolejka-kworum.sh](scripts/kolejka-kworum.sh) | gdy potrzebujesz kolejki kworum z komunikatami |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rabbitmq-queues` · danaco-id-0325 · plik `SKILL.md`
