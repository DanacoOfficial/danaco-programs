---
name: ansible
description: "Wykonuje jedno zadanie Ansible ad hoc (moduł albo polecenie) naraz na wielu hostach z inwentarza przez SSH, bez agenta na celu: ping, fakty systemu (setup), kopiowanie pliku, restart usługi, polecenie na grupie serwerów, sucha próba -C. Używaj zawsze, gdy trzeba szybko sprawdzić albo zmienić coś na kilku serwerach naraz (danaco-server, danaco-system, danaco-data), zebrać fakty o hostach, przetestować łączność Ansible przed playbookiem, także gdy użytkownik mówi tylko „sprawdź na wszystkich serwerach” albo „wykonaj na grupie hostów”. Powtarzalną konfigurację zapisuj jako playbook (ansible-playbook)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0240
  program: ansible
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "ansible-core 2.21.4"
---

# ansible

Polecenie `ansible` wykonuje **jeden moduł** (ad hoc) na hostach wybranych wzorcem z inwentarza.
Łączy się przez SSH (albo lokalnie przy `-c local`), kopiuje mały moduł Pythona, uruchamia go
i zwraca wynik w JSON. Na celu nie trzeba instalować żadnego agenta, wystarczy SSH i Python.

## 1. Kiedy `ansible`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| jedno sprawdzenie albo zmiana na wielu hostach naraz | `ansible` |
| powtarzalna, wieloetapowa konfiguracja, wdrożenie | `ansible-playbook` |
| podgląd hostów, grup i zmiennych inwentarza | `ansible-inventory` |
| parametry modułu, przykłady | `ansible-doc` |
| jedno polecenie na jednym serwerze | zwykłe `ssh host polecenie` |
| sekrety w zmiennych | `ansible-vault` |

## 2. Instalacja na serwerze

| Element | Wartość |
|---|---|
| wersja | ansible-core 2.21.4, Python 3.13.15, Jinja2 3.1.6 |
| nakładka | `/danaco-nexus/danaco-programs/bin/ansible` (skrypt sh) |
| środowisko | `/danaco-nexus/danaco-programs/web/python-przegladarka/srodowisko` |
| kolekcje wbudowane | `community.general` 13.4.0, `ansible.windows` 3.8.0 (tylko do odczytu) |
| `ANSIBLE_HOME` | `/danaco-nexus/danaco-cache/konta/<konto>/ansible` (ustawia nakładka) |
| `remote_tmp` | `/tmp/.ansible-<użytkownik>/tmp` na celu (ustawia nakładka) |
| plik konfiguracji | brak (`config file = None`), chyba że projekt ma `ansible.cfg` |

Nakładka przestawia katalogi stanu Ansible z zamkniętego `~` do pamięci konta, dlatego
`ansible` działa jako `admin` i `agent` bez żadnych zmiennych w sesji.

## 3. Składnia

```bash
ansible WZORZEC -i INWENTARZ -m MODUŁ -a 'ARGUMENTY' [opcje]
```

| Opcja | Znaczenie |
|---|---|
| `-i hosty.ini` / `-i 'host1,host2'` | inwentarz z pliku albo lista po przecinku (pojedynczy host też z przecinkiem) |
| `-c local` | wykonanie lokalne zamiast SSH |
| `-m` / `-a` | moduł (pełna nazwa FQCN, np. `ansible.builtin.copy`) i jego argumenty |
| `-C` / `-D` | sucha próba (`--check`) i różnice (`--diff`) |
| `-b` | `become` (sudo na celu) |
| `-l` | zawężenie (`--limit`) |
| `-f N` | liczba równoległych połączeń (domyślnie 5) |
| `-e 'zmienna=wartość'` | zmienne dodatkowe |
| `-o` | wynik w jednej linii; przestarzałe w 2.21, znika w 2.23 |

Wzorzec hostów: `all`, nazwa grupy, nazwa hosta, `web:baza` (suma), `web:&produkcja`
(część wspólna), `produkcja:!baza` (wykluczenie).

## 4. Zasady pracy na tym serwerze

1. **Wyjście blokujące.** W sesji agenta Ansible bez przekierowania stderr przerywa z
   `Non-blocking file handles detected`. Zawsze dopisuj `2>&1 | cat` albo zapisuj do pliku.
2. **Zawsze jawny inwentarz.** `/etc/ansible/hosts` nie istnieje. Bez `-i` dostępny jest tylko
   niejawny `localhost`.
3. **Serwery Danaco przez aliasy SSH.** Inwentarz podaje same aliasy (`danaco-server`,
   `danaco-system`, `danaco-data`, `danaco-web`); użytkownika i klucz bierze `~/.ssh/config`.
   Sprawdzone 10.10.2026: `danaco-server` odpowiada `pong`, `danaco-web` był nieosiągalny na
   porcie 22 (przekroczenie czasu), więc przy błędzie UNREACHABLE najpierw `ssh -o BatchMode=yes host true`.
4. **Interpreter.** Przy `-c local` Ansible wybiera `/usr/bin/python3.14` i ostrzega o wykryciu;
   `ansible_python_interpreter=auto_silent` (w inwentarzu albo `-e`) wycisza ostrzeżenie.
5. **`command` i `shell` zawsze zgłaszają CHANGED** i są pomijane przy `-C`. Do zmian używaj modułów
   idempotentnych (`copy`, `file`, `lineinfile`, `service`), a `command` tylko do odczytu.
6. **Windows (WinRM) nie zadziała:** w środowisku nie ma `pywinrm`, więc moduły `ansible.windows`
   można czytać w `ansible-doc`, ale nie wykonywać.

## 5. Przepisy

### Przepis 1: łączność (moduł ping, lokalnie)

```bash przepis
ansible all -i localhost, -c local -e ansible_python_interpreter=auto_silent -m ansible.builtin.ping 2>&1 | cat
# oczekiwane: "ping": "pong"
```

### Przepis 2: fakty systemu zawężone filtrem

```bash przepis
ansible all -i localhost, -c local -e ansible_python_interpreter=auto_silent \
  -m ansible.builtin.setup -a 'filter=ansible_distribution*' 2>&1 | cat
# oczekiwane: "ansible_distribution": "Ubuntu"
```

### Przepis 3: idempotentna zmiana pliku (drugi przebieg bez zmian)

```bash przepis
for przebieg in 1 2; do
  ansible all -i localhost, -c local -e ansible_python_interpreter=auto_silent \
    -m ansible.builtin.copy -a "content='port=8080\n' dest=$PWD/app.conf" 2>&1 | grep '"changed"'
done
# oczekiwane: "changed": false
```

### Przepis 4: sucha próba (-C) nie tworzy pliku

```bash przepis
ansible all -i localhost, -c local -e ansible_python_interpreter=auto_silent -C \
  -m ansible.builtin.file -a "path=$PWD/nowy.txt state=touch" 2>&1 | grep -o CHANGED
test -e nowy.txt || echo pliku-brak
# oczekiwane: pliku-brak
```

### Przepis 5: polecenie na grupie z inwentarza

```bash przepis
cat > hosty.ini <<'EOF'
[web]
web1 ansible_connection=local ansible_python_interpreter=auto_silent
web2 ansible_connection=local ansible_python_interpreter=auto_silent
EOF
ansible web -i hosty.ini -m ansible.builtin.command -a 'uname -s' 2>&1 | cat
# oczekiwane: web2 | CHANGED | rc=0
```

### Przepis 6: serwery Danaco (wymaga SSH)

```bash przepis-bez-uruchomienia
# powód: łączy się przez SSH z serwerami Danaco; przepis nie może zależeć od stanu sieci
printf '[serwery]\ndanaco-server\ndanaco-system\ndanaco-data\n[serwery:vars]\nansible_python_interpreter=auto_silent\n' > inv.ini
ansible serwery -i inv.ini -m ansible.builtin.ping 2>&1 | cat
ansible serwery -i inv.ini -b -m ansible.builtin.command -a 'sshd -T' 2>&1 | grep -E '^danaco|^passwordauthentication'
```

## 6. Odczyt wyniku

- `SUCCESS` — moduł wykonany, nic nie zmienił; `CHANGED` — zmienił stan (albo to `command`);
  `FAILED` — błąd modułu; `UNREACHABLE` — brak połączenia SSH.
- Kod wyjścia: `0` wszystko w porządku, `2` błąd zadania na którymś hoście, `4` host nieosiągalny.
  W potoku `| cat` kod pochodzi od `cat`; w skryptach zapisuj wynik do pliku i sprawdzaj `$?`.
- `ANSIBLE_STDOUT_CALLBACK=json` daje cały wynik jako jeden dokument JSON do dalszej obróbki.

## 7. Audyt stanu efektywnego

Sprawdzaj stan, a nie tylko tekst pliku: `sshd -T`, `systemctl show`, `sysctl -n`. Przykład z
serwerów Danaco: `lineinfile` w trybie `-C` zgłaszał zmianę w `/etc/ssh/sshd_config`, a efektywnie
`passwordauthentication no` było już ustawione plikiem w `sshd_config.d/`.

## 8. Powiązane programy

`ansible-playbook` (playbooki), `ansible-inventory` (inwentarz), `ansible-doc` (dokumentacja
modułów), `ansible-config` (konfiguracja), `ansible-vault` (sekrety), `ansible-galaxy` (kolekcje),
`ssh` (pojedynczy host).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ansible` · danaco-id-0240 · plik `SKILL.md`
