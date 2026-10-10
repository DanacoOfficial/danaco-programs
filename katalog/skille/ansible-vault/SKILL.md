---
name: ansible-vault
description: "Szyfruje AES256 sekrety dla Ansible: całe pliki zmiennych (group_vars, host_vars) i pojedyncze wartości do YAML (encrypt_string), podgląd bez odszyfrowania na dysku (view), zmiana hasła (rekey), kilka sejfów z etykietami (--vault-id). Używaj zawsze, gdy w playbooku albo repozytorium konfiguracji pojawia się hasło, token, klucz API lub dane dostępowe, gdy trzeba zaszyfrować albo odczytać plik z nagłówkiem $ANSIBLE_VAULT, zmienić hasło sejfu albo rozdzielić sekrety produkcji i testów, także gdy użytkownik mówi tylko „schowaj hasło w playbooku”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0246
  program: ansible-vault
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "ansible-core 2.21.4"
---

# ansible-vault

Szyfruje dane dla Ansible algorytmem AES256 z kluczem wyprowadzonym z hasła. Zaszyfrowany plik
albo wartość można bezpiecznie trzymać w repozytorium; `ansible-playbook` odszyfrowuje je w locie,
gdy dostanie hasło (`--vault-password-file` albo `--vault-id`).

## 1. Kiedy `ansible-vault`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| sekrety w zmiennych playbooków i ról | `ansible-vault` |
| sekrety w `.env`, YAML i JSON aplikacji (poza Ansible) | `sops` z kluczem `age` |
| pojedynczy plik do przekazania komuś | `age` |
| podpisywanie artefaktów | `cosign` |

## 2. Polecenia

| Polecenie | Działanie |
|---|---|
| `encrypt PLIK` | szyfruje plik w miejscu (`--output` zapisuje gdzie indziej) |
| `decrypt PLIK [--output -]` | odszyfrowuje w miejscu albo na stdout |
| `view PLIK` | pokazuje treść, plik zostaje zaszyfrowany |
| `encrypt_string --stdin-name NAZWA` | szyfruje wartość ze stdin do bloku `NAZWA: !vault |` |
| `rekey --new-vault-password-file NOWE PLIK` | zmienia hasło |
| `create`, `edit` | otwierają `$EDITOR`; w sesji agenta nie używaj |

Opcje hasła są opcjami podpoleceń (`ansible-vault encrypt --help`), nie programu głównego.
Hasło zawsze z pliku o prawach 0600: `--vault-password-file .haslo-vault`. Bez terminala
`encrypt` nie wypisuje komunikatu o sukcesie; sprawdzaj nagłówek pliku. Kilka sejfów:
`--vault-id prod@.haslo-prod` (nagłówek `$ANSIBLE_VAULT;1.2;AES256;prod`). Gdy podasz kilka
`--vault-id`, `encrypt` wymaga wskazania `--encrypt-vault-id prod`.

## 3. Zasady

1. **Nie podawaj sekretu w argumencie** (`encrypt_string 'Tajne'`): trafia do historii powłoki i
   listy procesów. Przekazuj go na stdin z `--stdin-name`.
2. **`encrypt` i `decrypt` nadpisują plik.** Do odczytu używaj `view` albo `decrypt --output -`.
3. **Edycja bez edytora:** `decrypt --output jawny.yml`, zmiana programowa, `encrypt --output
   plik.yml jawny.yml`, a jawny plik usuń (w `$TMPDIR` `rm` kasuje od razu, bez kosza).
4. **Złe hasło** daje `Decryption failed (no vault secrets were found that could decrypt)`,
   kod wyjścia 1.
5. **Plik hasła poza repozytorium** albo w `.gitignore`; w playbooku pokazuj długość sekretu,
   nie wartość, a zadania z sekretem oznacz `no_log: true`.
6. **Format:** nagłówek `$ANSIBLE_VAULT;1.1;AES256` (bez etykiety) albo `1.2;AES256;etykieta`,
   dalej szesnastkowy szyfrogram. Plik jawny nie musi być YAML: zaszyfrujesz dowolny plik
   (klucz prywatny, certyfikat) i rozpakujesz go modułem `copy` z `decrypt: true` (domyślnie).

## 4. Przepisy

### Przepis 1: pojedyncza wartość ze stdin

```bash przepis
# opcja-spoza-pomocy: --vault-password-file — ansible-vault encrypt_string --help
# opcja-spoza-pomocy: --stdin-name — ansible-vault encrypt_string --help
printf 'haslo-proby\n' > .haslo-vault && chmod 600 .haslo-vault
printf 'Tajne-Haslo-DB' | ansible-vault encrypt_string --vault-password-file .haslo-vault --stdin-name haslo_bazy 2>&1 | head -2
# oczekiwane: haslo_bazy: !vault |
# oczekiwane: $ANSIBLE_VAULT;1.1;AES256
```

### Przepis 2: cały plik, podgląd bez odszyfrowania

```bash przepis
printf 'haslo-proby\n' > .haslo-vault
printf 'api_token: abc123\n' > sekrety.yml
ansible-vault encrypt --vault-password-file .haslo-vault sekrety.yml 2>&1 | cat
head -1 sekrety.yml
ansible-vault view --vault-password-file .haslo-vault sekrety.yml 2>&1 | cat
# oczekiwane: $ANSIBLE_VAULT;1.1;AES256
# oczekiwane: api_token: abc123
```

### Przepis 3: zmiana hasła i odrzucenie starego

```bash przepis
printf 'stare\n' > .stare; printf 'nowe\n' > .nowe
printf 'klucz: 1\n' > s.yml
ansible-vault encrypt --vault-password-file .stare s.yml >/dev/null 2>&1
ansible-vault rekey --vault-password-file .stare --new-vault-password-file .nowe s.yml 2>&1 | cat
ansible-vault view --vault-password-file .stare s.yml >/dev/null 2>&1 || echo stare-haslo-odrzucone
# oczekiwane: Rekey successful
# oczekiwane: stare-haslo-odrzucone
```

### Przepis 4: sejf z etykietą i odczyt na stdout

```bash przepis
printf 'haslo-prod\n' > .haslo-prod
printf 'db: prod\n' > prod.yml
ansible-vault encrypt --vault-id prod@.haslo-prod prod.yml >/dev/null 2>&1
head -1 prod.yml
ansible-vault decrypt --vault-id prod@.haslo-prod prod.yml --output - 2>&1 | cat
# oczekiwane: $ANSIBLE_VAULT;1.2;AES256;prod
# oczekiwane: db: prod
```

## 5. Powiązane programy

`ansible-playbook` (`--vault-password-file`, `--vault-id`), `ansible-inventory` (pokazuje
odszyfrowane zmienne, gdy dostanie hasło), `sops`, `age`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ansible-vault` · danaco-id-0246 · plik `SKILL.md`
