---
skill: odoo
danaco-id: danaco-id-1094
program: odoo
plik: references/moduly-i-wybor.md
temat: "Dobór modułów Odoo do potrzeb klienta, graf zależności, moduły OCA pms dla nieruchomości i alternatywy"
---

# Moduły i wybór

## Kiedy czytać ten plik

Przed ofertą wdrożenia: które moduły zainstalować, ile potrwa instalacja, czy Odoo jest właściwym narzędziem.

## Graf zależności

Każdy `__manifest__.py` deklaruje `depends`, a Odoo rozwiązuje graf rekurencyjnie przed instalacją, więc kilka wskazanych modułów daje dziesiątki. Zmierzone: `-i base,contacts,crm` doinstalowało 44 moduły (m.in. `mail`, `calendar`, `portal`, `sms`, `phone_validation`, `google_gmail`, `microsoft_outlook`), a `sale_management` na gotowej bazie dołożył ok. 21. Do planowania terminu przejrzyj `depends` w manifestach wskazanych modułów (`addons/MODUŁ/__manifest__.py`) przed uruchomieniem instalacji. Wydanie wzorcowe zawiera 638 katalogów modułów w `addons`.

## Moduły startowe według potrzeby

| Potrzeba | Moduły (`-i` lub `module install`) |
|---|---|
| kontakty i CRM | `contacts`, `crm` |
| sprzedaż i fakturowanie | `contacts`, `sale_management`, `account` |
| polska księgowość i e-faktury | `l10n_pl` (pociąga `account`, `l10n_pl_edi`) |
| sklep internetowy | `website`, `website_sale` |
| magazyn | `stock` |
| punkt sprzedaży | `point_of_sale` |
| kadry | `hr` (płace Enterprise poza tym wydaniem) |

`base` i `web` są zawsze; resztę dobierz do potrzeby, pamiętając o rozroście zależności.

## Moduły OCA pms (nieruchomości)

Wydanie `aplikacje/oca-pms/program` zawiera 11 modułów `pms_*`. Dodaj je do `addons_path` po przecinku:

```ini
addons_path = /danaco-nexus/danaco-programs/applications/odoo/program/addons,/danaco-nexus/danaco-programs/applications/oca-pms/program
```

Zmierzone: `db init` 18 s, `module install pms_base pms_crm` 25 s (49 modułów); powstają modele `pms.property`, `pms.room`, `pms.amenity`, `pms.service`, `pms.stage`, `pms.tag`, `pms.team`. `pms_sale` kończy się kodem 1: `Próbujesz zainstalować moduł "pms_sale", który jest zależny od "web_timeline"` (w katalogu nie ma `web_timeline`). Instalowalne z tego zestawu: `pms_base`, `pms_account`, `pms_crm`, `pms_project`, `pms_stock`, `pms_purchase`, `pms_website`. Braki: `web_timeline` (dla `pms_sale`, `pms_website_sale`), `contract` (dla `pms_contract`), `account_asset_management` (dla `pms_account_asset`). Moduł spoza rdzenia Odoo sprawdź pod kątem kompletu zależności, zanim obiecasz go klientowi.

## Kiedy nie Odoo

| Zadanie | Lepsze narzędzie |
|---|---|
| prosta lista zadań lub CRM bez księgowości | `vikunja` albo Frappe CRM (`bench`) |
| zarządzanie projektami z wykresem Gantta | `openproject-run` |
| sam newsletter i listy mailingowe | `listmonk` |
| blog i płatne subskrypcje treści | `ghost` |
| sklep jako główny produkt, bez ERP | `medusa-wzorzec` |
| księgowość w plikach tekstowych | `hledger` |

## Integracje z innymi programami serwera

- `caddy`: HTTPS przed `127.0.0.1:PORT`, w `odoo.conf` `proxy_mode = True` i `list_db = False`.
- `hurl`: testy dymne instancji w CI (`/web/health` 200, `/json/2/…` z kluczem).
- `psql`: zapytania kontrolne do bazy projektu; kopia samej bazy to `pg_dump`, pełna `odoo db dump`.
- `ruff`: kontrola kodu własnych modułów z konfiguracją z wydania wzorcowego.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `odoo` · danaco-id-1094 · plik `references/moduly-i-wybor.md`
