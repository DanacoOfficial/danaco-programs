---
skill: ansible-playbook
danaco-id: danaco-id-0245
program: ansible-playbook
plik: references/quality-criteria.md
temat: "Po czym poznać playbook dobry i słaby: progi liczbowe i lista kontrolna przed oddaniem"
---

# Kryteria jakości playbooka

**Kiedy czytać ten plik.** Przed oddaniem playbooka lub roli i gdy oceniasz cudzy. Ocena jest maszynowa: każdy próg poniżej ma polecenie, które go mierzy. „Wygląda dobrze” nie jest kryterium.

## Progi

| Miara | Próg | Polecenie |
|---|---|---|
| składnia | 0 błędów | `ansible-playbook -i hosty.ini site.yml --syntax-check` |
| `ansible-lint`, profil `production` | 0 naruszeń; „Passed: 0 failure(s)” | `scripts/lint.sh` |
| idempotencja | przebieg 2: `changed=0` na każdym hoście | `scripts/mierz-idempotencje.sh site.yml` |
| zgodność `--check` | `changed` z suchej próby = `changed` z rzeczywistego przebiegu | `scripts/zgodnosc-check.sh site.yml` |
| wartość sekretu w wyjściu | 0 trafień przy `-v --diff`, w `--check --diff` i w logu | `ansible-playbook ... -v --diff \| grep -c WARTOSC` |
| prawa plików z sekretami | 0600 (katalog 0700) | `find cel -path '*sekrety*' -printf '%m %p\n'` |
| zadania bez `name` | 0 | `ansible-lint` (`name[missing]`) |
| `command`/`shell` bez `creates`, `removes` lub `changed_when` | 0 | `ansible-lint` (`no-changed-when`) |
| nazwy modułów | pełne (FQCN, `ansible.builtin.copy`) | `ansible-lint` (`fqcn`) |
| zmiana jednej zmiennej | zmienia dokładnie te pliki, które od niej zależą | `-e zmienna=wartość --check --diff` |

Pułapka: lint wykrywa kształt kodu, nie zachowanie. Playbook z trzema zadaniami, które zmieniają stan w każdym przebiegu (dopisywanie `>>`, `mkdir` poleceniem, znacznik czasu), przeszedł lint z 2 uwagami, a przebieg 2 miał `changed=3`. Dlatego oba progi są obowiązkowe jednocześnie.

## Słaby a dobry

| Cecha | Słaby | Dobry |
|---|---|---|
| zadanie | `shell: echo "port=80" >> app.conf` | `lineinfile` albo `template` z `dest` |
| pakiet | `apt: name=nginx state=latest` (wolna forma, latest) | `ansible.builtin.apt: {name: nginx, state: present}` |
| restart | zadanie `service: state=restarted` po każdej zmianie | `notify` + handler; restart tylko gdy plik się zmienił |
| błąd | `ignore_errors: true` | `failed_when:` z warunkiem; `rescue` kończące `fail` |
| sekret | `copy: content="{{ haslo }}"` bez `no_log` | `no_log: true` i `diff: false`, plik 0600 |
| odczyt | `command: cat /etc/hostname` | `slurp` albo `command` z `changed_when: false` i `check_mode: false` |
| nazwa zadania | „Zadanie 1”, brak | rzeczownik stanu: „Plik konfiguracyjny usługi” |
| dane | adresy i porty wpisane w zadaniach | `defaults` roli, `group_vars`, `host_vars` |
| walidacja wejścia | brak; zła wartość wchodzi do pliku | `meta/argument_specs.yml` odrzuca ją przed pierwszym zadaniem |

## Lista kontrolna przed oddaniem

1. Cel próbny i produkcyjny różnią się wyłącznie danymi (`group_vars`), nie kodem.
2. `--syntax-check`, `scripts/lint.sh`, `--check --diff` zaliczone, różnice przejrzane.
3. Przebieg 2 `changed=0` (liczba zmierzona, wklejona do raportu).
4. `zgodnosc-check.sh` zgodny albo każda rozbieżność wyjaśniona (np. zadanie `command` pomijane przez `--check`).
5. `-v --diff` nie ujawnia sekretu; `grep -c` wartości = 0.
6. Handler wywołuje się raz, na końcu playu; `flush_handlers` tylko tam, gdzie kolejne zadanie wymaga zmiany.
7. `argument_specs` dla zmiennych roli z ograniczonym zbiorem wartości.
8. Raport zawiera: komendę odtworzenia, liczby z kroków 2-4, listę hostów i tagów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ansible-playbook` · danaco-id-0245 · plik `references/quality-criteria.md`
