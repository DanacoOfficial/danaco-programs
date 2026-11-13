---
skill: ansible-playbook
danaco-id: danaco-id-0245
program: ansible-playbook
plik: references/common-agent-mistakes.md
temat: "Czego model nie robi albo robi źle przy Ansible: zapis zły i dobry, z pomiarem"
---

# Błędy typowe agenta

**Kiedy czytać ten plik.** Po napisaniu playbooka, przed pierwszym uruchomieniem. Każdy punkt to błąd, po którym playbook się uruchamia i „działa”, a szkoda wychodzi później. Pomiary: ansible-core 2.21.4, `ansible-lint` 26.9.0, cel lokalny.

## 1. Skrypt powłoki w YAML zamiast modułów

Zły: `shell: echo "port=8080" >> app.conf`, `command: mkdir -p katalog`, `shell: systemctl restart x`. Pomiar na trzech takich zadaniach: przebieg 1 i przebieg 2 mają `changed=3`; lint zgłasza tylko `no-changed-when`, więc samo „przeszło lint” nie dowodzi idempotencji.
Dobry: `lineinfile`/`template`, `file: state=directory`, `systemd_service` (`ansible-doc -l | grep -i nazwa` przed sięgnięciem po `command`). Pliki `assets/nieidempotentny.yml` i `assets/idempotentny.yml` realizują ten sam cel: drugi przebieg `changed=3` kontra `changed=0`.

## 2. Idempotencja „na oko”

Model pisze „drugi przebieg nic nie zmieni” i tego nie sprawdza. Znacznik czasu w treści pliku (`lookup('pipe','date')`) albo generowane hasło zmieniają plik w każdym przebiegu. Mierz: `scripts/mierz-idempotencje.sh`; wypisuje nazwy zadań, które zmieniły stan w przebiegu 2.

## 3. Sekret w `--diff` i w wyniku

Zadanie `copy` z `content: "{{ sekret }}"` bez `no_log` pokazuje wartość w `--check --diff` (wiersz `+WARTOSC`) i w `--diff` przy rzeczywistym przebiegu. `no_log: true` ukrywa wynik zadania, `diff: false` tylko różnice; dla `copy`/`template` z sekretem ustaw oba. `debug: msg: "{{ zmienna_z_vault }}"` wypisuje wartość jawnie mimo Vault. Pokazuj `| length`. Szczegóły: `secrets.md`.

## 4. `--check` jako gwarancja

`--check` pomija `command` i `shell` bez `check_mode`, więc zadania zależne od ich wyniku dostają puste zmienne i pokazują zmiany, których nie będzie (albo ich brak). Test: `scripts/zgodnosc-check.sh`. Odczyty oznacz `changed_when: false` i `check_mode: false`. Zmiana stanu w `command` w ogóle wymaga `creates`/`removes`, bo bez nich `--check` jej nie zapowie.

## 5. Brak `name`, krótkie nazwy modułów, wolna forma

`copy: content="x" dest=/etc/x` (wolna forma) i `apt:` zamiast `ansible.builtin.apt:` to naruszenia `no-free-form`, `fqcn` i `name` naraz. Na 5 zadaniach z `assets/zly-lint.yml`: 18 naruszeń profilu `production`. Pełne nazwy (FQCN) są też odpornością na kolekcję o tej samej nazwie modułu zainstalowaną obok.

## 6. `ignore_errors` zamiast warunku

`ignore_errors: true` ukrywa każdy błąd, także literówkę w nazwie pakietu. Dobry: `failed_when: "'nie znaleziono' not in wynik.stderr"` albo `block/rescue`, a w `rescue` zawsze `ansible.builtin.fail` (bez niego błąd jest uznany za obsłużony i wdrożenie idzie dalej).

## 7. Restart usługi jako zwykłe zadanie

Zadanie `state: restarted` wykonuje się w każdym przebiegu i psuje idempotencję (`changed=1` zawsze). Dobry: `notify: Przeładuj usługę` i handler. Handler uruchamia się raz na końcu playu, tylko po zmianie. Gdy późniejsze zadanie zawiedzie, zgłoszony handler **nie** wykona się (pomiar: 0 trafień bez opcji, uruchomiony z `--force-handlers`); gdy kolejny krok go wymaga, wstaw `meta: flush_handlers`.

## 8. `hosts:` bez dopasowania kończy się sukcesem

Play z `hosts: web` przy inwentarzu bez grupy `web` wypisuje „skipping: no hosts matched” i kończy **kodem 0** (pomiar). Wdrożenie, które nic nie zrobiło, wygląda na udane. Zabezpiecz: `--limit` (przy pustym dopasowaniu kod 1), `--list-hosts` przed wykonaniem, a w CI sprawdzaj, że `PLAY RECAP` zawiera oczekiwane hosty.

## 9. `become` na całym playbooku

`become: true` na poziomie playu daje roota każdemu zadaniu, także tym, które powinny działać jako użytkownik usługi (pliki w jego katalogu dostają właściciela root). Dobry: `become` tylko na zadaniach i rolach, które go wymagają; `become_user` dla reszty.

## 10. Wszystko w jednym pliku i w `vars`

Play na 200 wierszy z adresami wpisanymi w zadaniach nie da się użyć na drugim środowisku. Dobry: rola z `defaults`, różnice środowisk w `group_vars/<grupa>/` i `host_vars/<host>.yml`. `vars:` roli prawie nigdy: mają wyższy priorytet niż `group_vars`, więc nie da się ich nadpisać z inwentarza.

## 11. Pominięcie walidacji wejścia

Rola przyjmuje `usluga_poziom_logow: glosno` i zapisuje to do pliku. `meta/argument_specs.yml` odrzuca wartość przed pierwszym zadaniem (pomiar: komunikat „value of usluga_poziom_logow must be one of: debug, info, warn, error”). Dla plików konfiguracji usługi dodaj `validate:` z jej własnym poleceniem sprawdzającym (`nginx -t -c %s`, `grep -q '^port=' %s` w próbie).

## 12. Wynik w potoku z kodem `cat`

`ansible-playbook ... | cat` zwraca kod `cat` (zawsze 0). W skryptach zapisuj do pliku i sprawdzaj kod playbooka (`set -o pipefail` lub `> log; rc=$?`). Skrypty paczki robią to same.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ansible-playbook` · danaco-id-0245 · plik `references/common-agent-mistakes.md`
