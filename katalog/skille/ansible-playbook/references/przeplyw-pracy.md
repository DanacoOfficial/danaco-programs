---
skill: ansible-playbook
danaco-id: danaco-id-0245
program: ansible-playbook
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do sprawdzonego wdrożenia: kolejność kroków, decyzje na każdym etapie, cel próbny"
---

# Przepływ pracy: od zlecenia do wdrożenia

**Kiedy czytać ten plik.** Na początku każdego zadania „skonfiguruj/wdróż na serwerach”. Model bez tego pliku pisze playbook z głowy, uruchamia go na docelowym hoście i dopiero tam odkrywa błędy. Celem przepływu jest odwrotność: błędy wychodzą na celu próbnym, a na serwerze docelowym pierwszy raz widać już sprawdzony, przewidywalny wynik.

## Kolejność

1. **Ustal stan docelowy, nie czynności.** Zlecenie „zainstaluj i uruchom X” zapisz jako zdanie o stanie: „pakiet jest, plik ma treść T i tryb 0644, usługa działa i jest włączona”. Każde zdanie to jedno zadanie z modułem deklaratywnym. Czynność („uruchom skrypt”) nie ma stanu, więc nie jest idempotentna.
2. **Wybierz narzędzie.** Jedna czynność na wielu hostach: `ansible` (ad hoc). Maszyny, DNS, sieć w chmurze: `tofu`. Aplikacja w kontenerze: playbook tylko kładzie pliki i wywołuje `docker compose` (patrz `integracje.md`), nie powtarza wiedzy z paczki `docker`. Reszta: ten program.
3. **Zbuduj cel próbny.** Katalog w `$TMPDIR/k4-<zadanie>/` z `ansible.cfg`, inwentarzem `localhost ansible_connection=local` i zmienną `korzen`, która zastępuje `/` (pliki lądują w `$korzen/etc/...`). Playbook nie wie, że to próba: różni się tylko wartość `korzen` w `group_vars`. Wzór: `assets/projekt/`.
4. **Szkielet z roli.** Zadania w roli (`roles/<nazwa>/tasks`), stałe wartości w `defaults`, szablony w `templates`, handlery w `handlers`. Play w `site.yml` zawiera tylko listę ról i tagi. Powód: rola jest jednostką, którą testujesz, wersjonujesz i ponownie używasz; play z 40 zadaniami nie jest.
5. **Kontrole w tej kolejności**, każda zatrzymuje pracę przy błędzie:
   1. `--syntax-check` (YAML i Jinja, bez połączeń),
   2. `scripts/lint.sh` — `ansible-lint` w profilu `production` (0 naruszeń),
   3. `--check --diff` i przegląd różnic: czy zmienia się dokładnie to, co zamierzono,
   4. `scripts/mierz-idempotencje.sh` — drugi przebieg `changed=0`,
   5. `scripts/zgodnosc-check.sh` — liczba zmian zapowiedziana przez `--check` równa rzeczywistej.
6. **Sekrety przed pierwszym wdrożeniem** (`sekrety.md`): `no_log`, `diff: false`, pliki 0600 albo Vault. Sprawdź na celu próbnym, że żaden przebieg z `-v --diff` nie wypisuje wartości.
7. **Serwer docelowy, od najmniejszego zasięgu.** `--check --diff --limit jeden-host`, potem rzeczywiście `--limit jeden-host`, potem grupa z `serial`. Po każdym kroku drugi przebieg ma `changed=0`; jeśli ma więcej, wdrożenie nie jest skończone.
8. **Zapis dla następnego.** Komenda, którą wdrożenie odtworzysz, i data ostatniego przebiegu trafiają do `README.md` projektu; log `tee wdrozenie.log` w katalogu projektu, nie w `~`.

## Decyzje, które model zwykle pomija

| Decyzja | Reguła |
|---|---|
| `command`/`shell` czy moduł | Moduł zawsze, gdy istnieje (`ansible-doc -l | grep nazwa`). `command` tylko z `creates`/`removes` albo `changed_when`. |
| `copy` czy `template` | Treść stała: `copy`. Zależna od zmiennych: `template` z `validate`, gdy usługa ma polecenie sprawdzające konfigurację. |
| `vars` czy `defaults` | Wartość, którą użytkownik roli ma móc zmienić: `defaults`. `vars` roli prawie nigdy (zbyt wysoki priorytet, nie da się nadpisać z `group_vars`). |
| Handler czy zadanie | Przeładowanie po zmianie konfiguracji: handler. Zadanie, które musi iść zawsze: zwykłe. |
| `state: latest` | Nie. `present` z wersją albo `state: present` i osobny, jawny cel aktualizacji; `latest` łamie powtarzalność. |
| Fakty | `gather_facts: false`; gdy potrzebny jeden fakt, `ansible.builtin.setup` z `gather_subset: [min]` albo `!all`. |

## Granica próby

Próba nie dotyka serwerów Danaco: żadnego `-i` z ich nazwami, żadnego `become` na hoście produkcyjnym przed zakończeniem kroków 1-6. Zdalne połączenia ćwiczysz na jednorazowym `sshd` z paczki `ssh` (port wysoki, klucz w `$TMPDIR`), a nie na prawdziwym hoście. Stan `--check` na serwerze docelowym jest bezpieczny dla plików, ale nie dla zadań `command`/`shell` z `check_mode: false`; te wykonują się naprawdę, więc przejrzyj je przed uruchomieniem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ansible-playbook` · danaco-id-0245 · plik `references/przeplyw-pracy.md`
