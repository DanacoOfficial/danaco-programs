---
name: ansible-inventory
description: "Pokazuje inwentarz Ansible tak, jak widzi go silnik: drzewo grup (--graph, --vars), pełny JSON, YAML albo TOML ze zmiennymi (--list), zmienne jednego hosta po scaleniu group_vars i host_vars (--host), wynik wtyczek inwentarza (constructed i inne). Używaj zawsze przed pierwszym playbookiem na nowym inwentarzu, gdy trzeba sprawdzić, które hosty należą do grupy, skąd host dostaje zmienną, dlaczego playbook nie trafia w hosta, albo wyeksportować inwentarz do JSON, także gdy użytkownik pyta tylko „jakie serwery są w grupie”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0244
  program: ansible-inventory
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "ansible-core 2.21.4"
---

# ansible-inventory

Czyta inwentarz (pliki INI i YAML, katalogi, wtyczki) razem z `group_vars/` i `host_vars/` obok
inwentarza i wypisuje wynik scalenia. Niczego nie wykonuje na hostach i nie łączy się przez SSH,
więc jest bezpieczną pierwszą kontrolą przed `ansible-playbook`.

## 1. Kiedy `ansible-inventory`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| kto jest w grupie, jakie zmienne ma host | `ansible-inventory` |
| na których hostach wykona się dany playbook | `ansible-playbook --list-hosts` |
| sprawdzenie łączności z hostami | `ansible GRUPA -m ansible.builtin.ping` |
| skąd pochodzi ustawienie Ansible (nie zmienna hosta) | `ansible-config dump --only-changed` |

## 2. Opcje

| Opcja | Wynik |
|---|---|
| `--graph [GRUPA]` | drzewo grup i hostów |
| `--graph --vars` | drzewo ze zmiennymi hostów i grup |
| `--list` | JSON w formacie skryptu inwentarza (`_meta.hostvars`) |
| `--list -y` / `--list --toml` | YAML albo TOML (biblioteka `tomli-w` doinstalowana 10.10.2026) |
| `--list --export` | postać do eksportu: zmienne grup przy grupach, nie rozpisane na hosty |
| `--list --output plik` | zapis do pliku |
| `--host HOST` | zmienne jednego hosta po scaleniu |
| `-l WZORZEC` | zawężenie |
| `--vault-password-file` | odszyfrowanie zmiennych z Vault (wynik jawny) |

Kilka źródeł: `-i hosty.ini -i grupy.yml` (scalane w kolejności podania).

## 3. Pułapki

1. **Pojedynczy host wymaga przecinka**: `-i 'web1.example.pl,'`. Bez przecinka Ansible szuka
   pliku, ostrzega `Unable to parse … as an inventory source` i zostawia tylko niejawny localhost.
2. **Nazwy zastrzeżone**: zmienna `port` (i inne słowa kluczowe playbooków) daje ostrzeżenie
   `Found variable using reserved name 'port'`; używaj nazw z przedrostkiem (`port_http`).
3. **`group_vars` i `host_vars` muszą leżeć obok pliku inwentarza** (albo obok playbooka przy
   `--playbook-dir`); w innym katalogu są pomijane bez ostrzeżenia.
4. **Sekrety**: z hasłem Vault `--list` i `--host` wypisują wartości jawnie — nie wklejaj wyniku
   do raportu ani logu.
5. **Wyjście blokujące** w sesji agenta: `2>&1 | cat` albo `--output`.

## 4. Przepisy

### Przepis 1: drzewo grup z grupą nadrzędną

```bash przepis
printf '[web]\nweb1\nweb2\n[baza]\ndb1\n[produkcja:children]\nweb\nbaza\n' > hosty.ini
ansible-inventory -i hosty.ini --graph 2>&1 | cat
# oczekiwane: |--@produkcja:
# oczekiwane: |  |  |--db1
```

### Przepis 2: zmienne hosta po scaleniu group_vars i host_vars

```bash przepis
printf '[web]\nweb1 ansible_host=10.0.0.11\n' > hosty.ini
mkdir -p group_vars host_vars
echo 'port_http: 8080' > group_vars/web.yml
echo 'rola: front' > host_vars/web1.yml
ansible-inventory -i hosty.ini --host web1 2>&1 | cat
# oczekiwane: "port_http": 8080
# oczekiwane: "rola": "front"
```

### Przepis 3: eksport do JSON i TOML

```bash przepis
printf '[web]\nweb1 ansible_host=10.0.0.11 port_http=80\n' > hosty.ini
ansible-inventory -i hosty.ini --list --output inwentarz.json 2>&1 | cat
python3 -c "import json; print(json.load(open('inwentarz.json'))['web'])"
ansible-inventory -i hosty.ini --list --toml 2>&1 | cat
# oczekiwane: {'hosts': ['web1']}
# oczekiwane: [web.hosts.web1]
```

### Przepis 4: grupy wyliczane wtyczką constructed

```bash przepis
printf '[web]\nweb1 port_http=80\nweb2 port_http=8080\n' > hosty.ini
printf 'plugin: ansible.builtin.constructed\nstrict: false\ngroups:\n  porty_uprzywilejowane: port_http | int < 1024\n' > grupy.yml
ansible-inventory -i hosty.ini -i grupy.yml --graph porty_uprzywilejowane 2>&1 | cat
# oczekiwane: |--web1
```

### Przepis 5: lista hostów po przecinku

```bash przepis
ansible-inventory -i 'a.example.pl,b.example.pl' --graph 2>&1 | cat
# oczekiwane: |  |--b.example.pl
```

## 5. Powiązane programy

`ansible-playbook` (`--list-hosts`), `ansible`, `ansible-vault`, `ansible-config`,
`ansible-doc -t inventory -l` (22 wtyczki inwentarza w zainstalowanych kolekcjach).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ansible-inventory` · danaco-id-0244 · plik `SKILL.md`
