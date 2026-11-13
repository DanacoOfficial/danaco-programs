---
skill: bench
danaco-id: danaco-id-1062
program: bench
plik: references/crm-site-and-maintenance.md
temat: "Frappe CRM z lokalnej kopii, witryna, polskie ustawienia, API z kluczem, kopie, systemd, bazy danych"
---

# Witryna Frappe CRM, API i utrzymanie

Kiedy czytać ten plik: gdy po `bench init` stawiasz aplikację (Frappe CRM, Helpdesk, ERPNext) i
witrynę dla klienta, ustawiasz polską strefę i formaty, wystawiasz API dla integracji, robisz kopię
albo odtworzenie, generujesz jednostki systemd albo wybierasz bazę danych. Czasy i wyniki
sprawdzono 02.10.2026 na danaco-nexus.

## Aplikacja z lokalnej kopii

```bash
bench get-app crm /danaco-nexus/danaco-programs/applications/frappe-crm/program --skip-assets     # 16,6 s, bez sieci
```

Lokalna kopia (Frappe CRM 1.85.1) jest szybsza niż GitHub i ma sprawdzoną wersję.
Ostrzeżenie `--depth is ignored in local clones` jest nieszkodliwe. Przy pierwszym wdrożeniu dla
klienta dodaj `--resolve-deps`.

## Witryna

```bash
umask 077; AP=$(python3 -c "import secrets; print(secrets.token_urlsafe(16))"); printf '%s' "$AP" > ../admin.haslo
bench new-site crm.klient.pl --db-type mariadb --db-host 127.0.0.1 --db-root-username ADMIN_BAZY \
  --db-root-password "$HASLO_ADMINA_BAZY" --admin-password "$AP" --install-app crm
bench use crm.klient.pl
```

Witryna to domena (`crm.klient.pl` → `sites/crm.klient.pl`); jeden bench obsługuje wiele witryn.

## Polskie ustawienia — w System Settings

```bash
bench --site crm.klient.pl execute frappe.client.set_value \
  --args "['System Settings','System Settings','time_zone','Europe/Warsaw']"
bench --site crm.klient.pl execute frappe.utils.get_system_timezone        # "Europe/Warsaw"
```

Nowa witryna ma strefę `Asia/Kolkata` (rekord utworzony o 00:49 UTC dostał 06:19).
`bench --site … set-config time_zone …` zapisuje tylko `site_config.json` i nie zmienia strefy
używanej przez Frappe. Tą samą metodą ustaw `language` `pl`, `country` `Poland`, `currency` `PLN`,
`date_format` `dd.mm.yyyy`, `number_format` `#.###,##`.

## Zasoby frontendu, serwer, logowanie

```bash
nice -n 10 bench build                       # 27 s; bez tego /crm daje 500 („bundled_assets … NoneType”)
bench serve --port 18055 &
curl -s http://127.0.0.1:18055/api/method/ping                                  # {"message":"pong"}
curl -s -c ciastka -X POST http://127.0.0.1:18055/api/method/login -H 'Content-Type: application/json' \
  -d "{\"usr\":\"Administrator\",\"pwd\":\"$AP\"}"                              # {"message":"Logged In",…}
```

## API z kluczem

```bash
umask 077
bench --site crm.klient.pl execute frappe.core.doctype.user.user.generate_keys --args "['Administrator']" \
  | python3 -c "import json,sys; open('api.sekret','w').write(json.load(sys.stdin)['api_secret'])"
KEY=$(bench --site crm.klient.pl execute frappe.db.get_value --args "['User','Administrator','api_key']" | tr -d '"')
curl -s -X POST http://127.0.0.1:18055/api/resource/Note -H "Authorization: token $KEY:$(< api.sekret)" \
  -H 'Content-Type: application/json' -d '{"title":"Zadzwonić do klienta","public":0}'
```

Integracje używają klucza osobnego użytkownika z ograniczoną rolą, nie Administratora. Zapis
z ciasteczkiem sesji wymaga tokenu CSRF (`CSRFTokenError`) — w skryptach `Authorization: token`.
REST: `GET/POST /api/resource/<DocType>`, `PUT/DELETE /api/resource/<DocType>/<name>`,
metody `/api/method/<ścieżka.funkcji>`.

## Utrzymanie

| Zadanie | Polecenie | Próba 02.10.2026 |
|---|---|---|
| kopia z plikami | `bench --site S backup --with-files` | 0,6 s: `.sql.gz`, `files.tar`, `private-files.tar` w `sites/S/private/backups/` |
| odtworzenie | `bench --site S2 --force restore /ścieżka/baza.sql.gz --with-public-files … --with-private-files …` | 3,8 s, liczba rekordów zgodna |
| migracja | `bench --site S migrate` | 5,4 s |
| stan kolejek | `bench --site S doctor` | świeża witryna: „Scheduler disabled”, „Workers online: 0” |
| aplikacje witryny | `bench --site S list-apps` | `frappe 15.x version-15` |
| jednostki systemd | `bench setup systemd --yes` | 12 plików w `config/systemd/`; instalację w systemie (`--create-symlinks`) zatwierdza administrator |

Przed `migrate`, `get-app`, `update` zrób `backup --with-files` i przenieś kopię poza bench.
Kopia z PostgreSQL odtwarza się tylko do PostgreSQL, z MariaDB do MariaDB. Jednostki systemd
wskazują ścieżki i porty z chwili generowania — generuj je w katalogu docelowym po ustawieniu portów.

## Bazy danych na tym serwerze

- **MariaDB prywatna w `$TMPDIR` nie zadziała**: `mariadb-install-db` kończy się `Permission denied`
  na `ddl_recovery.log`, bo profil AppArmor `mariadbd` pozwala pisać tylko w katalogach systemowych.
  Witryna produkcyjna na MariaDB wymaga usługi `mariadb` włączonej przez właściciela serwera.
- **PostgreSQL: Frappe działa, Frappe CRM nie.** Instalacja, logowanie, API, kopia działają, ale
  utworzenie leada kończy się `DatatypeMismatch: argument of AND must be type boolean, not type smallint`
  — kod CRM zakłada MySQL. PostgreSQL tylko do prób frameworka; CRM, Helpdesk i ERPNext — MariaDB.

## Sprzątanie po próbie

Zatrzymaj `bench serve` (proces na porcie web, `ss -ltnp`), Valkey (`kill $(< valkey-PORT.pid)`),
PostgreSQL (`pg_ctl stop -m fast`) i usuń katalog projektu przez `rm -r` (ok. 1,1–1,9 GB).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bench` · danaco-id-1062 · plik `references/crm-site-and-maintenance.md`
