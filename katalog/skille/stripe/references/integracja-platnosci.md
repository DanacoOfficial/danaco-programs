---
skill: stripe
danaco-id: danaco-id-1109
program: stripe
plik: references/integracja-platnosci.md
temat: "Poprawna integracja płatności Stripe: Checkout i PaymentIntents, webhooki, idempotencja, zdarzenia testowe, diagnoza"
---

# Integracja płatności Stripe

Kiedy czytać ten plik: gdy projektujesz albo przeglądasz integrację płatności w sklepie lub
aplikacji, piszesz odbiornik webhooków, układasz listę zdarzeń do testu przed wdrożeniem albo
diagnozujesz „webhook nie dochodzi” i „zamówienie zrealizowane dwa razy”. Wymaga klucza testowego
klienta tylko tam, gdzie wołasz API Stripe; zasady i odbiornik działają bez konta.

## Dostęp do konta

Decyzję podejmuje właściciel konta (klient albo właściciel serwera):

1. **Klucz testowy** `sk_test_…` albo klucz z ograniczeniami `rk_test_…` z panelu klienta,
   w zmiennej `STRIPE_API_KEY` procesu (nie `--api-key` w poleceniu — widać go w historii i liście
   procesów).
2. **`stripe login`** — przepływ urządzenia: CLI wypisuje `browser_url` i `verification_code`,
   człowiek zatwierdza w przeglądarce, potem `stripe login --complete-device`.
3. **`stripe sandbox create`** — zakłada nową piaskownicę „do przejęcia” na koncie zewnętrznym;
   tylko na wyraźne polecenie, bo tworzy zasób poza serwerem.

Klucze `sk_live_…` nigdy do eksperymentów: `trigger`, `fixtures` i `post` na kluczu produkcyjnym
tworzą prawdziwe obiekty. CLI domyślnie pracuje w trybie testowym (`--live` przełącza).

## Kryteria integracji, która nie gubi i nie dubluje zamówień

1. **Kwoty w groszach, liczby całkowite**: 129,00 zł = `amount=12900`, `currency=pln`.
2. **Checkout Session** jako domyślny wybór (karty, BLIK, Przelewy24, 3-D Secure po stronie
   Stripe); **PaymentIntents z Payment Element**, gdy formularz ma być osadzony; subskrypcje —
   Checkout w trybie `subscription` i portal klienta.
3. **Zamówienie realizuje webhook, nie strona powrotu**: przekierowanie na `success_url` może nie
   nastąpić, a adres można wywołać ręcznie. Wydanie towaru po `checkout.session.completed`
   z `payment_status=paid`.
4. **Płatności odroczone**: `checkout.session.completed` z `payment_status=unpaid`, a wynik jako
   `checkout.session.async_payment_succeeded` albo `…_failed` — obsłuż oba.
5. **Podpis `Stripe-Signature` weryfikuj na surowych bajtach** (HMAC-SHA256 z `"{t}.{treść}"`),
   z tolerancją czasu, porównaniem w czasie stałym i obsługą kilku podpisów `v1` (rotacja sekretu).
   Po `json.loads` i ponownej serializacji podpis się nie zgadza.
6. **Idempotencja na dwóch poziomach**: zapisany `event.id` (Stripe dostarcza „co najmniej raz”)
   oraz stan zamówienia ustawiany raz — dwa różne zdarzenia mogą dotyczyć tej samej płatności.
7. **Szybka odpowiedź 2xx**; e-mail, faktura i wysyłka w zadaniu w tle. 5xx albo przekroczenie
   czasu = ponowienie przez Stripe.
8. **Kolejność zdarzeń nie jest gwarantowana** — stan bierz z obiektu w zdarzeniu albo z API.
9. **`Idempotency-Key` przy tworzeniu obiektów** (`stripe post -i KLUCZ`, w SDK `idempotency_key`).
10. **Powiązanie z zamówieniem**: `client_reference_id` albo `metadata[zamowienie]`.
11. **Zwroty i spory**: `charge.refunded`, `charge.dispute.created` zmieniają stan zamówienia.
12. **Sekrety** `sk_…` i `whsec_…` tylko w zmiennych środowiskowych lub plikach 600; repozytorium
    sprawdzaj `gitleaks`.

W kodzie produkcyjnym używaj oficjalnego SDK (`stripe.Webhook.construct_event` w Pythonie,
`stripe.webhooks.constructEvent` w Node); `scripts/stripe-odbiornik.py` pokazuje ten sam mechanizm
i służy do testu odbiornika bez konta.

## Webhooki na lokalny odbiornik (z kluczem)

```bash
stripe listen --events checkout.session.completed,checkout.session.async_payment_succeeded,checkout.session.async_payment_failed,charge.refunded \
  --forward-to localhost:18030/webhook
stripe listen --print-secret
```

`listen` wypisuje `Ready! Your webhook signing secret is whsec_…` — ustaw go jako
`STRIPE_WEBHOOK_SECRET` odbiornika. Sekret jest ważny dla tej sesji CLI; na produkcji każdy
endpoint w panelu ma własny. `--all-thin` przekazuje zdarzenia „cienkie” (sam identyfikator i typ,
obiekt trzeba pobrać z API), `--all-snapshot` i `--events` — zdarzenia z obiektem. `-H` dokłada
nagłówki, `--skip-verify` — przy odbiorniku z certyfikatem próbnym.

## Zdarzenia testowe (z kluczem)

```bash
stripe trigger checkout.session.completed
stripe trigger payment_intent.payment_failed
stripe trigger charge.refunded
stripe trigger charge.dispute.created
stripe trigger checkout.session.completed --override checkout_session:client_reference_id=ZAM-TEST-1
```

`trigger` tworzy w trybie testowym wszystkie obiekty potrzebne do zdarzenia i wysyła zdarzenia
uboczne; `--override`, `--remove`, `--skip`, `--raw` zmieniają kroki scenariusza.

Lista kontrolna przed uznaniem integracji za gotową — przy każdym zdarzeniu obserwuj dziennik
odbiornika i stan zamówienia: płatność udana; nieudana; odroczona udana i nieudana; ta sama
płatność dostarczona dwa razy (`stripe events resend evt_…`); zwrot pełny i częściowy; spór.

Dane kart testowych według dokumentacji Stripe: `4242 4242 4242 4242` — udana;
`4000 0025 0000 3155` — wymaga 3-D Secure; `4000 0000 0000 9995` — odmowa (brak środków); dowolna
przyszła data i CVC. BLIK i Przelewy24 mają w trybie testowym własne ekrany akceptacji i odrzucenia.

## Diagnoza „webhook nie dochodzi”

1. `stripe logs tail --filter-status-code-type 4XX` — czy żądania aplikacji do API się udają.
2. Okno `stripe listen` — czy zdarzenie powstało i jaki kod HTTP zwrócił odbiornik.
3. 400 z odbiornika: sekret z innej sesji lub endpointu, treść zmieniona przed weryfikacją
   (parser JSON, pośrednik, kodowanie), zegar serwera przesunięty o ponad 5 minut.
4. 404/405: zła ścieżka `--forward-to`, wymagany końcowy `/`, ochrona CSRF (w Django
   `@csrf_exempt` tylko dla widoku webhooka).
5. Dochodzi, ale nic się nie dzieje: odbiornik nie obsługuje typu zdarzenia albo `listen` nie ma
   go na liście `--events`.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `You have not configured API keys yet`, kod 1 | brak klucza | `STRIPE_API_KEY` albo `stripe login` |
| `must specify events to forward …`, kod 1 | `listen` bez listy zdarzeń | `--events …` albo `--all-snapshot` |
| `The stripe samples command is no longer available` | usunięte w 1.51 | szablony z dokumentacji Stripe |
| odbiornik zawsze 400 | sekret z innej sesji, treść parsowana przed weryfikacją | sekret z bieżącego `listen`, surowe bajty |
| zamówienie zrealizowane dwa razy | idempotencja tylko po `event.id` albo żadna | stan zamówienia i `event.id` |
| zamówienie „zawisło” jako nieopłacone | płatność odroczona bez obsługi `async_payment_*` | obsłuż oba zdarzenia |
| kwota sto razy za mała albo za duża | złote zamiast groszy | `amount` w groszach |
| podwójna płatność po ponowieniu | brak `Idempotency-Key` | `-i` albo `idempotency_key` |
| `429 Too Many Requests` w pętli `trigger` | limit tempa API | odstęp między wywołaniami |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `stripe` · danaco-id-1109 · plik `references/integracja-platnosci.md`
