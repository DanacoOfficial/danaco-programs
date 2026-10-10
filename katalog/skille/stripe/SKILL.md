---
name: stripe
description: "Testuje i diagnozuje integrację płatności Stripe przez Stripe CLI 1.52: webhooki przekazywane na lokalny odbiornik (listen), zdarzenia testowe bez karty (trigger, 121 typów), logi API, żądania REST z podglądem bez wysyłania (--dry-run) i kluczem idempotencji, oraz wzorcowy odbiornik webhooków z weryfikacją podpisu i idempotencją. Używaj zawsze, gdy zadanie brzmi: płatności Stripe w sklepie lub aplikacji, webhook Stripe nie dochodzi, test płatności bez karty, obsługa zwrotu lub sporu, bezpieczny odbiornik webhooków, przegląd integracji Checkout albo PaymentIntents."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom. Operacje na koncie wymagają klucza testowego klienta"
metadata:
  danaco-id: danaco-id-1109
  program: stripe
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "1.52.0"
---

# stripe — Stripe CLI i integracja płatności

Stripe CLI to narzędzie dewelopera integracji: tuneluje webhooki z konta Stripe na `localhost`
bez publicznego adresu, wyzwala zdarzenia testowe bez prawdziwej karty, pokazuje logi API na żywo
i wysyła surowe żądania REST. Nie zastępuje panelu Stripe ani księgowości. Najcenniejsza część tego
skilla to zasady integracji, która nie gubi i nie dubluje zamówień, oraz odbiornik, którym
sprawdzisz to bez konta.

## Kiedy stripe, a kiedy inny program

- **stripe** — płatności kartą, BLIK, Przelewy24 przez Stripe w sklepie, SaaS lub aplikacji;
  test webhooków i scenariuszy zwrotu, sporu, płatności odroczonej.
- **python-api-pl** — polskie usługi urzędowe (KSeF, biała lista VAT); e-faktury nie idą przez Stripe.
- **odoo** — faktury i księgowość po stronie sprzedawcy; Stripe tylko przyjmuje płatność.
- **hurl** albo **curl** — test własnego API bez Stripe; **mailpit** — podgląd e-maili po webhooku.
- Operacje na koncie klienta bez jego klucza — nie wykonuj; klucza nie zgaduj i nie zakładaj
  piaskownicy (`stripe sandbox create`) bez wyraźnego polecenia, bo to zasób na koncie zewnętrznym.

## Zasady pracy

1. **Klucz tylko testowy i tylko w zmiennej `STRIPE_API_KEY`.** `--api-key WARTOŚĆ` zostaje
   w historii powłoki i liście procesów; klucz `sk_live_…` przy `trigger` i `post` tworzy prawdziwe
   obiekty na koncie klienta.
2. **Bez klucza działają**: pomoc, `post`/`<zasób> create … --dry-run`, `config --list`, `login`
   (zwraca adres do potwierdzenia przez człowieka). Każde polecenie sieciowe bez klucza kończy się
   kodem 1 i komunikatem `You have not configured API keys yet`.
3. **W skryptach i próbach izoluj konfigurację** (`--config "$PWD/config.toml"`, `unset
   STRIPE_API_KEY`): domyślny `~/.config/stripe/config.toml` konta może mieć zapisany klucz
   z `stripe login`, a wtedy próba trafi na prawdziwe konto.
4. **`listen` w 1.52 wymaga listy zdarzeń** (`--events`, `--all-snapshot` albo `--all-thin`),
   inaczej kod 1. Sekret `whsec_…` z `listen` jest ważny dla tej sesji CLI.
5. **Zamówienie realizuje webhook, nie strona powrotu**, a odbiornik weryfikuje podpis na surowych
   bajtach i jest idempotentny — zasady i lista kontrolna w `references/integracja-platnosci.md`.
6. **Kwoty w groszach** (`amount=12900` = 129,00 zł, `currency=pln`), nigdy liczby zmiennoprzecinkowe.

## Przepisy

Podgląd żądania bez konta — sprawdza składnię pól zagnieżdżonych i kwotę w groszach:

```bash przepis
stripe post /v1/payment_intents -d amount=12900 -d currency=pln -d "payment_method_types[]=blik" --dry-run
stripe customers create --email anna@example.com --name "Anna Nowak" -d "metadata[nip]=5260250274" --dry-run
# opcja-spoza-pomocy: --email — stripe customers create --help (pomoc operacji, nie zasobu)
# opcja-spoza-pomocy: --name — stripe customers create --help
# opcja-spoza-pomocy: --dry-run — stripe customers create --help
# oczekiwane: "url": "https://api.stripe.com/v1/payment_intents"
# oczekiwane: "amount": "12900"
# oczekiwane: "nip": "5260250274"
```

Brak klucza i brak listy zdarzeń przy `listen` — oba kończą się kodem 1 (konfiguracja izolowana
od konta, żeby próba nie użyła zapisanego klucza):

```bash przepis
unset STRIPE_API_KEY; : > config.toml
if stripe --config "$PWD/config.toml" customers list >wynik.txt 2>&1; then echo "lista: kod 0"; else echo "lista: kod $?"; fi
grep -o 'You have not configured API keys yet' wynik.txt
if stripe --config "$PWD/config.toml" listen --forward-to localhost:18030/webhook >wynik.txt 2>&1; then echo "listen: kod 0"; else echo "listen: kod $?"; fi
grep -o 'must specify events to forward' wynik.txt
# oczekiwane: lista: kod 1
# oczekiwane: You have not configured API keys yet
# oczekiwane: listen: kod 1
# oczekiwane: must specify events to forward
```

Wzorcowy odbiornik webhooków i jego test bez konta: poprawny podpis, duplikat, zmieniona kwota,
stary znacznik czasu i przeformatowany JSON:

```bash przepis
export STRIPE_WEBHOOK_SECRET="whsec_test_$(python3 -c 'import secrets; print(secrets.token_hex(16))')"
PORT=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
python3 "$SKILL_DIR/scripts/stripe-odbiornik.py" serwer --port "$PORT" --baza zdarzenia.db > odbiornik.log 2>&1 &
trap 'kill $! 2>/dev/null' EXIT
for _ in $(seq 50); do (echo > /dev/tcp/127.0.0.1/$PORT) 2>/dev/null && break; sleep 0.1; done
bash "$SKILL_DIR/scripts/stripe-test-odbiornika.sh" "http://127.0.0.1:$PORT/webhook"
cat odbiornik.log
# oczekiwane: poprawny podpis: 200 ok
# oczekiwane: to samo zdarzenie drugi raz: 200 duplikat
# oczekiwane: zmieniona kwota, stary podpis: 400
# oczekiwane: znacznik sprzed 10 min: 400
# oczekiwane: przeformatowany JSON: 400
# oczekiwane: REALIZUJ zamówienie ZAM-2026-001 12900 pln
```

Zdarzenia dostępne dla `trigger` (pomoc działa bez klucza):

```bash przepis
stripe trigger --help > zdarzenia.txt
grep -cE '^  [a-z_]+\.[a-z_.]+$' zdarzenia.txt | sed 's/^/typów zdarzeń: /'
grep -E '^  (checkout\.session\.async_payment_failed|charge\.dispute\.created)$' zdarzenia.txt
# oczekiwane: typów zdarzeń: 121
# oczekiwane: checkout.session.async_payment_failed
# oczekiwane: charge.dispute.created
```

Przekazywanie webhooków z konta testowego na odbiornik:

```bash przepis-bez-uruchomienia
# powód: wymaga klucza testowego klienta (STRIPE_API_KEY=sk_test_…) i połączenia z kontem Stripe
stripe listen --events checkout.session.completed,checkout.session.async_payment_succeeded,checkout.session.async_payment_failed,charge.refunded --forward-to localhost:18030/webhook
```

Zdarzenie testowe z powiązaniem z zamówieniem:

```bash przepis-bez-uruchomienia
# powód: wymaga klucza testowego klienta; tworzy obiekty w trybie testowym na jego koncie
stripe trigger checkout.session.completed --override checkout_session:client_reference_id=ZAM-TEST-1
```

## Polecenia i opcje

| Polecenie | Działanie |
|---|---|
| `listen --events A,B --forward-to URL` | webhooki z konta na lokalny adres; `--print-secret` sam sekret |
| `trigger ZDARZENIE` | zdarzenie testowe z obiektami ubocznymi; `--override`, `--remove`, `--skip`, `--raw` |
| `post`/`get`/`delete ŚCIEŻKA -d pole=wartość` | surowe żądanie REST; `--dry-run`, `-i` (idempotencja), `-e` (rozwinięcie), `-s` (nagłówki) |
| `<zasób> <operacja>` | np. `customers create --email … --dry-run`; `stripe help <zasób> <operacja>` — pełne parametry |
| `logs tail` | dziennik żądań API na żywo (z kluczem) |
| `login`, `logout`, `whoami`, `config --list` | dostęp i konfiguracja; `--config PLIK`, `-p PROJEKT` |

## Pułapki

- CLI przy poleceniach sieciowych sprawdza nowszą wersję i pisze `A newer version of the Stripe CLI
  is available` — to informacja; wersję zmienia administrator katalogu programów.
- `stripe samples` usunięto w 1.51 (`The stripe samples command is no longer available`); szablony
  integracji bierz z dokumentacji Stripe.
- Pola zagnieżdżone zapisuj nawiasami (`-d "metadata[nip]=…"`, `--parent[child]=…`), nie kropką.
- Sekret `whsec_…` z `listen` różni się od sekretu endpointu w panelu; odbiornik produkcyjny
  dostaje sekret endpointu.

## Weryfikacja wyniku

Odbiornik przechodzi `scripts/stripe-test-odbiornika.sh` (200, duplikat, cztery odmowy 400) →
z kluczem testowym: `listen` z listą zdarzeń i przejście listy kontrolnej z
`references/integracja-platnosci.md` → `gitleaks` na repozytorium (brak `sk_` i `whsec_`).

## Pliki paczki

- `scripts/stripe-odbiornik.py` — odbiornik webhooków (podpis, tolerancja czasu, idempotencja
  w SQLite) i tryb `podpisz` do testów; punkt odniesienia przy przeglądzie odbiornika klienta.
- `scripts/stripe-test-odbiornika.sh` — pięć prób dowolnego odbiornika pod wskazanym adresem bez
  konta Stripe; uruchamiaj po każdej zmianie kodu webhooka.
- `references/integracja-platnosci.md` — czytaj przy projektowaniu lub przeglądzie integracji,
  dostępie do konta, `listen` i `trigger`, kartach testowych i diagnozie niedochodzących webhooków.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `stripe` · danaco-id-1109 · plik `SKILL.md`
