---
skill: ansible-playbook
danaco-id: danaco-id-0245
program: ansible-playbook
plik: references/roles-and-structure.md
temat: "Układ projektu: inwentarz, group_vars, role, defaults a vars, szablony Jinja, tagi, argument_specs"
---

# Role, inwentarz, zmienne, szablony, tagi

**Kiedy czytać ten plik.** Przy zakładaniu projektu i przy każdym playbooku dłuższym niż kilkanaście zadań. Wzór w `assets/projekt/` jest sprawdzony (lint `production` bez naruszeń, przebieg 2 `changed=0`).

## Układ

```
projekt/
  ansible.cfg            inventory, roles_path, interpreter_python = auto_silent
  hosty.ini              hosty i grupy (jedyne miejsce nazw hostów)
  group_vars/<grupa>/    dane środowiska i grupy (sekrety w osobnym pliku, szyfrowanym)
  host_vars/<host>.yml   wyjątki pojedynczego hosta
  site.yml               play = lista ról + tagi, bez zadań
  roles/<rola>/
    defaults/main.yml    wartości, które wolno nadpisać
    tasks/main.yml       zadania
    handlers/main.yml    reakcje na zmianę
    templates/*.j2       szablony
    meta/argument_specs.yml   kontrakt zmiennych roli
```

Wzór uruchamiasz kopiując `assets/projekt/` do katalogu próbnego i dopisując plik z sekretem próbnym (`.sekret-proby`, 0600).

## Priorytet zmiennych (od najniższego)

`defaults` roli → `group_vars/all` → `group_vars/<grupa>` → `host_vars/<host>` → `vars` playu → `vars` roli → `set_fact` → `-e`. Wniosek praktyczny: wartość do zmiany z inwentarza trafia do `defaults`; `vars` roli i `set_fact` to miejsca, z których nie da się jej już ruszyć bez `-e`. Pomiar we wzorcu: `host_vars/web2.yml` ustawia `usluga_port: 8081`, `web1` ma domyślne `8080`, `-e usluga_port=9999` przebija oba.

Prefiks nazwy roli w zmiennych (`usluga_port`, nie `port`) chroni przed kolizją zmiennych między rolami; `ansible-lint` wymusza to regułą `var-naming[no-role-prefix]`.

## Szablony Jinja: co działa, co psuje idempotencję

```jinja
{% for adres in usluga_upstreamy | sort %}
upstream={{ adres }}
{% endfor %}
```

- **Stabilna kolejność:** `| sort` dla list i `| dictsort` dla słowników. Kolejność ze słownika bywa zmienna → diff w każdym przebiegu.
- **Brak czasu i losowości** w treści; data wdrożenia jako parametr.
- **Zmienna obowiązkowa:** `{{ usluga_port | mandatory }}` albo `argument_specs` z `required: true`; wartość domyślna `default('x')` maskuje literówkę w nazwie zmiennej.
- **Komentarz zarządzania** na górze pliku (`{# ... #}` nie trafia do wyniku; wiersz `# Plik zarządzany przez Ansible` tak) ostrzega przed ręczną edycją.
- **Sprawdzenie przed zapisem:** `validate: nginx -t -c %s`. Przy błędzie plik docelowy zostaje nietknięty (pomiar: komunikat `failed to validate`).
- Jinja w YAML: wartość zaczynająca się od `{{` w cudzysłowie, inaczej błąd składni.

## Tagi

- Tag na zadaniu/roli: `tags: [konfiguracja]`; wybór: `--tags konfiguracja`, wykluczenie: `--skip-tags sekrety`.
- `--list-tags` zawsze pokazuje też `always` (zadania wykonywane zawsze, np. walidacja argumentów roli). Nie nadawaj `always` zadaniom zmieniającym stan.
- Rola z tagiem w `site.yml` dziedziczy go na wszystkie zadania; tag na zadaniu doprecyzowuje.
- Tagi to filtr, nie architektura: przebieg z `--tags` pomija zadania, od których inne zależą (zmienne z `register`). Gdy zadanie zależy od innego, nadaj im wspólny tag.

## Inwentarz

- `ansible_connection=local` tylko w celu próbnym; hosty prawdziwe łączą się przez SSH (`ansible_host`, `ansible_user`, klucz w agencie lub `ansible_ssh_private_key_file`).
- `ansible-inventory -i hosty.ini --graph` (grupy) i `--host web2` (zmienne po scaleniu) przed pierwszym uruchomieniem; błąd w priorytecie zmiennych widać tu, nie w trakcie wdrożenia.
- Grupy według roli (`web`, `baza`) i środowiska (`produkcja`) są ortogonalne: host należy do kilku. Zmienne środowiska w `group_vars/produkcja/`, roli w `group_vars/web/`.
- Zawężenie: `--limit web1`, `--limit 'web:!web2'`. Pusty wynik zawężenia kończy się kodem 1; pusty `hosts:` w playu kodem 0 (patrz `common-agent-mistakes.md`, punkt 8).

## Kontrakt zmiennych roli

`meta/argument_specs.yml` (wzór w projekcie) sprawdza typ, `choices` i obecność przed pierwszym zadaniem. Zła wartość daje czytelny błąd i zero zmian na hoście. Zadanie weryfikujące widać w `--list-tasks` jako „Validating arguments against arg spec”.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ansible-playbook` · danaco-id-0245 · plik `references/roles-and-structure.md`
