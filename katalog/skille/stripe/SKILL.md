---
name: stripe
description: "Stripe CLI 1.52 i integracja płatności Stripe: webhooki na lokalny adres (`stripe listen --events … --forward-to`), zdarzenia testowe (`stripe trigger`, 121 typów), logi API, wywołania REST (`stripe get/post`, `--dry-run`, `--idempotency`), piaskownice (`stripe sandbox`). Uczy poprawnej integracji: Checkout vs PaymentIntents, kwoty w groszach, realizacja zamówienia wyłącznie z webhooka, weryfikacja podpisu `Stripe-Signature` na surowej treści, idempotencja zdarzeń i zamówień, płatności odroczone, zwroty; zawiera przetestowany odbiornik `references/odbiornik_webhookow.py`. Wymaga klucza API klienta do operacji na koncie. Sięgaj po ten skill przy „płatności Stripe w sklepie/aplikacji”, „webhook Stripe nie dochodzi”, „test płatności bez karty”, „przetestuj obsługę zwrotu/sporu”, „bezpieczny odbiornik webhooków”."
license: Stripe CLI — Apache-2.0. Korzystanie z API Stripe podlega umowie handlowej Stripe (konto klienta).
---

# stripe — Stripe CLI i poprawna integracja płatności

## 1. Do czego służy

Stripe CLI to narzędzie dewelopera integracji: tuneluje webhooki z konta Stripe na `localhost`
(bez publicznego adresu), wyzwala zdarzenia testowe bez prawdziwej karty, pokazuje logi API na żywo
i wysyła surowe żądania REST. Nie zastępuje panelu Stripe ani księgowości.

Najważniejsza wiedza tego skilla nie dotyczy CLI, tylko tego, **jak zbudować integrację, która nie
gubi i nie dubluje zamówień** (rozdz. 3) — CLI służy do sprawdzenia, że tak działa.

Kiedy NIE: operacje na danych klienta bez jego klucza (agent nigdy nie zgaduje kluczy); raporty
finansowe (panel Stripe); w pełni lokalny test bez konta Stripe — tylko odbiornik z rozdz. 5.

## 2. Uruchamianie i dostęp

| Element | Wartość (sprawdzone 02.10.2026) |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/bin/stripe`, `stripe version 1.52.0` |
| Konfiguracja | `~/.config/stripe/config.toml` (profil `default`), po `stripe login` także `oauth_pending.json` |
| Klucz | `STRIPE_API_KEY` w środowisku procesu albo `--api-key` (nie w poleceniu widocznym w historii) |

Bez klucza działają: `--help`, `stripe config --list`, `stripe post … --dry-run`, `stripe login`
(zwraca adres i kod do potwierdzenia przez człowieka). Każde polecenie sieciowe bez klucza kończy się
**kodem 1** i komunikatem:

```
You have not configured API keys yet
  If you already have a key: set STRIPE_API_KEY or pass --api-key <key>.
  To authenticate to an existing account: run `stripe login` (outputs a browser URL for the user).
  If you do not have an account, run `stripe sandbox create` (provisions a claimable sandbox).
```

Trzy sposoby na dostęp — decyzję podejmuje właściciel konta (klient albo właściciel serwera):
1. **Klucz testowy** `sk_test_…` (albo klucz z ograniczeniami `rk_test_…`) z panelu klienta.
2. **`stripe login`** — przepływ urządzenia: CLI wypisuje `browser_url` i `verification_code`,
   człowiek zatwierdza w przeglądarce, potem `stripe login --complete-device`.
3. **`stripe sandbox create [--email …]`** — zakłada nową piaskownicę Stripe „do przejęcia”
   bez przeglądarki. To tworzy zasób na koncie zewnętrznym — tylko na wyraźne polecenie.

Klucze `sk_live_…` nigdy do eksperymentów: `trigger`, `fixtures`, `post` na kluczu produkcyjnym
tworzą prawdziwe obiekty. Polecenia CLI domyślnie działają w trybie testowym (`--live` przełącza).

## 3. Jak zbudować integrację, która działa (kryteria jakości)

1. **Kwoty w najmniejszej jednostce, liczby całkowite**: 129,00 zł = `amount=12900`,
   `currency=pln`. Nigdy `float`.
2. **Checkout Session** (strona płatności Stripe) jako domyślny wybór dla sklepu i usług — Stripe
   obsługuje karty, BLIK, Przelewy24, 3-D Secure i SCA. **PaymentIntents + Payment Element** —
   gdy formularz ma być osadzony na stronie. Subskrypcje — Checkout w trybie `subscription` +
   portal klienta.
3. **Zamówienie realizuje webhook, nie strona powrotu.** Przekierowanie na `success_url` może nie
   nastąpić (zamknięta karta, utrata sieci), a adres można wywołać ręcznie. Strona powrotu tylko
   pokazuje stan; o wydaniu towaru decyduje zdarzenie `checkout.session.completed` z
   `payment_status=paid`.
4. **Płatności odroczone** (metody z potwierdzeniem później): `checkout.session.completed` przychodzi
   z `payment_status=unpaid`, a wynik — jako `checkout.session.async_payment_succeeded` albo
   `…_failed`. Obsłuż oba.
5. **Weryfikacja podpisu** nagłówka `Stripe-Signature` na **surowych bajtach** treści, z tolerancją
   czasu, porównaniem w czasie stałym i obsługą kilku podpisów `v1` (rotacja sekretu). Po
   `json.loads` i ponownej serializacji podpis się nie zgadza (sprawdzone w rozdz. 5).
6. **Idempotencja na dwóch poziomach**: zapisany `event.id` (Stripe dostarcza zdarzenia „co najmniej
   raz” i ponawia przy błędzie) **oraz** stan zamówienia (`opłacone` ustawiane raz) — dwa różne
   zdarzenia mogą dotyczyć tej samej płatności (próba w rozdz. 5: `evt_2` z tym samym
   `client_reference_id` zrealizowałby zamówienie drugi raz, gdyby chronił tylko `event.id`).
7. **Szybka odpowiedź 2xx**, praca właściwa (e-mail, faktura, wysyłka) w zadaniu w tle. Błąd 5xx
   lub przekroczenie czasu = ponowienie przez Stripe.
8. **Kolejność zdarzeń nie jest gwarantowana** — nie zakładaj, że `payment_intent.succeeded` przyjdzie
   przed `checkout.session.completed`; stan bierz z obiektu w zdarzeniu albo pobierz z API.
9. **`Idempotency-Key` przy tworzeniu obiektów** z własnego backendu (`stripe post -i KLUCZ`,
   w SDK parametr `idempotency_key`) — ponowienie żądania po błędzie sieci nie utworzy drugiej
   płatności.
10. **Powiązanie z zamówieniem**: `client_reference_id` albo `metadata[zamowienie]` w sesji;
    w odbiorniku szukasz zamówienia po tym polu.
11. **Zwroty i spory**: `charge.refunded`, `charge.dispute.created` zmieniają stan zamówienia
    i powiadamiają obsługę.
12. **Sekrety**: `sk_…` i `whsec_…` tylko w zmiennych środowiskowych/plikach 600; w repozytorium
    zero kluczy (`gitleaks`).

## 4. Przepisy CLI

### Przepis 1. Webhooki na lokalny odbiornik

```bash
stripe listen --events checkout.session.completed,checkout.session.async_payment_succeeded,checkout.session.async_payment_failed,charge.refunded \
  --forward-to localhost:18030/webhook
# wypisuje: Ready! Your webhook signing secret is whsec_…  → ustaw jako STRIPE_WEBHOOK_SECRET odbiornika
stripe listen --print-secret            # sam sekret (do skryptu)
```

W wersji 1.52 `listen` **wymaga** wskazania zdarzeń: bez `--events`, `--all-snapshot` albo
`--all-thin` kończy się `must specify events to forward using --events, --all-snapshot, or
--all-thin` (sprawdzone, kod 1). `--all-thin` przekazuje „cienkie” zdarzenia (sam identyfikator
i typ — odbiornik musi pobrać obiekt z API); klasyczne zdarzenia z obiektem to `--all-snapshot`
albo lista `--events`. `-H "Naglowek: wartosc"` dokłada nagłówki, `--skip-verify` — przy
odbiorniku z certyfikatem próbnym. Sekret `whsec_…` z `listen` jest ważny dla tej sesji CLI; na
produkcji każdy endpoint w panelu ma własny.

### Przepis 2. Zdarzenia testowe

```bash
stripe trigger checkout.session.completed
stripe trigger payment_intent.payment_failed
stripe trigger charge.refunded
stripe trigger charge.dispute.created
stripe trigger checkout.session.completed --override checkout_session:client_reference_id=ZAM-TEST-1   # składnia z pomocy CLI (customer:email=…)
stripe trigger --help        # 121 nazw zdarzeń (policzone 02.10.2026)
```

`trigger` tworzy w trybie testowym wszystkie obiekty potrzebne do zdarzenia (klienta, płatność,
sesję) i wysyła zdarzenia uboczne. `--override`, `--remove`, `--skip`, `--raw` zmieniają kroki
scenariusza. Bez klucza: kod 1.

Lista kontrolna przed uznaniem integracji za gotową — dla każdego zdarzenia obserwuj log odbiornika
i stan zamówienia: płatność udana; płatność nieudana; płatność odroczona udana i nieudana; ta sama
płatność dostarczona dwa razy (`stripe events resend evt_…`); zwrot pełny i częściowy; spór.

### Przepis 3. Żądanie bez wysyłania i z kluczem idempotencji

```bash
stripe post /v1/payment_intents -d amount=12900 -d currency=pln -d "payment_method_types[]=blik" --dry-run
# {"dry_run": {"method": "POST", "url": "https://api.stripe.com/v1/payment_intents",
#   "params": {"amount": "12900", "currency": "pln", "payment_method_types": ["blik"]}, …}}   (bez klucza, kod 0)
stripe post /v1/checkout/sessions -i zam-2026-001 -d mode=payment -d "line_items[0][price]=price_…" \
  -d "line_items[0][quantity]=1" -d client_reference_id=ZAM-2026-001 -d success_url=https://sklep.pl/dziekujemy
stripe get /v1/events --limit 5
```

`--dry-run` sprawdza składnię pól zagnieżdżonych (`line_items[0][price]`) bez konta. `-e` rozwija
pola (`-e payment_intent`), `-s` pokazuje nagłówki (`Request-Id` do zgłoszeń w Stripe).

### Przepis 4. Diagnoza „webhook nie dochodzi”

1. `stripe logs tail --filter-status-code-type 4XX` — czy żądania aplikacji do API się udają.
2. Okno `stripe listen` — czy zdarzenie w ogóle powstało i jaki kod HTTP zwrócił odbiornik
   (CLI wypisuje wiersz na zdarzenie i wiersz z kodem odpowiedzi odbiornika).
3. 400 z odbiornika: zły sekret (`whsec_` z innej sesji/endpointu), treść zmieniona przed weryfikacją
   (parser JSON, proxy, kodowanie), zegar serwera przesunięty > 5 min.
4. 404/405: zła ścieżka `--forward-to`, framework wymaga końcowego `/`, ochrona CSRF na endpoincie
   (w Django `@csrf_exempt` tylko dla tego widoku).
5. Dochodzi, ale nic się nie dzieje: odbiornik nie obsługuje tego typu zdarzenia albo `listen` nie
   ma go na liście `--events`.

## 5. Odbiornik wzorcowy i jego test (sprawdzone 02.10.2026)

`references/odbiornik_webhookow.py` — tylko biblioteka standardowa Pythona: weryfikacja podpisu
(HMAC-SHA256 z `"{t}.{treść}"`, tolerancja 300 s, `hmac.compare_digest`, wiele `v1`), idempotencja
po `event.id` w SQLite, obsługa typów z rozdz. 3.

```bash
export STRIPE_WEBHOOK_SECRET=whsec_…        # z `stripe listen` albo testowy
python3 -u references/odbiornik_webhookow.py --port 18030 --baza "$TMPDIR/zdarzenia.db"
```

Test bez konta Stripe — treść podpisana funkcją `podpisz()` z tego pliku, wysłana na odbiornik:

| Przypadek | Wynik |
|---|---|
| poprawny podpis | 200 `ok`, log: `REALIZUJ zamowienie ZAM-2026-001 12900 pln` |
| to samo zdarzenie drugi raz | 200 `duplikat` (bez ponownej realizacji) |
| zmieniona kwota w treści, stary podpis | 400 |
| znacznik czasu sprzed 10 min | 400 |
| ta sama treść przeformatowana (`json.dumps(indent=2)`) | 400 — weryfikuj surowe bajty |
| podpis innym sekretem | 400 |
| dwa podpisy `v1`, jeden poprawny (rotacja) | przyjęte |
| nowe `event.id`, to samo zamówienie | 200 `ok` i **druga realizacja** → potrzebny stan zamówienia (rozdz. 3, pkt 6) |

W prawdziwym projekcie użyj oficjalnego SDK (`stripe.Webhook.construct_event` w Pythonie,
`stripe.webhooks.constructEvent` w Node) — robi to samo; ten plik pokazuje mechanizm i służy do
testów odbiornika bez konta.

## 6. Testowe dane płatności

Według dokumentacji Stripe (bez klucza nie sprawdzano tutaj): karta `4242 4242 4242 4242` —
płatność udana; `4000 0025 0000 3155` — wymaga uwierzytelnienia 3-D Secure; `4000 0000 0000 9995` —
odmowa (brak środków); dowolna przyszła data ważności i dowolny CVC. Metody lokalne (BLIK,
Przelewy24) mają w trybie testowym własne ekrany akceptacji/odrzucenia. Do testów automatycznych
lepszy jest `stripe trigger` niż wpisywanie kart w przeglądarce.

## 7. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `You have not configured API keys yet` (kod 1) | brak klucza | `STRIPE_API_KEY` / `stripe login` |
| `must specify events to forward …` | `listen` 1.52 bez listy zdarzeń | `--events …` albo `--all-snapshot` |
| `The 'stripe samples' command is no longer available` | usunięte w 1.51 | szablony z dokumentacji Stripe |
| odbiornik zawsze 400 | sekret z innej sesji/endpointu, treść parsowana przed weryfikacją | sekret z bieżącego `listen`; surowe bajty |
| zamówienie zrealizowane dwa razy | idempotencja tylko po `event.id` albo wcale | stan zamówienia + `event.id` |
| zamówienie „zawisło” jako nieopłacone | płatność odroczona, brak obsługi `async_payment_*` | obsłuż oba zdarzenia |
| kwota 100 razy za mała/duża | złotówki zamiast groszy | `amount` w groszach |
| podwójna płatność po ponowieniu żądania | brak `Idempotency-Key` | `-i`/`idempotency_key` |
| `429 Too Many Requests` w pętli `trigger` | limit tempa API | odstęp między wywołaniami |

## 8. Łączenie z innymi programami

| Program | Rola |
|---|---|
| `python-web` (Django), `frankenphp`/`symfony`, Node | aplikacja z odbiornikiem; w Django widok z `@csrf_exempt` i weryfikacją podpisu |
| `mailpit` | podgląd e-maili potwierdzeń wysyłanych po webhooku |
| `gitleaks`, `trufflehog` | wykrycie `sk_live_`/`whsec_` w repozytorium |
| `playwright-mcp` | przejście przez Checkout w trybie testowym (strona Stripe) |
| `curl` | ręczne wywołanie odbiornika z podpisem z `podpisz()` |

## 9. Licencja

Stripe CLI — Apache-2.0. API Stripe — umowa handlowa i opłaty transakcyjne Stripe na koncie klienta.
