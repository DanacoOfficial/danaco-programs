---
name: ansible-doc
description: "Dokumentacja wtyczek Ansible 2.21 bez internetu: opis, parametry, wartości zwracane i przykłady modułu, gotowy szkielet zadania do playbooka (-s), lista 717 modułów z ansible.builtin, community.general i ansible.windows (-l), a także wtyczki lookup, filter, inventory i słowa kluczowe playbooków (-t), wynik w JSON (-j). Używaj zawsze przed napisaniem zadania w playbooku, gdy trzeba sprawdzić nazwę parametru modułu, znaleźć moduł do czynności (np. ini_file, timezone, ufw), poznać filtr Jinja2 albo lookup, także gdy użytkownik pyta tylko „jak w Ansible zrobić …”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0242
  program: ansible-doc
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "ansible-core 2.21.4"
---

# ansible-doc

Czyta dokumentację wbudowaną w kod wtyczek zainstalowanych kolekcji, więc zawsze odpowiada
wersjom na tym serwerze (ansible-core 2.21.4, `community.general` 13.4.0, `ansible.windows`
3.8.0). Dokumentacja w internecie może opisywać nowsze parametry, których tu nie ma.

## 1. Kiedy `ansible-doc`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| parametry i przykłady modułu, filtra, lookupu | `ansible-doc` |
| instalacja brakującej kolekcji | `ansible-galaxy collection install -p` |
| ustawienia Ansible (`ansible.cfg`) | `ansible-config list` |

## 2. Opcje

| Wywołanie | Wynik |
|---|---|
| `ansible-doc MODUŁ` | pełny opis: parametry, uwagi, przykłady, wartości zwracane |
| `ansible-doc -s MODUŁ` | szkielet zadania YAML z komentarzami parametrów |
| `ansible-doc -l [KOLEKCJA]` | lista modułów (717 razem; `ansible.builtin` 71, `community.general` 578) |
| `ansible-doc -t TYP -l` | inne wtyczki: `lookup` (60), `filter` (165), `inventory`, `callback`, `become`, `keyword` |
| `ansible-doc -j MODUŁ` | dokumentacja jako JSON (do przetwarzania) |
| `ansible-doc -F` | nazwa wtyczki i plik źródłowy |

Podawaj pełną nazwę FQCN (`community.general.ini_file`). Krótka nazwa (`copy`) działa dla
`ansible.builtin`, ale w playbookach pisz pełną: jest jednoznaczna i wymagana przez `ansible-lint`.

## 3. Zasady

1. Najpierw szukaj w liście: `ansible-doc -l | grep -i SŁOWO`. Moduły Windows
   (`ansible.windows.*`) są opisane, ale nie zadziałają (brak `pywinrm`).
2. Parametr z dokumentacji internetowej sprawdź tu (`ansible-doc -j … | python3 -c …`), zanim
   użyjesz go w playbooku.
3. W sesji agenta przekieruj stderr (`2>/dev/null` albo `2>&1 | cat`): Ansible wymaga
   blokującego wyjścia.

## 4. Przepisy

### Przepis 1: szkielet zadania

```bash przepis
ansible-doc -s ansible.builtin.lineinfile 2>/dev/null | head -3
# oczekiwane: lineinfile:
```

### Przepis 2: znalezienie modułu do czynności

```bash przepis
ansible-doc -l 2>/dev/null | grep -E '^community.general.(ini_file|timezone|ufw) '
# oczekiwane: community.general.ini_file
# oczekiwane: community.general.ufw
```

### Przepis 3: parametry modułu w JSON

```bash przepis
ansible-doc -j ansible.builtin.copy 2>/dev/null | python3 -c 'import json,sys; o=json.load(sys.stdin)["ansible.builtin.copy"]["doc"]["options"]; print(sorted(o)[:6]); print("backup:", o["backup"]["default"])'
# oczekiwane: backup: False
```

### Przepis 4: filtry i lookupy Jinja2

```bash przepis
ansible-doc -t filter -l 2>/dev/null | grep -c .
ansible-doc -t lookup ansible.builtin.env 2>/dev/null | head -3
# oczekiwane: ansible.builtin.env
```

### Przepis 5: liczba modułów w kolekcji

```bash przepis
ansible-doc -l ansible.builtin 2>/dev/null | wc -l
# oczekiwane: 71
```

## 5. Powiązane programy

`ansible-playbook`, `ansible`, `ansible-galaxy` (kolekcje), `ansible-config` (ustawienia).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ansible-doc` · danaco-id-0242 · plik `SKILL.md`
