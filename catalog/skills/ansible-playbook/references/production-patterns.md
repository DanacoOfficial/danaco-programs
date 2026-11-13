---
skill: ansible-playbook
danaco-id: danaco-id-0245
program: ansible-playbook
plik: references/production-patterns.md
temat: "Wdrożenie falami (serial), block i rescue, handlery, tagi, become, sekrety z Vault, ansible.cfg projektu"
---

# Wzorce playbooków produkcyjnych

## Kiedy czytać ten plik

Czytaj, gdy playbook ma trafić na prawdziwe serwery: wdrożenie po jednym hoście z przerwaniem przy
błędzie, obsługa błędu z wycofaniem, sekrety z `ansible-vault`, `sudo` na celu i plik
`ansible.cfg` projektu. Proste uruchomienia i kontrole jakości są w `SKILL.md`.

## 1. Wdrożenie falami z przerwaniem

```yaml
- name: Wdrożenie falami
  hosts: web
  serial: 1               # jeden host naraz; także "30%" albo lista [1, 5, "50%"]
  max_fail_percentage: 0  # pierwszy błąd zatrzymuje kolejne fale
  tasks:
    - name: Krok z obsługą błędu
      block:
        - ansible.builtin.command: /opt/app/bin/migruj
      rescue:
        - ansible.builtin.debug: {msg: "wycofanie na {{ inventory_hostname }}"}
        - ansible.builtin.fail: {msg: "przerwanie wdrożenia"}
```

Sprawdzone 10.10.2026 na trzech hostach lokalnych: błąd na `w2` uruchomił `rescue`, a `w3` nie
dostał już żadnego zadania (`NO MORE HOSTS LEFT`), kod wyjścia 2. Bez `fail` w `rescue` błąd
uznaje się za obsłużony i wdrożenie idzie dalej, dlatego przy wycofaniu zawsze kończ `fail`.

## 2. Handlery

`notify` uruchamia handler raz, na końcu playu, tylko gdy zadanie zgłosiło zmianę. Gdy kolejne
zadanie potrzebuje już przeładowanej usługi, wstaw `- ansible.builtin.meta: flush_handlers`.
`--force-handlers` uruchamia zgłoszone handlery mimo błędu późniejszego zadania.

## 3. Odczyty w trybie `--check`

Zadania tylko czytające stan oznacz `changed_when: false` i `check_mode: false`, inaczej przy
`--check` są pomijane, a zależne od nich zadania dostają puste zmienne. Moduły `command` i
`shell` bez tych znaczników są w `--check` pomijane w całości.

## 4. `become` i hasło sudo

`-b` (albo `become: true` w playu) uruchamia moduły przez `sudo`. Na serwerach Danaco konto
`admin` ma `sudo` bez hasła. Gdy cel wymaga hasła, podaj je plikiem
`--become-password-file plik` (prawa 0600), nie `-K` w sesji bez terminala.

## 5. Sekrety z Vault

```bash
ansible-playbook -i hosty.ini site.yml --vault-password-file .haslo-vault
ansible-playbook -i hosty.ini site.yml --vault-id prod@.haslo-prod --vault-id test@.haslo-test
```

W wyniku pokazuj długość albo skrót sekretu, nigdy wartość; zadania przetwarzające sekret oznacz
`no_log: true`.

## 6. `ansible.cfg` projektu

```ini
[defaults]
inventory = ./hosty.ini
forks = 10
interpreter_python = auto_silent
stdout_callback = default
```

Plik w katalogu projektu jest czytany automatycznie (sprawdź `ansible-config dump --only-changed`).
Katalog zapisywalny dla wszystkich (prawa 777) jest pomijany z ostrzeżeniem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ansible-playbook` · danaco-id-0245 · plik `references/production-patterns.md`
