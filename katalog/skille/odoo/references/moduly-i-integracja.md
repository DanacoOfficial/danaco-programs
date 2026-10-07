# odoo — architektura modułów, integracja, wdrożenie produkcyjne

## Graf zależności modułów — dlaczego 3 moduły dają 28

SKILL.md przepis 4.6 pokazał, że `-i base,web,contacts` zainstalował **28 modułów**. Mechanizm:
plik `__manifest__.py` KAŻDEGO modułu Odoo deklaruje `depends`, listę modułów wymaganych do jego
działania. Odoo REKURENCYJNIE rozwiązuje ten graf przed instalacją — `contacts` (zarządzanie
kontaktami) zależy pośrednio od modułów komunikacji (`mail`, stąd `sms`/`snailmail` jako kanały
powiadomień, `iap` jako framework zakupu usług w aplikacji dla tych kanałów). Dla PLANOWANIA czasu
wdrożenia u klienta, zawsze sprawdź pełny graf PRZED obietnicą terminu — `odoo module` (SKILL.md
sekcja 3) albo analiza plików `__manifest__.py` modułów jawnie wymienionych pozwala oszacować
rzeczywisty zakres PRZED uruchomieniem pełnej, czasochłonnej inicjalizacji.

## Wybór modułów dla typowych potrzeb klienta

| Potrzeba klienta | Moduły startowe (`-i`) |
|---|---|
| Sama baza kontaktów/CRM | `base,web,contacts,crm` |
| Sprzedaż i fakturowanie | `base,web,contacts,sale,account` |
| Sklep internetowy | `base,web,website,website_sale` |
| Magazyn/zapasy | `base,web,stock` |
| Kadry i płace | `base,web,hr,hr_payroll` (ograniczenia lokalizacji polskiej — sekcja główna) |
| Punkt sprzedaży (POS) | `base,web,point_of_sale` |

`base` i `web` są WYMAGANE praktycznie zawsze (rdzeń ORM i interfejs webowy) — pozostałe moduły
dobierz do konkretnej potrzeby klienta, pamiętając o rozroście przez zależności (sekcja wyżej).

## API XML-RPC kontra JSON-RPC — kiedy który

SKILL.md (przepisy 4.8–4.11) demonstruje XML-RPC — Odoo wspiera RÓWNIEŻ JSON-RPC pod
`/jsonrpc` z analogicznym zestawem metod (`call` z parametrami `service`/`method`/`args`
odpowiadającym `common`/`object` z XML-RPC). Wybór praktyczny: XML-RPC ma szerszą, starszą bibliotekę
klientów w wielu językach (wbudowany `xmlrpc.client` w Pythonie, jak w tej sesji, bez żadnej
dodatkowej zależności) — dobry domyślny wybór dla integracji z językiem/środowiskiem BEZ gotowej
biblioteki klienta Odoo. JSON-RPC bywa wygodniejszy z języków/środowisk, gdzie JSON jest natywnym
formatem wymiany (JavaScript/Node.js), unikając narzutu parsowania XML.

## Metody ORM dostępne przez `execute_kw` poza `create`/`read`

SKILL.md przepisy 4.10/4.11 demonstrują `create`/`read` — te same wywołania `execute_kw` obsługują
PEŁNY zestaw operacji ORM Odoo:

```python
# aktualizacja
models.execute_kw(baza, uid, haslo, "res.partner", "write", [[id_rekordu], {"phone": "123456789"}])
# usuniecie
models.execute_kw(baza, uid, haslo, "res.partner", "unlink", [[id_rekordu]])
# wyszukiwanie z filtrem
models.execute_kw(baza, uid, haslo, "res.partner", "search", [[["name", "ilike", "Nexus"]]])
# wyszukiwanie + odczyt w jednym wywolaniu
models.execute_kw(baza, uid, haslo, "res.partner", "search_read", [[["name", "ilike", "Nexus"]]], {"fields": ["name", "email"]})
```

Nie testowane bezpośrednio w tej krótkiej sesji (poza `create`/`read` już potwierdzonymi), ale
udokumentowana, standardowa część API ORM Odoo — te same nazwy metod co w wewnętrznym kodzie Pythona
modułów Odoo (`self.env["res.partner"].search(...)` wewnątrz modułu odpowiada
`execute_kw(..., "search", ...)` z zewnątrz przez API).

## Wdrożenie produkcyjne — różnice względem sesji testowej

| Element | W tej sesji testowej | Na produkcji u klienta |
|---|---|---|
| Baza PostgreSQL | Prywatny, tymczasowy klaster `initdb`, `--auth=trust` | Trwały serwer PostgreSQL projektu, hasło prawdziwe |
| Uruchomienie | Ręczne `nohup`/`kill` | Jednostka systemd projektu, restart automatyczny |
| Dostęp HTTP | Bezpośrednio na porcie testowym | Za `caddy` z HTTPS |
| Liczba workerów | Domyślna (proces jednowątkowy w tej sesji) | `--workers=N` dla obciążenia produkcyjnego (wielowątkowość/wieloprocesowość) |
| Filtr baz (`db_filter`) | Nieustawiony (jedna baza testowa) | Ograniczony do baz KONKRETNEGO klienta, gdy serwer hostuje wiele instancji |
| Kopia zapasowa | Brak (dane testowe, usuwane po sesji) | `odoo db dump` (SKILL.md sekcja 3, świadome filestore) regularnie, przechowywane bezpiecznie |

## Neutralizacja bazy produkcyjnej do testów — `odoo neutralize`

Dla scenariusza "klient chce środowisko testowe będące KOPIĄ produkcji" (SKILL.md przepis 4.12,
`neutralize --help`), `odoo neutralize` uruchomione na skopiowanej bazie blokuje efekty uboczne
niebezpieczne w środowisku testowym: wysyłkę prawdziwych e-maili do klientów końcowych, zadania
zaplanowane (cron) wykonujące rzeczywiste operacje biznesowe, połączenia z zewnętrznymi usługami
płatności. Właściwy krok PO skopiowaniu bazy produkcyjnej klienta (`odoo db dump`/`load` albo
`pg_dump`/`pg_restore` bezpośrednio), PRZED udostępnieniem tej kopii zespołowi testowemu/deweloperom.
