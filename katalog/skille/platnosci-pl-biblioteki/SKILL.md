---
name: platnosci-pl-biblioteki
description: "Biblioteki (nie samodzielne polecenia CLI) do integracji z polskimi bramkami płatności — `platnosci-pl (npm)` (Node/TypeScript: Przelewy24 przez `@mrboombastic/node-przelewy24`, PayU przez `@ingameltd/payu` i `@fanth/payu-sdk`, Tpay przez `@fanth/tpay-sdk` i `tpay-webhook-auth`) oraz `platnosci-pl (php)` (PHP/Composer: PayU oficjalne `openpayu/openpayu`, Tpay oficjalne `tpay-com/tpay-openapi-php`, Przelewy24 `mnastalski/przelewy24-php`). Sięgaj po ten skill, gdy projekt klienta (sklep, panel rezerwacji, aplikacja) ma przyjmować płatności online jedną z trzech polskich bramek — do wyboru biblioteki, weryfikacji podpisu/sumy kontrolnej powiadomienia (webhook), oraz zrozumienia, co z każdej biblioteki da się sprawdzić bez zakładania konta sandbox u dostawcy."
license: "Wszystkie pakiety npm — MIT. PHP: `openpayu/openpayu` (MIT), `tpay-com/tpay-openapi-php` (MIT), `mnastalski/przelewy24-php` (sprawdź plik LICENSE pakietu przy wątpliwościach — pakiet społecznościowy, nie oficjalny SDK Przelewy24). Wszystkie trzy bramki płatności to usługi komercyjne rozliczane na koncie klienta — biblioteki same są bezpłatne i open source."
---

# platnosci-pl-biblioteki — biblioteki bramek płatności PL (npm i PHP)

## 1. Do czego służy ta paczka i kiedy sięgać

Sześć bibliotek dla trzech bramek płatności, w dwóch ekosystemach — zainstalowane w współdzielonym
magazynie serwera, gotowe do `require`/`use` w kodzie projektu klienta, **nie** samodzielne polecenia
wiersza poleceń:

| Bramka | `platnosci-pl (npm)` | `platnosci-pl (php)` |
|---|---|---|
| Przelewy24 | `@mrboombastic/node-przelewy24` 2.6.2 (społecznościowa) | `mnastalski/przelewy24-php` (społecznościowa) |
| PayU | `@ingameltd/payu` 1.0.5 i `@fanth/payu-sdk` 0.1.6 (dwie alternatywy) | `openpayu/openpayu` (**oficjalna** PayU) |
| Tpay | `@fanth/tpay-sdk` 0.1.0 i `tpay-webhook-auth` 1.0.1 | `tpay-com/tpay-openapi-php` (**oficjalna** Tpay) |

**Ścieżki**: npm — `/danaco-nexus/danaco-programs/zasoby/web-biblioteki/platnosci-pl/node_modules` (magazyn pnpm,
symlinki do `.pnpm/`); PHP — `/danaco-nexus/danaco-programs/zasoby/web-biblioteki/platnosci-pl/php/vendor/
autoload.php` (Composer). W projekcie klienta zwykle instaluje się własne, świeże kopie tych samych
pakietów (`pnpm add`/`composer require`) — magazyn serwera służy do **szybkiej oceny i testu API**
biblioteki przed użyciem, nie jest przeznaczony do bezpośredniego dowiązania w kodzie produkcyjnym
klienta.

**Kiedy NIE używać i czym zastąpić:**
- Potrzeba **oficjalnego, wspieranego przez dostawcę** SDK PayU/Tpay w Node.js → żadna z dwóch
  bibliotek npm PayU (`@ingameltd/payu`, `@fanth/payu-sdk`) nie jest oficjalna — obie są
  społecznościowe; jeśli klient wymaga oficjalnego wsparcia, użyj `platnosci-pl (php)` (PayU/Tpay
  oficjalne) po stronie backendu, nawet jeśli reszta aplikacji jest w Node.
- Integracja z bramką **spoza** tych trzech (Stripe, PayPal, Blik bezpośrednio) → poza zakresem tej
  paczki, szukaj dedykowanej biblioteki przez `npm`/`composer` standardowo.
- Sama weryfikacja statusu VAT/danych kontrahenta przed fakturowaniem płatności → `api-publiczne-pl`
  (`biala-lista-vat`), nie ta paczka.

**Zamienniki na serwerze**: `python-api-pl` (wspomina `przelewy24` jako jedną z wielu bibliotek Pythona
— węższa, mniej rozwinięta niż dedykowane biblioteki JS/PHP tej paczki).

## 2. Uruchamianie na serwerze Nexusa i warunki pracy agenta

Brak poleceń CLI do uruchomienia — to biblioteki wołane z własnego kodu Node.js/PHP. Weryfikacja w tym
skillu: symlink współdzielonego `node_modules`/`vendor` do katalogu roboczego zadania, potem zwykłe
`node plik.mjs`/`php plik.php`:

```bash
ln -s /danaco-nexus/danaco-programs/zasoby/web-biblioteki/platnosci-pl/node_modules ./node_modules
ln -s /danaco-nexus/danaco-programs/zasoby/web-biblioteki/platnosci-pl/php/vendor ./vendor
```

**Sieć**: tylko jeden przepis w tym skillu (sekcja 4, przepis 4 — próba OAuth PayU) faktycznie łączy się
z prawdziwym serwerem bramki (`secure.snd.payu.com`, sandbox); wszystkie
pozostałe przepisy są **całkowicie lokalne** (import, konstrukcja obiektu, funkcje kryptograficzne
czyste) — bez ruchu sieciowego w ogóle.

**Klucze/konta sandbox — zasada tej paczki**: żadna z trzech bramek nie udostępnia jednego,
uniwersalnego, publicznego klucza testowego (w przeciwieństwie np. do KSeF, inny skill tej partii) —
każda wymaga **osobnej, bezpłatnej rejestracji** konta sandbox u dostawcy (PayU:
secure.snd.payu.com/boarding, Przelewy24: sandbox.przelewy24.pl, Tpay: panel.tpay.com sandbox). Agent
**nie zakłada** takich kont samodzielnie w ramach tego skilla — rzeczywiste wywołania sieciowe
wymagające uwierzytelnienia (utworzenie transakcji, sprawdzenie statusu płatności) oznaczono **„nie
wykonano — brak konta testowego”**; przetestowano za to **maksimum tego, co da się zweryfikować bez
konta**: import, kształt API, funkcje czysto lokalne (walidacja, podpis, suma kontrolna) oraz — w jednym
przypadku (PHP PayU) — realne połączenie sieciowe z sandboxem kończące się czytelnym, jednoznacznym
błędem uwierzytelnienia zamiast udanej transakcji.

## 2a. Przepływ płatności — co musi być zrobione dobrze

Biblioteki tylko podpisują i wysyłają żądania; poprawność płatności zależy od przepływu po stronie
aplikacji. Kolejność dla każdej bramki (PayU, Przelewy24, Tpay):

1. **Zamówienie w bazie przed płatnością**: kwota w groszach (`int`), waluta, unikalny
   identyfikator sesji/zamówienia (`sessionId`, `extOrderId`) — jeden na próbę płatności.
2. **Rejestracja transakcji** w bramce (token / adres przekierowania) i przekierowanie klienta.
3. **Powiadomienie (webhook) jako jedyne źródło prawdy** — powrót klienta na stronę sklepu
   (`urlReturn`) niczego nie potwierdza (może go wywołać każdy).
4. **Weryfikacja powiadomienia**: podpis (`verifyNotification`, `verifyPaymentMd5Sum`, JWS Tpay),
   adres IP nadawcy (lista bramki), **zgodność kwoty, waluty i identyfikatora z zamówieniem w bazie**
   (podpis potwierdza, że dane przyszły od bramki — nie, że dotyczą tej kwoty, której oczekujesz).
5. **Potwierdzenie po stronie bramki tam, gdzie jest wymagane**: Przelewy24 wymaga wywołania
   `verifyTransaction` po powiadomieniu — bez tego (wg dokumentacji P24) transakcja nie zostaje
   zaksięgowana.
6. **Idempotencja**: to samo powiadomienie przychodzi wielokrotnie — zmiana statusu tylko raz
   (warunek `WHERE status = 'oczekuje'`), odpowiedź 200 także dla powtórzeń.
7. **Szybka odpowiedź** (bramki ponawiają przy błędzie/timeoucie), ciężka praca w kolejce.
8. Klucze (`crcKey`, `secondKey`, `apiKey`) tylko w zmiennych środowiska/sekretach, nigdy w logach.

**Sprawdzone 02.10.2026 — podpis powiadomienia P24** (`@mrboombastic/node-przelewy24`):

```js
import crypto from 'node:crypto';
import { P24 } from '@mrboombastic/node-przelewy24';        // node_modules → dowiązanie jak w sekcji 2
const p24 = new P24({ merchantId: 11111, posId: 11111, apiKey: 'klucz', crcKey: crc, sandbox: true });
const n = { merchantId: 11111, posId: 11111, sessionId: 'zam-2026-0001', amount: 12345, originAmount: 12345,
            currency: 'PLN', orderId: 987654, methodId: 154, statement: 'p24-A1-B2' };
const sign = crypto.createHash('sha384').update(JSON.stringify({ ...n, crc })).digest('hex');
p24.verifyNotification({ ...n, sign });                  // true
p24.verifyNotification({ ...n, amount: 1, sign });       // false — zmieniona kwota
// podpis z innej kolejności pól ({ crc, ...n }) → false: JSON do SHA-384 musi mieć kolejność z dokumentacji
```

Metody klienta (introspekcja): `isValidP24Options, testAccess, createTransaction,
verifyTransaction, getTransaction, verifyNotification, verifyCardNotification, refund, chargeCard`.
Test własnej obsługi webhooka: podpisane powiadomienie (jak wyżej) + przypadki negatywne
(zły podpis, zła kwota, powtórzenie, nieznany `sessionId`) — każdy musi dać przewidywalny status
i nie zmienić zamówienia dwa razy.

## 3. platnosci-pl (npm) — biblioteki Node.js/TypeScript

### Przepisy przetestowane

**1. Import wszystkich pięciu bibliotek jednym skryptem — potwierdzone kształty API.**
```js
const { P24 } = require("@mrboombastic/node-przelewy24");
const payuIngameltd = require("@ingameltd/payu");
const payuFanth = require("@fanth/payu-sdk");
const tpaySdk = require("@fanth/tpay-sdk");
const { TpayWebhookAuth } = require("tpay-webhook-auth");
```
Wynik: wszystkie pięć importów bez błędu. Rzeczywiste eksporty: `@ingameltd/payu` → `PayU`, `OAuth`,
`AuthenticationError`, `PayUError`, `ProductionIPs`, `SandboxIPs`; `@fanth/payu-sdk` (alternatywna
biblioteka PayU) → `PayuClient`, `PayuTrustedMerchantClient` (**inny** kształt API niż
`@ingameltd/payu` — wybór między nimi to wybór stylu API, nie tylko nazwy pakietu); `@fanth/tpay-sdk` →
`TpayClient`, `notificationResponse`, `parseNotificationPayload`, `verifyPaymentMd5Sum`.

**2. `P24.isIpValid`/`isValidP24Options` — walidacja lokalna, bez sieci i bez klucza.**
```js
const p24 = new P24({ merchantId: 1, posId: 1, apiKey: "x", crcKey: "y", sandbox: true });
P24.isIpValid("127.0.0.1");          // metoda STATYCZNA klasy, nie instancji
p24.isValidP24Options({});
```
Wynik: `isIpValid("127.0.0.1")` → `false` (poprawnie — nie jest to adres P24), `isValidP24Options({})`
→ `false` (konfiguracja pusta, poprawnie odrzucona). **PUŁAPKA dokumentacyjna potwierdzona testem**:
`isIpValid` jest metodą **statyczną** klasy `P24` (`P24.isIpValid(...)`), nie metodą instancji, mimo że
niektóre przykłady w sieci sugerują `instancja.isIpValid(...)` — sprawdzaj `Object.getOwnPropertyNames`
na realnie zainstalowanej wersji zamiast ufać przykładowi z dokumentacji bez weryfikacji.

**3. `P24.verifyNotification` na spreparowanym, nieprawidłowym zgłoszeniu.**
```js
p24.verifyNotification({ merchantId: 1, posId: 1, sessionId: "test", amount: 100,
  originAmount: 100, currency: "PLN", orderId: 1, methodId: 1, statement: "test",
  sign: "0".repeat(68) });
```
Wynik: `false` (bez wyjątku) — czysta funkcja lokalna, bezpieczna do wywołania z dowolnym wejściem przed
zaufaniem prawdziwemu powiadomieniu P24.

**4. `TpayWebhookAuth.checkSignature` — realna walidacja formatu JWS, szybka odmowa.**
```js
const auth = new TpayWebhookAuth();
await auth.checkSignature(Buffer.from("test-body"), "invalid.jws.signature");
```
Wynik (1 ms): `AssertionError: Invalid signature format. The payload segment must be empty.` —
biblioteka waliduje **strukturę** podpisu JWS **przed** próbą pobrania realnego certyfikatu root
Tpay (opisanego w jej README jako „cached and refreshed automatically”) — dla ewidentnie
niepoprawnego formatu w ogóle nie sięga do sieci; dopiero strukturalnie poprawny, ale kryptograficznie
zły podpis wywołałby rzeczywiste pobranie certyfikatu (nietestowane osobno w tym skillu).

**5. Konstrukcja klienta PayU (`@ingameltd/payu`) — bez wywołania sieciowego przy samej konstrukcji.**
```js
const { PayU } = payuIngameltd;
const payU = new PayU("id", "secret", "300046", "klucz", { sandbox: true });
```
Wynik: obiekt utworzony natychmiast, `typeof payU.createOrder === "function"` — konstruktor **nie**
łączy się z siecią; dopiero wywołanie metody (`createOrder`/`captureOrder`) wysyła żądanie — bezpieczne
do budowy/testowania reszty logiki aplikacji przed podłączeniem prawdziwych danych sandbox.

**6. `@fanth/tpay-sdk parseNotificationPayload` — PUŁAPKA: brak walidacji formatu wejścia.**
```js
parseNotificationPayload("nie-jest-to-poprawny-payload-tpay");
// -> { "nie-jest-to-poprawny-payload-tpay": "" }
parseNotificationPayload("id=123&tr_id=TR-1&tr_amount=100.00&tr_crc=xyz&md5sum=abc");
// -> {"id":"123","tr_id":"TR-1","tr_amount":"100.00","tr_crc":"xyz","md5sum":"abc"}
```
Funkcja **nie rzuca wyjątku** na dowolnym tekście — parsuje go jako parametry URL-encoded, zwracając co
najwyżej pusty/zdegenerowany obiekt. **Zawsze łącz z `verifyPaymentMd5Sum`** (przepis 7) jako właściwą
bramką walidacji — samo sparsowanie „się udało” nie oznacza, że dane pochodzą z prawdziwego
powiadomienia Tpay.

**7. `verifyPaymentMd5Sum` — pełny, zweryfikowany cykl kryptograficzny (poprawny i zły przypadek).**
```js
const md5 = crypto.createHash("md5").update(id + tr_id + tr_amount + tr_crc + securityCode).digest("hex");
verifyPaymentMd5Sum({ id, tr_id, tr_amount, tr_crc, md5sum: md5 }, securityCode);       // brak wyjatku
verifyPaymentMd5Sum({ id, tr_id, tr_amount, tr_crc, md5sum: "0".repeat(32) }, securityCode); // wyjatek
```
Wynik: poprawna suma **nie rzuca wyjątku** (sukces = brak błędu, nie wartość zwrotna `true`); zła suma
rzuca dokładnie `Error: Invalid md5sum in the Tpay payment notification`, porównanie przez
`crypto.timingSafeEqual` (odporne na ataki czasowe) — potwierdzona, prawidłowa implementacja
bezpieczeństwa warta rekomendacji klientowi zamiast pisania własnej weryfikacji od zera.

**8. `@fanth/tpay-sdk TpayClient.verifyJwsSignature` — ta sama próba, gorsza jakość komunikatu błędu.**
```js
const { TpayClient } = require("@fanth/tpay-sdk");
const c = new TpayClient({ clientId: "x", clientSecret: "y", sandbox: true });
await c.verifyJwsSignature(Buffer.from("test"), "invalid.jws.signature");
```
Wynik: `SyntaxError: Unexpected token '�', "�{ږ'" is not valid JSON` — **ten sam** rodzaj nieprawidłowego
wejścia co w przepisie 4, ale zupełnie **inny, gorszej jakości** błąd niż w samodzielnym pakiecie
`tpay-webhook-auth` (tam: czytelny `AssertionError: Invalid signature format`). `TpayClient` najwyraźniej
próbuje najpierw base64-zdekodować fragment podpisu i sparsować wynik jako JSON, bez wcześniejszej
walidacji formatu JWS — losowe bajty z nieudanego dekodowania przeciekają do komunikatu błędu.
**Wniosek praktyczny**: do weryfikacji webhooków Tpay preferuj samodzielny pakiet `tpay-webhook-auth`
(przepis 4) zamiast wbudowanej metody `TpayClient.verifyJwsSignature` — ten sam cel, wyraźnie
czytelniejsze i bezpieczniejsze do logowania błędy przy nieprawidłowych/złośliwych danych wejściowych.

**9. Konstruktory alternatywnych klas PayU/Tpay — liczba oczekiwanych argumentów potwierdzona introspekcją.**
```js
TpayClient.length          // 1 (jeden obiekt konfiguracyjny)
PayuClient.length          // 1 (jeden obiekt konfiguracyjny)
PayuTrustedMerchantClient.length   // 2 (dwa argumenty - odrebny tryb "zaufanego kupca")
```
Potwierdza różnicę API między `PayuClient` (standardowy, jeden obiekt konfiguracji) a
`PayuTrustedMerchantClient` (dodatkowy, drugi parametr konstruktora — wariant integracji bez
przekierowania klienta na stronę PayU, dla zaufanych, zweryfikowanych sprzedawców) — sprawdzaj
`.length`/dokumentację TypeScript (`.d.ts`) przed ślepym kopiowaniem przykładu z jednej klasy do drugiej
w tym samym pakiecie.

## 4. platnosci-pl (php) — biblioteki PHP/Composer

### Przepisy przetestowane

**1. Autoload i `class_exists` dla pięciu kluczowych klas trzech pakietów.**
```php
require 'vendor/autoload.php';
class_exists('OpenPayU_Configuration');                              // OK
class_exists('OpenPayU_Order');                                      // OK
class_exists('Przelewy24\\Przelewy24');                               // OK
class_exists('Tpay\\OpenApi\\Utilities\\CacheCertificateProvider');   // OK
class_exists('Tpay\\OpenApi\\Webhook\\JWSVerifiedPaymentNotification'); // OK
```
Wynik: wszystkie pięć — potwierdzony, poprawny autoload Composer dla trzech niezależnych pakietów
jednocześnie (`openpayu/openpayu`, `tpay-com/tpay-openapi-php`, `mnastalski/przelewy24-php`), w tym
głęboko przestrzenne klasy Tpay (`Tpay\OpenApi\Webhook\...`).

**2. `Przelewy24::createSignature` — funkcja statyczna, czysto lokalna, SHA-384.**
```php
Przelewy24\Przelewy24::createSignature(['sessionId' => 'abc', 'amount' => 100]);
```
Wynik: skrót **96-znakowy** (SHA-384), **powtarzalny** dla identycznych danych, **czuły** na
najmniejszą zmianę (`amount: 100` → `101` daje inny skrót) — poprawna, deterministyczna funkcja gotowa
do budowy/weryfikacji podpisu żądania bez kontaktu z serwerem P24.

**3. Ta sama funkcja z polskimi znakami diakrytycznymi — potwierdzone poprawne kodowanie Unicode.**
```php
Przelewy24\Przelewy24::createSignature(['opis' => 'Zażółć gęślą jaźń', 'kwota' => 100]);
```
Wynik: poprawny 96-znakowy skrót bez błędu kodowania — kod źródłowy używa
`JSON_UNESCAPED_UNICODE`, potwierdzone empirycznie, że polskie znaki nie psują obliczenia podpisu
(istotne przy opisach zamówień/produktów w języku polskim).

**4. Konstrukcja klienta `Przelewy24` i dostęp do modułu testowego, bez sieci.**
```php
$p24 = new Przelewy24\Przelewy24(12345, 'raportowy-klucz', 'crc-testowy', false, null);
$p24->tests();   // zwraca Przelewy24\Api\Requests\TestRequests
```
Wynik: obiekt `TestRequests` utworzony natychmiast — biblioteka rozdziela wyraźnie moduł do wywołań
testowych API (`tests()`) od modułu produkcyjnych płatności (`payments()`)/transakcji
(`transactions()`) już na poziomie struktury klas.

**5. PUŁAPKA POWAŻNA I SPECYFICZNA DLA TEGO SERWERA: domyślny katalog pamięci podręcznej OAuth PayU
jest w **współdzielonym, tylko-do-odczytu** magazynie bibliotek.**
```php
OpenPayU_Configuration::setEnvironment('sandbox');
OpenPayU_Configuration::setMerchantPosId('300046');
OpenPayU_Order::retrieve('id-zamowienia');
```
Pierwsza próba (bez jawnego `setOauthTokenCache`) kończy się **lokalnym** błędem, zanim dojdzie do
sieci: `OpenPayU_Exception: Cache directory [.../vendor/openpayu/openpayu/lib/OpenPayU/Cache] not
exist or not writable` — domyślna implementacja `OauthCacheFile` próbuje pisać **względem własnej
ścieżki instalacji pakietu**, która na serwerze Danaco jest częścią **wspólnego, tylko-do-odczytu**
magazynu `web-biblioteki` (nie własnego, zapisywalnego `vendor/` projektu klienta). **Naprawa**:
```php
@mkdir(__DIR__ . '/cache-oauth', 0700, true);
OpenPayU_Configuration::setOauthTokenCache(new OauthCacheFile(__DIR__ . '/cache-oauth'));
```
Po wskazaniu zapisywalnego katalogu **we własnym** katalogu roboczym zadania, wywołanie faktycznie
dotarło do prawdziwego serwera sandbox PayU (`secure.snd.payu.com`) i
zwróciło **realny, czytelny błąd uwierzytelnienia**: `OpenPayU_Exception: Oauth error: [code=401],
[message=invalid_client - No oauth customer with clientId = 300046]` — potwierdza, że POS ID `300046`
z oficjalnego README PayU to **wyłącznie przykład formatu w dokumentacji**, nie działający,
współdzielony klucz testowy (odwrotnie niż certyfikat testowy KSeF w innym skillu tej partii) — a
jednocześnie potwierdza, że cała reszta implementacji (żądanie OAuth, adres sandbox, parsowanie
odpowiedzi błędu) działa poprawnie i tylko brakuje prawdziwych danych z panelu PayU klienta. **Ten sam
wzorzec katalogu cache dotyczy każdego pakietu instalowanego z `web-biblioteki` zamiast z własnego,
zapisywalnego `vendor/` projektu** — warto to sprawdzić z góry przy każdej bibliotece PHP tego
wspólnego magazynu, która zapisuje cokolwiek na dysk przy imporcie.

## 5. Jakość studyjna, wydajność, limity, pułapki — zbiorczo

- **Żadna z trzech bramek nie ma publicznego, uniwersalnego klucza sandbox** (sekcja 2) — w
  przeciwieństwie do KSeF; realne testy transakcyjne wymagają rejestracji konta klienta u dostawcy.
- **Dwie różne, niekompatybilne biblioteki PayU w npm** (`@ingameltd/payu` vs `@fanth/payu-sdk`,
  sekcja 3 przepis 1) — ustal z klientem/zespołem, której API używać **przed** rozpoczęciem integracji,
  nie mieszaj obu w jednym projekcie.
- **Funkcje parsujące bywają liberalne, funkcje weryfikujące — ścisłe** (sekcja 3, przepisy 6–7) —
  zawsze łącz `parse*`/`verify*` w parze, nigdy nie ufaj samemu sparsowaniu jako dowodowi autentyczności
  powiadomienia płatności.
- **Domyślne ścieżki cache/zapisu bibliotek ze wspólnego magazynu mogą być tylko-do-odczytu na tym
  serwerze** (sekcja 4, przepis 5) — sprawdzaj to z wyprzedzeniem dla każdej biblioteki PHP/Node,
  która zapisuje pliki lokalnie (tokeny OAuth, cache certyfikatów), nie tylko dla PayU.
- **Przykładowe wartości (POS ID, klucze) w README bibliotek to ilustracja formatu, nie działające
  dane** (sekcja 4, przepis 5) — zawsze kończy się to czytelnym błędem uwierzytelnienia API dostawcy,
  nigdy nie zakładaj, że przykład z dokumentacji zadziała bez własnej rejestracji.
- **Podpis/suma kontrolna to funkcje czysto lokalne, bezpieczne do rozbudowanych testów jednostkowych**
  (sekcja 3 przepis 7, sekcja 4 przepisy 2–3) — buduj testy automatyczne wokół nich bez potrzeby
  mockowania sieci ani kosztu prawdziwego wywołania API.
- **Dwie biblioteki tego samego dostawcy mogą różnić się jakością obsługi błędów, nie tylko API**
  (sekcja 3, przepis 8) — przy wyborze między konkurencyjnymi bibliotekami tej samej bramki testuj
  celowo ścieżki błędne (nieprawidłowy podpis, brak pola, zły typ danych), nie tylko happy path z
  README — różnica bywa istotna dla jakości logów produkcyjnych i łatwości diagnozowania problemu
  klienta końcowego przy realnej, nieudanej płatności.

**Strategia testowania przed uzyskaniem konta sandbox klienta**: zacznij od importu i introspekcji
(`Object.getOwnPropertyNames`/`class_exists`/`.length` konstruktora) żeby poznać rzeczywisty, aktualnie
zainstalowany kształt API — dokumentacja/README bywa nieaktualna względem zainstalowanej wersji
(sekcja 3, przepis 2). Następnie przetestuj **wszystkie** funkcje czysto lokalne (podpisy, sumy
kontrolne, walidacja) na spreparowanych danych — to właśnie one obsługują webhooki/powiadomienia w
produkcji i muszą działać bezbłędnie zanim jakakolwiek prawdziwa płatność w ogóle nastąpi. Dopiero na
końcu, gdy klient dostarczy dane konta sandbox, przetestuj rzeczywiste tworzenie transakcji —
wcześniejsze kroki eliminują większość błędów integracji jeszcze przed tym kosztownym (czasowo) etapem.

## 6. Łączenie z innymi programami serwera i weryfikacja wyniku

- **`ksef` (inny skill tej partii) → płatności**: po wystawieniu faktury w KSeF naturalnym krokiem jest
  wygenerowanie linku/żądania płatności jedną z trzech bramek za pomocą tej paczki — numer faktury
  KSeF jako `description`/`sessionId` żądania płatności ułatwia późniejsze uzgodnienie wpłaty z fakturą.
- **`api-publiczne-pl` (`biala-lista-vat`) → weryfikacja przed uznaniem wpłaty**: przy operacjach B2B
  sprawdź status VAT kontrahenta równolegle z obsługą powiadomienia o płatności.
- **Weryfikacja wyniku, zbiorczo**: (1) import/`class_exists` jako pierwszy, tani test integralności
  instalacji biblioteki; (2) funkcje `verify*`/`createSignature` jako w pełni testowalne offline —
  buduj wokół nich testy jednostkowe projektu klienta; (3) każde realne wywołanie sieciowe do sandboxa
  dostawcy — sprawdzaj kod błędu/komunikat **dosłownie** (np. `invalid_client` konkretnie nazywa
  problem z `clientId`, nie ogólny błąd sieci) przed założeniem, że integracja jest zepsuta.

## 7. Licencja

Wszystkie pięć pakietów npm — **MIT**: `@mrboombastic/node-przelewy24` 2.6.2, `@ingameltd/payu` 1.0.5,
`@fanth/payu-sdk` 0.1.6, `@fanth/tpay-sdk` 0.1.0, `tpay-webhook-auth` 1.0.1 — bez ograniczeń użycia
komercyjnego. PHP: `openpayu/openpayu` (oficjalny SDK PayU, MIT) i `tpay-com/tpay-openapi-php`
(oficjalny SDK Tpay, MIT) — obie wspierane bezpośrednio przez dostawcę; `mnastalski/przelewy24-php` to
pakiet **społecznościowy** (nieoficjalny) — sprawdź plik LICENSE konkretnej wersji przed
redystrybucją, mimo że samo użycie do integracji projektu klienta jest typowym, bezpiecznym
zastosowaniem. Wszystkie trzy bramki płatności same w sobie są usługami **komercyjnymi**, rozliczanymi
na koncie klienta — biblioteki klienckie są jedynie darmowym, open source'owym połączeniem z nimi.
