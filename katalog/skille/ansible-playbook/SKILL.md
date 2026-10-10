---
name: ansible-playbook
description: "Wykonuje playbooki Ansible (ansible-core 2.21.4): powtarzalna konfiguracja serwerów i wdrożenia na wielu hostach przez SSH, z suchą próbą --check --diff, kontrolą składni, tagami, ograniczeniem do hostów, handlerami i sekretami z ansible-vault. Używaj zawsze, gdy zadanie mówi o playbooku, roli, wdrożeniu na kilka serwerów, konfiguracji jako kodzie, sprawdzeniu co zmieni się na serwerze przed wykonaniem, idempotencji albo wdrożeniu falami, także gdy użytkownik nie wymienia Ansible, a chce odtwarzalnej konfiguracji serwera."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0245
  program: ansible-playbook
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "ansible-core 2.21.4"
---

# ansible-playbook

Uruchamia playbook: listę playów (grupa hostów + zadania), z których każde wywołuje jeden moduł.
Moduły są idempotentne, więc drugi przebieg na doprowadzonym stanie raportuje `changed=0`.
Ta właściwość i sucha próba `--check --diff` są powodem, dla którego konfigurację serwerów
zapisuje się jako playbook, a nie jako skrypt powłoki.

## 1. Kiedy `ansible-playbook`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| odtwarzalna konfiguracja, wdrożenie, wiele kroków | `ansible-playbook` |
| jedno sprawdzenie na wielu hostach | `ansible` (ad hoc) |
| kto jest w grupie, jakie zmienne dostanie host | `ansible-inventory` |
| parametry modułu do zadania | `ansible-doc -s MODUŁ` |
| sekrety w zmiennych | `ansible-vault` |
| infrastruktura w chmurze (maszyny, DNS, sieci) | `tofu` |

## 2. Instalacja na serwerze

ansible-core 2.21.4 w środowisku `/danaco-nexus/danaco-programs/web/python-przegladarka/srodowisko`,
nakładka `/danaco-nexus/danaco-programs/bin/ansible-playbook`. Nakładka ustawia `ANSIBLE_HOME`
w `/danaco-nexus/danaco-cache/konta/<konto>/ansible` i `remote_tmp` w `/tmp/.ansible-<użytkownik>`,
bo `~` jest zamknięty do zapisu. Kolekcje wbudowane: `community.general` 13.4.0,
`ansible.windows` 3.8.0 (bez `pywinrm`, więc hostów Windows nie obsłużysz).

## 3. Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `-i hosty.ini` | inwentarz (zawsze jawnie; `/etc/ansible/hosts` nie istnieje) |
| `--syntax-check` | tylko składnia YAML i Jinja2, bez połączeń |
| `--list-tasks`, `--list-hosts`, `--list-tags` | co zostanie wykonane i gdzie |
| `-C` / `--check`, `-D` / `--diff` | sucha próba z różnicami plików |
| `-l`, `--limit` | zawężenie do hosta albo grupy |
| `-t`, `--tags` / `--skip-tags` | tylko wybrane zadania |
| `-e` | zmienne dodatkowe (najwyższy priorytet) |
| `-b` | `sudo` na celu |
| `--vault-password-file`, `--vault-id` | odszyfrowanie zmiennych z Vault |
| `--start-at-task` | wznowienie od zadania o tej nazwie |
| `-f N` | równoległość (domyślnie 5) |
| `-v` … `-vvvv` | szczegóły; `-vvvv` pokazuje połączenie SSH |

## 4. Zasady pracy

1. **Wyjście blokujące:** w sesji agenta zawsze `2>&1 | cat` albo zapis do pliku, inaczej
   `Non-blocking file handles detected`.
2. **Kolejność przed produkcją:** `--syntax-check`, `--list-tasks`, `--check --diff`, uruchomienie
   z `--limit` na jednym hoście, potem reszta. Skrypt `scripts/bramki-przed-wdrozeniem.sh`
   wykonuje pierwsze trzy kroki i sprawdza idempotencję.
3. **`gather_facts: false`**, gdy zadania nie używają faktów: oszczędza kilka sekund na host.
4. **Odczyty w `--check`:** `changed_when: false` i `check_mode: false`, inaczej zadanie jest
   pomijane, a jego wynik pusty.
5. **Stan efektywny, nie tekst pliku:** audytuj `sshd -T`, `systemctl show`, `sysctl -n`.
6. **Kod wyjścia:** `0` sukces, `2` błąd zadania albo nieznana opcja, `4` host nieosiągalny
   albo błąd składni playbooka. W potoku z `| cat` kod jest kodem `cat`; w skryptach zapisuj wynik do pliku.

## 5. Przepisy

Przepisy używają inwentarza lokalnego z `assets/hosty.ini` (`ansible_connection=local`, bez SSH).

### Przepis 1: składnia i lista zadań

```bash przepis
cp "$SKILL_DIR"/assets/site.yml "$SKILL_DIR"/assets/hosty.ini .
ansible-playbook -i hosty.ini site.yml --syntax-check 2>&1 | cat
ansible-playbook -i hosty.ini site.yml --list-tasks 2>&1 | cat
# oczekiwane: playbook: site.yml
# oczekiwane: TAGS: [konfiguracja]
```

### Przepis 2: idempotencja (drugi przebieg bez zmian, handler tylko raz)

```bash przepis
cp "$SKILL_DIR"/assets/site.yml "$SKILL_DIR"/assets/hosty.ini .
ansible-playbook -i hosty.ini site.yml 2>&1 | grep -E 'handler:|web1 +:'
ansible-playbook -i hosty.ini site.yml 2>&1 | grep -E 'web1 +:'
# oczekiwane: handler: konfiguracja zmieniona
# oczekiwane: ok=3    changed=0
```

### Przepis 3: sucha próba z różnicami nie zmienia pliku

```bash przepis
cp "$SKILL_DIR"/assets/site.yml "$SKILL_DIR"/assets/hosty.ini .
echo 'port=1' > app.conf
ansible-playbook -i hosty.ini site.yml --check --diff 2>&1 | grep -E '^[-+]port'
cat app.conf
# oczekiwane: +port=8080
# oczekiwane: port=1
```

### Przepis 4: tagi, limit i zmienne dodatkowe

```bash przepis
cp "$SKILL_DIR"/assets/site.yml "$SKILL_DIR"/assets/hosty.ini .
ansible-playbook -i hosty.ini site.yml --tags konfiguracja --limit web1 -e port_aplikacji=9090 2>&1 | grep -E 'web1 +:'
cat app.conf
# oczekiwane: port=9090
```

### Przepis 5: bramki przed wdrożeniem

```bash przepis
cp "$SKILL_DIR"/assets/site.yml "$SKILL_DIR"/assets/hosty.ini .
bash "$SKILL_DIR"/scripts/bramki-przed-wdrozeniem.sh hosty.ini site.yml --idempotencja
# oczekiwane: BRAMKA idempotencja: OK
```

### Przepis 6: zmienna z Vault w playbooku

```bash przepis
printf 'haslo-proby\n' > .haslo-vault
printf 'Tajne-Haslo' | ansible-vault encrypt_string --vault-password-file .haslo-vault --stdin-name haslo_bazy > sekrety.yml 2>&1
cat > p.yml <<'EOF'
- hosts: localhost
  gather_facts: false
  vars_files: [sekrety.yml]
  tasks:
    - ansible.builtin.debug: {msg: "dlugosc sekretu {{ haslo_bazy | length }}"}
EOF
ansible-playbook -i localhost, -c local -e ansible_python_interpreter=auto_silent p.yml --vault-password-file .haslo-vault 2>&1 | grep dlugosc
# oczekiwane: dlugosc sekretu 11
```

### Przepis 7: wdrożenie na serwerach Danaco

```bash przepis-bez-uruchomienia
# powód: wymaga SSH do serwerów Danaco i zmienia ich stan
ansible-playbook -i inv.ini site.yml --check --diff --limit danaco-server 2>&1 | tee check.log
ansible-playbook -i inv.ini site.yml --limit danaco-server 2>&1 | tee wdrozenie.log
```

## 6. Pliki paczki

- `assets/site.yml` — wzorcowy playbook (szablon pliku, handler, tagi, odczyt przy `--check`);
  kopiuj jako punkt wyjścia nowego playbooka.
- `assets/hosty.ini` — inwentarz próbny z wykonaniem lokalnym; do prób bez SSH.
- `scripts/bramki-przed-wdrozeniem.sh` — składnia, lista zadań, `--check --diff` i opcjonalnie
  idempotencja; uruchamiaj przed każdym wdrożeniem na produkcji.
- `references/wzorce-produkcyjne.md` — wdrożenie falami (`serial`), `block`/`rescue`, handlery,
  `become`, sekrety, `ansible.cfg`; czytaj, gdy playbook idzie na prawdziwe serwery.

## 7. Powiązane programy

`ansible` (ad hoc), `ansible-inventory`, `ansible-vault`, `ansible-doc`, `ansible-galaxy`
(role i kolekcje), `ansible-config`, `tofu` (infrastruktura), `ssh`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ansible-playbook` · danaco-id-0245 · plik `SKILL.md`
