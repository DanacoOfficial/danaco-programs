---
name: ansible-config
description: "Pokazuje i sprawdza konfigurację Ansible 2.21: ustawienia różne od domyślnych z ich źródłem (dump --only-changed: ansible.cfg albo zmienna ANSIBLE_*), opis wszystkich opcji (list), wzorcowy ansible.cfg z komentarzami (init --disabled), kontrolę pliku i zmiennych (validate). Używaj zawsze, gdy Ansible zachowuje się inaczej niż oczekiwano, trzeba ustalić, który ansible.cfg działa, przygotować ansible.cfg projektu albo sprawdzić literówkę w konfiguracji, także gdy użytkownik pyta tylko „skąd Ansible bierze to ustawienie”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0241
  program: ansible-config
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "ansible-core 2.21.4"
---

# ansible-config

Ansible bierze ustawienia z czterech miejsc, w kolejności rosnącego pierwszeństwa: wartości
domyślne, plik `ansible.cfg`, zmienne środowiskowe `ANSIBLE_*`, opcje wiersza poleceń.
`ansible-config` pokazuje wynik tego scalenia i wskazuje źródło każdej wartości.

## 1. Kiedy `ansible-config`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| skąd pochodzi ustawienie, który `ansible.cfg` działa | `ansible-config dump --only-changed` |
| zmienne hostów i grup | `ansible-inventory --host` |
| parametry modułu | `ansible-doc` |

## 2. Podpolecenia

| Podpolecenie | Działanie |
|---|---|
| `dump --only-changed` | ustawienia różne od domyślnych ze źródłem w nawiasie |
| `dump` | wszystkie ustawienia (długie) |
| `list` | opis wszystkich opcji (215 w 2.21.4), z nazwą zmiennej i klucza `ansible.cfg` |
| `view` | treść aktywnego pliku `ansible.cfg` |
| `init --disabled` | wzorcowy `ansible.cfg` z wszystkimi opcjami zakomentowanymi (`-t all`: także wtyczki) |
| `validate` | kontrola nieznanych kluczy w pliku i zmiennych; `-t` dołącza opcje wtyczek |

## 3. Stan na tym serwerze

Bez pliku w projekcie `dump --only-changed` pokazuje tylko zmienne ustawione przez nakładkę:

```
ANSIBLE_HOME(env: ANSIBLE_HOME) = /danaco-nexus/danaco-cache/konta/<konto>/ansible
COLLECTIONS_PATHS(env: ANSIBLE_COLLECTIONS_PATH) = ['/danaco-nexus/danaco-programs/web/python-przegladarka/srodowisko/kolekcje']
CONFIG_FILE() = None
```

To nie są błędy projektu: nakładka przenosi stan Ansible z zamkniętego `~` do pamięci konta.

## 4. Kolejność szukania `ansible.cfg`

`ANSIBLE_CONFIG` (ścieżka pliku), `./ansible.cfg` w bieżącym katalogu, `~/.ansible.cfg`,
`/etc/ansible/ansible.cfg`. Wygrywa pierwszy znaleziony, pliki się nie scalają. Plik w katalogu
zapisywalnym dla wszystkich (prawa 777) jest pomijany z ostrzeżeniem, dlatego `ansible.cfg`
projektu trzymaj w katalogu o prawach 0755 albo 0775.

## 5. Przepisy

### Przepis 1: źródło ustawień z ansible.cfg projektu

```bash przepis
printf '[defaults]\ninventory = ./hosty.ini\nforks = 10\n' > ansible.cfg
ansible-config dump --only-changed 2>&1 | cat
# oczekiwane: DEFAULT_FORKS(
# oczekiwane: ansible.cfg) = 10
```

### Przepis 2: wzorcowy ansible.cfg

```bash przepis
ansible-config init --disabled > ansible.cfg 2>/dev/null
head -1 ansible.cfg
grep -c '^;' ansible.cfg
# oczekiwane: [defaults]
```

### Przepis 3: wykrycie literówki w pliku

```bash przepis
printf '[defaults]\nforsk = 10\n' > zly.cfg
ANSIBLE_CONFIG=zly.cfg ansible-config validate > wynik.txt 2>&1 || echo "kod wyjścia $?"
cat wynik.txt
# oczekiwane: kod wyjścia 1
# oczekiwane: Found unknown key 'forsk'
```

### Przepis 4: poprawna konfiguracja i opis opcji

```bash przepis
printf '[defaults]\nforks = 10\n' > ansible.cfg
ansible-config validate 2>&1 | cat
ansible-config list 2>/dev/null | grep -A3 '^DEFAULT_FORKS:' | head -4
# oczekiwane: All configurations seem valid!
# oczekiwane: DEFAULT_FORKS:
```

### Przepis 5: zmienna środowiskowa ma pierwszeństwo przed plikiem

```bash przepis
printf '[defaults]\nforks = 10\n' > ansible.cfg
ANSIBLE_FORKS=3 ansible-config dump --only-changed 2>&1 | grep DEFAULT_FORKS
# oczekiwane: DEFAULT_FORKS(env: ANSIBLE_FORKS) = 3
```

## 6. Powiązane programy

`ansible`, `ansible-playbook`, `ansible-inventory`, `ansible-doc`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ansible-config` · danaco-id-0241 · plik `SKILL.md`
