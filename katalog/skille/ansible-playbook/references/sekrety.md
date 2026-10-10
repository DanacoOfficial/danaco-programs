---
skill: ansible-playbook
danaco-id: danaco-id-0245
program: ansible-playbook
plik: references/sekrety.md
temat: "Sekrety w Ansible: Vault, plik 0600, no_log, diff false; co ujawnia wynik i jak to zmierzyć"
---

# Sekrety

**Kiedy czytać ten plik.** Zawsze, gdy zadanie dotyka hasła, tokenu, klucza lub certyfikatu. Zasada Danaco: wartość sekretu nigdy nie trafia na ekran, do logu ani do pliku poza 0600. Programy przyjmują ścieżkę pliku.

## Skąd brać sekret

| Źródło | Kiedy | Zapis |
|---|---|---|
| plik 0600 na maszynie sterującej | sekret serwera Danaco (`/<serwer>/danaco-config/secrets/...`) | `lookup('ansible.builtin.file', ścieżka)` z `no_log` |
| zmienna z `ansible-vault` | sekret wersjonowany razem z projektem | `encrypt_string` do `group_vars/<grupa>/sekrety.yml` |
| plik zaszyfrowany całościowo | klucz prywatny, certyfikat | `ansible-vault encrypt`, `copy` odszyfrowuje przy wdrożeniu |

Plik hasła Vault (`.haslo-vault`, 0600) leży poza repozytorium albo w `.gitignore`. Hasło nigdy w argumencie ani w `-e`.

## Trzy miejsca, w których sekret wycieka (pomiar)

Zadanie `copy` z sekretem w `content`, trzy warianty, ten sam sekret:

| Wariant | `--check --diff` | `--diff` | wynik |
|---|---|---|---|
| bez ochrony | wiersz `+WARTOSC` | wartość w wyjściu | wyciek |
| `no_log: true` | brak wartości | brak | bezpieczne |
| `diff: false` | brak wartości | brak | bezpieczne |

Dla zadań `copy`/`template` z sekretem ustaw **oba**: `no_log: true` ukrywa też błędy zadania, `diff: false` samą różnicę. Przy `no_log` błąd zadania jest nieczytelny („censored”); diagnozuj na celu próbnym z sekretem próbnym i tymczasowym `no_log: false`, po czym zdejmij zmianę.

Dodatkowo: `debug: msg: "{{ zmienna_z_vault }}"` wypisuje wartość jawnie (pomiar: 1 trafienie), mimo że w pliku jest zaszyfrowana. Pokazuj `| length` albo skrót.

## Vault w praktyce

```bash
printf '%s' "$SEKRET" | ansible-vault encrypt_string --vault-password-file .haslo-vault --stdin-name klucz_api > sekrety.yml
ansible-playbook site.yml --vault-password-file .haslo-vault
```

- Bez hasła: `Attempt to use undecryptable variable: Attempting to decrypt but no vault secrets found`. To znaczy, że brakuje `--vault-password-file`, nie że wartość jest zła.
- Wartość na stdin z `--stdin-name`, nie w argumencie (historia powłoki, lista procesów).
- Kilka środowisk: `--vault-id prod@.haslo-prod --vault-id test@.haslo-test`; szyfrowanie wymaga `--encrypt-vault-id`.
- Szczegóły poleceń: paczka `ansible-vault`.

## Prawa

Pliki sekretów na hoście: `mode: "0600"`, katalog `0700`, właściciel usługi (`owner`, `group`). Zmierz: `find cel -path '*sekrety*' -printf '%m %p\n'` → `600`/`700`. Plik pośredni z jawnym sekretem na maszynie sterującej ma prawa 0600 i znika po wdrożeniu.

## Kontrola przed oddaniem

```bash
ansible-playbook -i hosty.ini site.yml -v --diff 2>&1 | grep -c "$(cat .sekret-proby)"   # oczekiwane 0
ansible-playbook -i hosty.ini site.yml --check --diff 2>&1 | grep -c "$(cat .sekret-proby)"   # oczekiwane 0
```

Sekret próbny to wartość wymyślona na tę próbę (nigdy prawdziwa). Wynik `grep -c` to liczba trafień, nie wartość.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ansible-playbook` · danaco-id-0245 · plik `references/sekrety.md`
