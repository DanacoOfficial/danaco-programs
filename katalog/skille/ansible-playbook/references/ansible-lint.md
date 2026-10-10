---
skill: ansible-playbook
danaco-id: danaco-id-0245
program: ansible-playbook
plik: references/ansible-lint.md
temat: "ansible-lint: uruchomienie bez instalacji w systemie, profile, najczęstsze reguły i naprawy z pomiarem"
---

# ansible-lint

**Kiedy czytać ten plik.** Przed oddaniem każdego playbooka i roli. `ansible-lint` nie jest programem katalogu Danaco, więc `scripts/lint.sh` zakłada jednorazowe środowisko `uv` w `$TMPDIR/ansible-lint-srodowisko` (pierwsze użycie kilkadziesiąt sekund, pobiera pakiet z sieci; wersja zmierzona: 26.9.0 z ansible-core 2.21.5). Nic nie jest instalowane w systemie. Do ciągłego użycia zgłoś właścicielowi potrzebę programu w katalogu.

```bash
bash "$SKILL_DIR"/scripts/lint.sh .                  # profil production (domyślnie)
PROFIL=basic bash "$SKILL_DIR"/scripts/lint.sh site.yml
```

## Profile (od najluźniejszego)

`min` → `basic` → `moderate` → `safety` → `shared` → `production`. Wyższy profil zawiera niższe. Cel dla kodu oddawanego: `production`. Wynik mówi, który profil przechodzi: „Profile 'production' was required, but 'min' profile passed” znaczy, że kod ma poważne uchybienia, nie drobiazgi.

## Najczęstsze reguły (18 naruszeń zmierzono na `assets/zly-lint.yml`, 5 zadań)

| Reguła | Co znaczy | Naprawa |
|---|---|---|
| `name[play]`, `name[missing]` | play lub zadanie bez nazwy | nazwa od wielkiej litery, rzeczownik stanu |
| `name[casing]` | nazwa od małej litery | wielka litera na początku |
| `fqcn[action-core]` | `shell:` zamiast `ansible.builtin.shell:` | pełna nazwa modułu |
| `no-changed-when` | `command`/`shell` bez `changed_when`/`creates` | wzorce z `idempotencja-i-check.md` |
| `no-free-form` | `copy: content=... dest=...` | argumenty jako słownik YAML |
| `package-latest` | `state: latest` | `present`, wersja jawna |
| `ignore-errors` | `ignore_errors: yes` | `failed_when` z warunkiem |
| `yaml[truthy]` | `yes`/`no` | `true`/`false` |
| `risky-file-permissions` | brak `mode` przy `copy`/`file`/`template` | `mode: "0644"` (ciąg) |
| `var-naming[...]` | nazwa zmiennej bez prefiksu roli lub z wielkimi literami | `rola_nazwa` małymi literami |

Wzorzec `assets/projekt/`: „Passed: 0 failure(s), 0 warning(s)”.

## Praca z lintem

1. Uruchom na całym katalogu, nie na jednym pliku: reguły ról (`meta`, `argument_specs`) działają na poziomie projektu.
2. Naprawiaj od najwyższej wagi (profil, który nie przechodzi), nie od najdłuższej listy.
3. Wyjątek od reguły tylko z uzasadnieniem w `.ansible-lint` (`skip_list`) albo `# noqa: nazwa-reguły` przy wierszu; nie wyłączaj reguł hurtowo, bo przenosi problem do produkcji. Dyscyplina Danaco: nie omijasz kontroli jakości.
4. `--fix` poprawia mechaniczne naruszenia (FQCN, kolejność kluczy) w miejscu; po nim przeczytaj `git diff` i uruchom pomiar idempotencji, bo lint nie sprawdza zachowania.
5. Lint nie zastępuje przebiegu: `assets/nieidempotentny.yml` miał tylko 2 uwagi, a przebieg 2 zmieniał 3 zadania.

## `yamllint`

Program `yamllint` jest w katalogu (`bin/yamllint`); lint składni i stylu YAML przed `ansible-lint`: `yamllint -d relaxed .`. Błędy wcięć wyjdą wcześniej i czytelniej niż komunikat Ansible.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ansible-playbook` · danaco-id-0245 · plik `references/ansible-lint.md`
