---
skill: ansible-playbook
danaco-id: danaco-id-0245
program: ansible-playbook
plik: references/idempotence-and-check.md
temat: "Idempotencja i --check --diff: jak mierzyć, co się psuje, jak naprawiać zadania command, shell, template"
---

# Idempotencja i sucha próba

**Kiedy czytać ten plik.** Gdy drugi przebieg ma `changed>0`, gdy `--check` pokazuje co innego niż rzeczywistość, albo gdy musisz użyć `command`/`shell`.

## Pomiar

```bash
bash "$SKILL_DIR"/scripts/mierz-idempotencje.sh site.yml          # dwa przebiegi, changed na host, nazwy zadań winnych
bash "$SKILL_DIR"/scripts/zgodnosc-check.sh site.yml              # --check kontra rzeczywistość
```

Wynik wzorca `assets/projekt/` (2 hosty, rola `usluga`): przebieg 1 `changed=4` na host (katalogi, plik, sekret, znacznik inicjalizacji), przebieg 2 `changed=0`; `--check` zapowiedział `changed=4` na host, rzeczywiste `4`. Handler z `changed_when: false` nie dolicza się do `changed`.

## Tabela napraw

| Objaw w przebiegu 2 | Przyczyna | Naprawa |
|---|---|---|
| `shell: echo ... >>` zmienia zawsze | dopisywanie nie sprawdza stanu | `lineinfile` (`line:`, `regexp:`) albo `blockinfile` |
| `command: mkdir` | brak warunku | `file: state=directory` |
| `command: ./instaluj.sh` | skrypt nie zna stanu | `creates: /ścieżka/znacznik` albo skrypt zwracający kod, a `changed_when` odczytuje wynik |
| plik z `lookup('pipe','date')` | zmienna wartość w treści | parametr wdrożenia (`-e wersja=...`) zamiast zegara |
| `template` zmienia zawsze | w szablonie kolejność ze słownika/`set`, czas, losowość | `| sort`, `| dictsort`, stała wartość; porównaj `--diff` |
| `uri`/`get_url` zmienia zawsze | brak `checksum` | `get_url` z `checksum: sha256:...` |
| `service: restarted` | stan „restart” nie jest stanem | `notify` + handler |
| `file` z `mode: 644` bez zera | liczba, nie ciąg: różnie interpretowana | zawsze ciąg `"0644"` |
| `lineinfile` dubluje linię | `regexp` nie pasuje do linii po zmianie | `regexp` dopasowuje zarówno starą, jak i nową postać |

## Zadania `command`/`shell`: trzy bezpieczne wzorce

```yaml
- name: Odczyt, który nie zmienia stanu
  ansible.builtin.command: uname -r
  register: jadro
  changed_when: false
  check_mode: false         # wykonuje się także przy --check

- name: Jednorazowa inicjalizacja
  ansible.builtin.command:
    cmd: /opt/aplikacja/bin/inicjalizuj
    creates: /var/lib/aplikacja/.zainicjalizowano

- name: Migracja ze zmianą rozpoznawaną po wyniku
  ansible.builtin.command: /opt/aplikacja/bin/migruj --jesli-potrzeba
  register: migracja
  changed_when: "'zastosowano' in migracja.stdout"
```

`shell` tylko gdy potrzebne są potoki lub przekierowania; wtedy `set -o pipefail` (`executable: /bin/bash`), bo bez niego błąd pierwszego polecenia w potoku znika.

## Czytanie `--check --diff`

- Różnica `+`/`-` dotyczy treści pliku po renderze szablonu; sprawdzasz, czy zmienia się dokładnie ta linia, której oczekujesz, a nie cały plik (cały plik oznacza zmianę końców linii, kolejności albo białych znaków).
- `ok` w `--check` nie oznacza „bez zmian”, jeśli zadanie zostało pominięte (`skipping`). Szukaj `skipping` przy zadaniach zmieniających stan.
- `--diff` dla zadań z sekretem ujawnia wartość. Ustaw `diff: false` i `no_log: true` (`secrets.md`).
- Duże pliki binarne: `diff: false`, inaczej log ma megabajty.

## Wartość przebiegu 2 jest warunkiem skończenia

Wdrożenie na serwer dopiero po `changed=0` w przebiegu 2 na celu próbnym. Na serwerze docelowym także wykonaj przebieg 2; jeśli różni się od próbnego (np. inny system plików, inne wersje pakietów), zadanie zależy od stanu, którego próba nie odtworzyła, i trzeba go dopisać do celu próbnego.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ansible-playbook` · danaco-id-0245 · plik `references/idempotence-and-check.md`
