---
skill: ansible-playbook
danaco-id: danaco-id-0245
program: ansible-playbook
plik: references/integrations.md
temat: "Ansible w potoku Danaco: docker, caddy, ssh, vault, tofu; podział odpowiedzialności bez dublowania"
---

# Integracje

**Kiedy czytać ten plik.** Gdy zadanie łączy Ansible z kontenerami, serwerem WWW, SSH lub infrastrukturą. Ta paczka odpowiada za **powtarzalne doprowadzenie hostów do stanu**; wiedzę o narzędziach docelowych trzymają ich paczki i tu jej nie powtarzamy.

| Cel | Kto prowadzi | Co robi playbook |
|---|---|---|
| aplikacja w kontenerze | paczka `docker` (Dockerfile, compose, `docker compose config`, zdrowie) | kładzie `compose.yaml` (`template`), plik sekretu 0600, wywołuje `docker compose up -d --wait` zadaniem z `changed_when` po wyniku; nie opisuje budowy obrazu |
| reverse proxy i TLS | paczka `caddy` (Caddyfile, nagłówki, `caddy validate`, przeładowanie) | kładzie Caddyfile (`template` z `validate: caddy validate --config %s`), handler `caddy reload`; treść konfiguracji, nagłówki i CSP wg paczki `caddy` |
| dostęp do hostów | paczka `ssh` (klucze, `ssh-keyscan`, jednorazowy `sshd` do prób) | inwentarz z `ansible_user`/kluczem; próby zdalne na jednorazowym `sshd` z paczki `ssh`, nie na serwerach Danaco |
| sekrety | paczka `ansible-vault` | zmienne z Vault lub pliki 0600; `secrets.md` |
| maszyny, sieć, DNS | `tofu` | `tofu output` daje adresy do inwentarza; Ansible konfiguruje to, co `tofu` utworzył |
| inwentarz | `ansible-inventory` | `--graph`, `--host` do kontroli przed wdrożeniem |
| pojedyncza czynność na kilku hostach | `ansible` (ad hoc) | zamiast jednorazowego playbooka |

## Schemat wdrożenia aplikacji za Caddy w kontenerze

Kolejność zadań w roli (szczegóły techniczne w paczkach `docker` i `caddy`):

1. katalog aplikacji i plik sekretu (0600), `no_log`, `diff: false`;
2. `template` pliku `compose.yaml`; zadanie sprawdzające `docker compose config --quiet` jako `validate` albo osobny krok z `changed_when: false`;
3. `docker compose up -d --wait` z `changed_when` zależnym od wyniku (`'Started' in stdout`, `'Recreated' in stdout`), żeby przebieg 2 miał `changed=0`;
4. `template` Caddyfile z `validate: caddy validate --config %s`, handler przeładowania;
5. odczyt zdrowia: `uri` na adres lokalny z `retries`/`until`, `check_mode: false`.

Odczyt „czy działa” kończy playbook; bez niego `changed=0` nic nie mówi o działaniu usługi.

## Granice próby

Próby wykonuj na `localhost` z `connection: local` w `$TMPDIR`, kontenerach z prefiksem `k4-` albo jednorazowym `sshd`. Nie łącz się z serwerami Danaco i nie zmieniaj systemu. Zatrzymuj procesy próbne wyłącznie po zapisanym PID lub przez `trap`, nigdy `pkill` po nazwie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ansible-playbook` · danaco-id-0245 · plik `references/integrations.md`
