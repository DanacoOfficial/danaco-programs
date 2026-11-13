---
skill: ansible-playbook
danaco-id: danaco-id-0245
program: ansible-playbook
plik: references/diagnosis.md
temat: "Objaw, przyczyna, naprawa: komunikaty ansible-playbook zmierzone na serwerze"
---

# Diagnoza

**Kiedy czytać ten plik.** Gdy playbook zwraca błąd albo robi co innego niż zamierzono. Komunikaty z ansible-core 2.21.4.

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ERROR: Ansible requires blocking IO on stdin/stdout/stderr. Non-blocking file handles detected` | sesja agenta ma nieblokujące wyjście | `2>&1 \| cat` albo zapis do pliku; w skryptach przekierowanie do pliku |
| `[WARNING]: No inventory was parsed, only implicit localhost is available` | brak `-i` i `ansible.cfg` | `-i hosty.ini` albo `inventory =` w `ansible.cfg` w katalogu roboczym |
| `Could not match supplied host pattern, ignoring: web`, `skipping: no hosts matched`, kod **0** | grupa `web` nie istnieje w inwentarzu | `ansible-inventory --graph`; `--list-hosts`; `--limit` (kod 1 przy pustym wyniku) |
| `'nie_ma' is undefined` (`Error while resolving value for 'msg'`) | zmienna bez definicji, literówka | `ansible-inventory --host H`; `defaults` roli; unikaj `default('')`, który maskuje literówkę |
| `Attempt to use undecryptable variable: ... no vault secrets found` | brak hasła Vault | `--vault-password-file .haslo-vault` |
| `Decryption failed` | złe hasło | inny plik hasła lub `--vault-id` z właściwą etykietą |
| `value of X must be one of: ...` (`Validation of arguments failed`) | wartość spoza `argument_specs` roli | popraw zmienną w `group_vars` lub `-e` |
| `failed to validate` przy `template`/`copy` z `validate:` | plik nie przechodzi własnego sprawdzenia usługi | uruchom polecenie `validate` ręcznie na pliku z `src`; plik docelowy zostaje bez zmian |
| `UNREACHABLE! ... Permission denied (publickey)` | brak klucza lub zły użytkownik | `ansible_user`, `ansible_ssh_private_key_file`; `-vvvv` pokazuje polecenie SSH |
| `Missing sudo password` | `become` bez bezpasłowego sudo | `--become-password-file` (0600); na serwerach Danaco admin ma sudo bez hasła |
| `NO MORE HOSTS LEFT` | `serial` + błąd: kolejne fale przerwane (zamierzone przy `max_fail_percentage: 0`) | zobacz `production-patterns.md`, sekcja 1 |
| `--check`: zadanie `skipping`, zmienne zależne puste | `command`/`shell` pomijane w trybie sucha próba | `check_mode: false` + `changed_when: false` dla odczytów |
| `changed=1` w każdym przebiegu | zadanie imperatywne | `mierz-idempotencje.sh` wskazuje zadanie; `idempotence-and-check.md` |
| handler się nie wykonał | późniejsze zadanie zawiodło albo zadanie nie zgłosiło zmiany | `--force-handlers`, `meta: flush_handlers` przed zadaniem, które go potrzebuje |
| `[WARNING]: Ansible is being run in a world writable directory ... ignoring ansible.cfg` | katalog z prawami 777 | `chmod 755` katalogu projektu |
| `Permission denied` przy `~/.ansible` | katalog domowy zamknięty do zapisu | nakładka `bin/ansible-playbook` ustawia `ANSIBLE_HOME` w cache konta; nie używaj `/usr/bin/ansible-playbook` bezpośrednio |
| wolny start playu | `gather_facts` włączone | `gather_facts: false` albo `gather_subset: min` |

## Technika

1. `-v` pokazuje wynik modułów, `-vvv` zmienne i szczegóły połączenia, `-vvvv` komendę SSH.
2. `--start-at-task "Nazwa"` wznawia od zadania; `--step` pyta przed każdym (wymaga terminala).
3. `ansible-doc ansible.builtin.template` — parametry modułu bez zgadywania; `ansible-doc -l | grep fraza` — czy moduł istnieje.
4. `ansible-config dump --only-changed` — jakie ustawienia faktycznie działają.
5. `debug: var=nazwa_zmiennej` na celu próbnym; usuń po diagnozie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ansible-playbook` · danaco-id-0245 · plik `references/diagnosis.md`
