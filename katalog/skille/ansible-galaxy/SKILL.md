---
name: ansible-galaxy
description: "Zarządza rolami i kolekcjami Ansible: lista zainstalowanych kolekcji, instalacja z Galaxy, pliku requirements.yml albo archiwum .tar.gz do katalogu projektu (-p), szkielet nowej roli i kolekcji (init), budowa archiwum kolekcji (build). Używaj zawsze, gdy playbook potrzebuje modułu spoza community.general i ansible.windows (np. community.crypto, community.docker, community.postgresql), gdy projekt ma requirements.yml, gdy trzeba założyć nową rolę albo spakować własną kolekcję, także gdy Ansible zgłasza „couldn't resolve module/action”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0243
  program: ansible-galaxy
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "ansible-core 2.21.4"
---

# ansible-galaxy

Instaluje i tworzy role oraz kolekcje Ansible. Kolekcje wbudowane w środowisko są tylko do
odczytu, więc każda dodatkowa kolekcja trafia do katalogu projektu i musi zostać dopisana do
ścieżki kolekcji, inaczej `ansible-playbook` jej nie zobaczy.

## 1. Kiedy `ansible-galaxy`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| brakujący moduł, zależności z `requirements.yml` | `ansible-galaxy collection install -p` |
| szkielet roli albo kolekcji | `ansible-galaxy role init`, `collection init` |
| opis modułu już zainstalowanej kolekcji | `ansible-doc` |

## 2. Stan na serwerze

```
# /danaco-nexus/danaco-programs/web/python-przegladarka/srodowisko/kolekcje/ansible_collections
ansible.windows                          3.8.0
community.general                        13.4.0
community.library_inventory_filtering_v1 1.1.5
```

Katalog należy do `root` (tylko do odczytu). Galaxy jest osiągalne: `community.crypto` 3.5.0
pobrało się 10.10.2026 w 15 s.

## 3. Polecenia

| Polecenie | Działanie |
|---|---|
| `collection list` | zainstalowane kolekcje (wynik idzie na stderr: dopisz `2>&1`) |
| `collection install NAZWA[:WERSJA] -p ./kolekcje` | instalacja do projektu |
| `collection install -r requirements.yml -p ./kolekcje` | zależności projektu |
| `collection install plik.tar.gz -p ./kolekcje` | instalacja offline z archiwum |
| `collection init przestrzen.nazwa` / `collection build KATALOG` | nowa kolekcja i jej archiwum |
| `role init nazwa` | szkielet roli (`tasks`, `handlers`, `defaults`, `vars`, `templates`, `meta`, `tests`) |
| `role install -r requirements.yml -p ./role` | role z Galaxy albo gita |

## 4. Zasady

1. **Zawsze `-p`.** Bez niego instalacja idzie do kolekcji wbudowanych i kończy się błędem
   uprawnień, kod 250.
2. **Dopisz katalog do ścieżki**: `ANSIBLE_COLLECTIONS_PATH=./kolekcje:$ANSIBLE_COLLECTIONS_PATH`
   albo w `ansible.cfg`: `collections_path = ./kolekcje:/danaco-nexus/danaco-programs/web/python-przegladarka/srodowisko/kolekcje`.
   Ostrzeżenie `is not part of the configured Ansible collections paths` przypomina o tym kroku.
   Wyjątek: katalog `collections/` obok playbooka jest widoczny automatycznie.
3. **Wersje przypinaj** w `requirements.yml` (`version: "3.5.0"`), żeby wdrożenie było
   odtwarzalne.
4. **Zamknięty `~`**: archiwa pobierane są do `ANSIBLE_HOME/tmp` w pamięci konta; nic nie trafia
   do katalogu domowego.

## 5. Przepisy

### Przepis 1: zainstalowane kolekcje

```bash przepis
ansible-galaxy collection list 2>&1 | cat
# oczekiwane: community.general                        13.4.0
```

### Przepis 2: szkielet roli

```bash przepis
ansible-galaxy role init role_nginx 2>&1 | cat
ls role_nginx
# oczekiwane: Role role_nginx was created successfully
# oczekiwane: handlers
```

### Przepis 3: własna kolekcja offline: init, build, install do projektu

```bash przepis
ansible-galaxy collection init danaco.narzedzia > /dev/null 2>&1
ansible-galaxy collection build danaco/narzedzia 2>&1 | cat
ansible-galaxy collection install danaco-narzedzia-1.0.0.tar.gz -p ./kolekcje 2>&1 | tail -1
ANSIBLE_COLLECTIONS_PATH=./kolekcje:$ANSIBLE_COLLECTIONS_PATH ansible-galaxy collection list 2>&1 | grep danaco
# oczekiwane: danaco.narzedzia:1.0.0 was installed successfully
# oczekiwane: danaco.narzedzia 1.0.0
```

### Przepis 4: instalacja bez -p jest odrzucana

```bash przepis
ansible-galaxy collection init danaco.proba > /dev/null 2>&1
ansible-galaxy collection build danaco/proba > /dev/null 2>&1
ansible-galaxy collection install danaco-proba-1.0.0.tar.gz > wynik.txt 2>&1 || echo "kod wyjścia $?"
# oczekiwane: kod wyjścia 250
```

### Przepis 5: kolekcja z Galaxy według requirements.yml

```bash przepis
# limit: 240
printf 'collections:\n  - name: community.crypto\n    version: "3.5.0"\n' > requirements.yml
ansible-galaxy collection install -r requirements.yml -p ./kolekcje 2>&1 | tail -1
# oczekiwane: community.crypto:3.5.0 was installed successfully
```

## 6. Powiązane programy

`ansible-doc` (opis modułów nowej kolekcji: `ANSIBLE_COLLECTIONS_PATH=./kolekcje:… ansible-doc -l
community.crypto`), `ansible-playbook`, `ansible-config` (`collections_path`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ansible-galaxy` · danaco-id-0243 · plik `SKILL.md`
