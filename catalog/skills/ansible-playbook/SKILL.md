---
name: ansible-playbook
description: "Trening pracy z Ansible (ansible-core 2.21.4): playbooki i role, które są powtarzalne, sprawdzone przed zmianą i bez wycieku sekretów. Uczy pętli: cel próbny, ansible-lint, --check --diff, pomiar idempotencji (drugi przebieg changed=0), wdrożenie od jednego hosta. Używaj zawsze, gdy zadanie mówi o playbooku, roli, inwentarzu, szablonie Jinja, handlerze, tagach, wdrożeniu na kilka serwerów, konfiguracji jako kodzie, podglądzie zmian przed wykonaniem, sekretach w playbooku albo wdrożeniu falami, także gdy użytkownik nie wymienia Ansible, a chce odtwarzalnej konfiguracji serwera zamiast ręcznych poleceń."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0245
  program: ansible-playbook
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "ansible-core 2.21.4"
---

# ansible-playbook

Playbook jest wart tyle, ile da się o nim udowodnić przed uruchomieniem na serwerze: że składnia i
styl są poprawne (lint), że zmienia to, co zamierzono (`--check --diff`), że drugi przebieg nic nie
zmienia (idempotencja) i że nie wypisuje sekretów. Model pisze playbook z głowy i zwykle pomija każdy
z tych dowodów; ta paczka uczy pętli, w której każdy z nich jest zmierzony liczbą.

## 1. Kiedy ten program, a kiedy inny

| Zadanie | Wybór |
|---|---|
| odtwarzalna konfiguracja, wdrożenie, wiele kroków | `ansible-playbook` |
| jedno sprawdzenie na wielu hostach | `ansible` (ad hoc) |
| kto jest w grupie, jakie zmienne dostanie host | `ansible-inventory` |
| parametry modułu do zadania | `ansible-doc -s MODUŁ` |
| sekrety w zmiennych | `ansible-vault` (`references/secrets.md`) |
| maszyny, sieć, DNS w chmurze | `tofu` |
| aplikacja w kontenerze za Caddy | paczki `docker` i `caddy`; tu tylko wdrożenie plików i uruchomienie (`references/integrations.md`) |

## 2. Instalacja na serwerze

ansible-core 2.21.4 w środowisku `/danaco-nexus/danaco-programs/web/python-przegladarka/srodowisko`,
nakładka `/danaco-nexus/danaco-programs/bin/ansible-playbook` ustawia `ANSIBLE_HOME` w
`/danaco-nexus/danaco-cache/accounts/<konto>/ansible` i `remote_tmp` w `/tmp/.ansible-<użytkownik>`
(`~` jest zamknięty do zapisu). Kolekcje: `community.general` 13.4.0, `ansible.windows` 3.8.0 (bez
`pywinrm` hostów Windows nie obsłużysz). `ansible-lint` jest poleceniem katalogu (nakładka `bin/ansible-lint`, od 12.10.2026); `scripts/lint.sh`
woła go z profilem `production` (`references/ansible-lint.md`).

## 3. Myślenie o zadaniu: pętla jakości

1. **Stan, nie czynność.** „Plik ma treść T, tryb 0644, usługa działa” — nie „uruchom skrypt”.
2. **Cel próbny najpierw.** `localhost` z `connection: local` w `$TMPDIR`, katalog `korzen` zamiast `/`.
3. **Rola, nie długi play.** Wzór: `assets/projekt/` (lint `production` bez naruszeń, przebieg 2 `changed=0`).
4. **Pięć kontroli, w tej kolejności:** `--syntax-check` → `scripts/lint.sh` → `--check --diff` →
   `scripts/mierz-idempotencje.sh` → `scripts/zgodnosc-check.sh`.
5. **Sekret zmierzony:** `grep -c` wartości w `-v --diff` i `--check --diff` = 0.
6. **Serwer docelowy od jednego hosta:** `--check --diff --limit H`, potem `--limit H`, potem grupa z `serial`.

Błąd typowy modelu: playbook „wygląda dobrze”, bo przeszedł `--syntax-check` albo lint. Pomiar:
trzy zadania `shell`/`command` miały przebieg 2 `changed=3`, a lint zgłosił tylko `no-changed-when`.
Lint ocenia kształt kodu, idempotencję ocenia wyłącznie drugi przebieg.

## 4. Progi (szczegóły: `references/quality-criteria.md`)

| Miara | Próg |
|---|---|
| `ansible-lint` profil `production` | 0 naruszeń |
| przebieg 2 | `changed=0` na każdym hoście |
| `--check` kontra rzeczywistość | równa liczba `changed` |
| wartość sekretu w wyjściu | 0 trafień |
| prawa plików z sekretem | 0600 (katalog 0700) |

## 5. Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `-i hosty.ini` | inwentarz (jawnie albo `inventory =` w `ansible.cfg`; bez niego tylko niejawny localhost) |
| `--syntax-check` | tylko składnia YAML i Jinja2, bez połączeń |
| `--list-tasks`, `--list-hosts`, `--list-tags` | co zostanie wykonane i gdzie |
| `-C` / `--check`, `-D` / `--diff` | sucha próba z różnicami plików |
| `-l`, `--limit` | zawężenie do hosta albo grupy (pusty wynik: kod 1) |
| `-t`, `--tags` / `--skip-tags` | tylko wybrane zadania |
| `-e` | zmienne dodatkowe (najwyższy priorytet) |
| `-b` | `sudo` na celu |
| `--vault-password-file`, `--vault-id` | odszyfrowanie zmiennych z Vault |
| `--start-at-task`, `--force-handlers` | wznowienie od zadania; handlery mimo późniejszego błędu |
| `-f N` | równoległość (domyślnie 5) |
| `-v` … `-vvvv` | szczegóły; `-vvvv` pokazuje połączenie SSH |

## 6. Zasady pracy

1. **Wyjście blokujące:** w sesji agenta `2>&1 | cat` albo zapis do pliku, inaczej `Non-blocking file handles detected`.
2. **`gather_facts: false`**, gdy zadania nie używają faktów.
3. **Odczyty w `--check`:** `changed_when: false` i `check_mode: false`, inaczej zadanie jest pomijane.
4. **Moduł zamiast `shell`;** gdy `command` jest konieczne — `creates`/`removes` albo `changed_when`.
5. **Handler zamiast restartu** jako zwykłego zadania.
6. **Sekret:** `no_log: true` i `diff: false`; w `debug` tylko `| length`.
7. **Stan efektywny, nie tekst pliku:** audytuj `sshd -T`, `systemctl show`, `sysctl -n`.
8. **Kod wyjścia:** `0` sukces, `2` błąd zadania albo nieznana opcja, `4` host nieosiągalny albo błąd składni;
   `hosts:` bez dopasowania kończy się kodem `0` (`references/common-agent-mistakes.md`, punkt 8). W potoku
   `| cat` kod jest kodem `cat`.
9. **Próby wyłącznie lokalne:** nie łącz się z serwerami Danaco; procesy próbne zatrzymuj po PID albo `trap`.

## 7. Przepisy

Przepisy używają inwentarza lokalnego (`ansible_connection=local`, bez SSH) i kopiują pliki z `assets/`.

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

### Przepis 5: kontrole przed wdrożeniem

```bash przepis
cp "$SKILL_DIR"/assets/site.yml "$SKILL_DIR"/assets/hosty.ini .
bash "$SKILL_DIR"/scripts/kontrole-przed-wdrozeniem.sh hosty.ini site.yml --idempotencja
# oczekiwane: KONTROLA idempotencja: OK
```

### Przepis 6: zmienna z Vault w playbooku

```bash przepis
printf 'haslo-proby\n' > .haslo-vault
printf 'Tajne-Haslo' | ansible-vault encrypt_string --vault-password-file .haslo-vault --stdin-name haslo_bazy > sekrety.yml 2>&1
cat > p.yml <<'YAML'
- hosts: localhost
  gather_facts: false
  vars_files: [sekrety.yml]
  tasks:
    - ansible.builtin.debug: {msg: "dlugosc sekretu {{ haslo_bazy | length }}"}
YAML
ansible-playbook -i localhost, -c local -e ansible_python_interpreter=auto_silent p.yml --vault-password-file .haslo-vault 2>&1 | grep dlugosc
# oczekiwane: dlugosc sekretu 11
```

### Przepis 7: wzorcowy projekt z rolą, pomiar idempotencji

```bash przepis
cp -r "$SKILL_DIR"/assets/projekt/. .
printf 'sekret-proby-k4\n' > .sekret-proby && chmod 600 .sekret-proby
bash "$SKILL_DIR"/scripts/mierz-idempotencje.sh site.yml
find cel -path '*sekrety*' -type f -printf '%m\n' | sort -u
# oczekiwane: web1 ok=6 changed=4
# oczekiwane: web1 ok=5 changed=0
# oczekiwane: IDEMPOTENCJA: OK (changed=0)
# oczekiwane: 600
```

### Przepis 8: błąd idempotencji, który pokazuje tylko pomiar

```bash przepis
cp "$SKILL_DIR"/assets/nieidempotentny.yml "$SKILL_DIR"/assets/idempotentny.yml .
bash "$SKILL_DIR"/scripts/mierz-idempotencje.sh nieidempotentny.yml -i localhost, || true
bash "$SKILL_DIR"/scripts/mierz-idempotencje.sh idempotentny.yml -i localhost,
# oczekiwane: TASK [Znacznik czasu]
# oczekiwane: IDEMPOTENCJA: BŁĄD (changed=3)
# oczekiwane: IDEMPOTENCJA: OK (changed=0)
```

### Przepis 9: sekret w różnicach i jego ukrycie

```bash przepis
printf 'WARTOSC-PROBY-K4\n' > .s && chmod 600 .s
for wariant in bez-ochrony z-ochrona; do
  if [ "$wariant" = z-ochrona ]; then ochrona='no_log: true
      diff: false'; else ochrona='tags: [jawny]'; fi
  cat > "$wariant.yml" <<YAML
- hosts: localhost
  connection: local
  gather_facts: false
  tasks:
    - name: Sekret w pliku
      ansible.builtin.copy:
        content: "{{ lookup('ansible.builtin.file', '.s') }}"
        dest: "{{ playbook_dir }}/$wariant.klucz"
        mode: "0600"
      $ochrona
YAML
  echo "$wariant: $(ansible-playbook -i localhost, "$wariant.yml" --check --diff 2>&1 | grep -c WARTOSC-PROBY-K4)"
done
# oczekiwane: bez-ochrony: 1
# oczekiwane: z-ochrona: 0
```

### Przepis 10: ansible-lint w profilu production

```bash przepis
# limit: 300
cp -r "$SKILL_DIR"/assets/projekt/. .
bash "$SKILL_DIR"/scripts/lint.sh . | grep -E "^(Passed|Failed)"
cp "$SKILL_DIR"/assets/zly-lint.yml .
{ bash "$SKILL_DIR"/scripts/lint.sh zly-lint.yml || true; } | grep -E "^(Passed|Failed)"
# oczekiwane: Passed: 0 failure(s)
# oczekiwane: Failed: 18 failure(s)
```

### Przepis 11: zapowiedź --check równa rzeczywistości

```bash przepis
cp -r "$SKILL_DIR"/assets/projekt/. .
printf 's\n' > .sekret-proby && chmod 600 .sekret-proby
bash "$SKILL_DIR"/scripts/zgodnosc-check.sh site.yml
# oczekiwane: web1=4 web2=4
# oczekiwane: ZGODNOŚĆ CHECK: OK
```

### Przepis 12: wdrożenie na serwerach Danaco

```bash przepis-bez-uruchomienia
# powód: wymaga SSH do serwerów Danaco i zmienia ich stan
ansible-playbook -i inv.ini site.yml --check --diff --limit danaco-kvm-gra2 2>&1 | tee check.log
ansible-playbook -i inv.ini site.yml --limit danaco-kvm-gra2 2>&1 | tee wdrozenie.log
```

## 8. Pliki paczki

- `references/workflow.md` — od zlecenia do wdrożenia, decyzje na każdym etapie; czytaj na początku zadania.
- `references/quality-criteria.md` — progi liczbowe i lista kontrolna; czytaj przed oddaniem.
- `references/common-agent-mistakes.md` — 12 błędów modelu, zapis zły i dobry z pomiarem; czytaj po napisaniu playbooka.
- `references/idempotence-and-check.md` — naprawy zadań, które zmieniają stan w każdym przebiegu; wzorce `command`.
- `references/roles-and-structure.md` — układ projektu, priorytet zmiennych, Jinja, tagi, inwentarz, kontrakt roli.
- `references/secrets.md` — plik 0600, Vault, `no_log`/`diff: false`, zmierzone wycieki.
- `references/ansible-lint.md` — uruchomienie bez instalacji w systemie, profile, reguły i naprawy.
- `references/diagnosis.md` — objaw, przyczyna, naprawa dla komunikatów zmierzonych na serwerze.
- `references/integrations.md` — podział z paczkami `docker`, `caddy`, `ssh`, `tofu`; schemat wdrożenia aplikacji.
- `references/production-patterns.md` — wdrożenie falami (`serial`), `block`/`rescue`, handlery, `become`, `ansible.cfg`; czytaj, gdy playbook idzie na prawdziwe serwery.
- `assets/projekt/` — kompletny projekt wzorcowy (kopiuj jako punkt wyjścia nowego); pliki:
  - `assets/projekt/ansible.cfg` — ustawienia projektu (inwentarz, `roles_path`, interpreter); czytaj przy zakładaniu projektu.
  - `assets/projekt/hosty.ini` — inwentarz dwóch hostów lokalnych; wzór podziału na grupy.
  - `assets/projekt/site.yml` — play złożony wyłącznie z roli i tagu; wzór cienkiego playbooka.
  - `assets/projekt/host_vars/web2.yml` — wyjątek jednego hosta; wzór nadpisania `defaults`.
  - `assets/projekt/roles/usluga/defaults/main.yml` — wartości roli możliwe do nadpisania z inwentarza.
  - `assets/projekt/roles/usluga/tasks/main.yml` — katalogi, szablon z `validate`, sekret 0600 z `no_log`, `command` z `creates`.
  - `assets/projekt/roles/usluga/handlers/main.yml` — handler wywoływany przez `notify`.
  - `assets/projekt/roles/usluga/meta/main.yml` — opis roli dla `ansible-lint` (profil `production` go wymaga).
  - `assets/projekt/roles/usluga/meta/argument_specs.yml` — kontrakt zmiennych roli (typ, `choices`); wzór walidacji wejścia.
  - `assets/projekt/roles/usluga/templates/usluga.conf.j2` — szablon Jinja z `sort` i komentarzem zarządzania.
- `assets/site.yml`, `assets/hosty.ini` — minimalny playbook i inwentarz lokalny do prób bez SSH.
- `assets/nieidempotentny.yml`, `assets/idempotentny.yml` — ten sam cel zapisany błędnie i poprawnie; do ćwiczenia pomiaru.
- `assets/zly-lint.yml` — playbook z 18 naruszeniami `ansible-lint`, do ćwiczenia naprawy.
- `scripts/kontrole-przed-wdrozeniem.sh` — składnia, lista zadań, `--check --diff`, opcjonalnie idempotencja.
- `scripts/mierz-idempotencje.sh` — dwa przebiegi, `changed` na host, nazwy zadań winnych drugiego przebiegu.
- `scripts/zgodnosc-check.sh` — `changed` z `--check` kontra rzeczywiste.
- `scripts/lint.sh` — `ansible-lint` w profilu `production` z jednorazowego środowiska.

## 9. Powiązane programy

`ansible` (ad hoc), `ansible-inventory`, `ansible-vault`, `ansible-doc`, `ansible-galaxy`
(role i kolekcje), `ansible-config`, `tofu`, `ssh`, `docker`, `caddy`, `yamllint`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ansible-playbook` · danaco-id-0245 · plik `SKILL.md`
