---
skill: ksef
danaco-id: danaco-id-0102
program: ksef
plik: references/sesje-wsad-i-limity.md
temat: "Wysyłka wsadowa, sesje wznawialne, UPO sesji i limity żądań KSeF: co zrobić, gdy send batch kończy się błędem UPO"
---

# Wsad, sesje i limity

## Kiedy czytać ten plik

Gdy wysyłasz więcej niż kilkadziesiąt faktur naraz, gdy `send batch` zwrócił `RETRY_EXHAUSTED`, gdy sesja ma być
wznowiona po przerwaniu albo gdy KSeF odpowiada `429`.

## Wsad: przebieg sprawdzony na TEST (10.10.2026)

```bash
ksef send batch --dir wsad/ --wait-status --save-session partia1
ksef session status --id partia1
```

`--dir` pakuje wszystkie pliki XML katalogu do ZIP (domyślnie; `--archive-format targz` zmienia, a
`--zip`/`--tar-gz` przyjmują gotowe archiwum) i wysyła równolegle (`--parallelism`, domyślnie 4).
Wynik z `--wait-status`: `status_code` 200 „Sesja wsadowa przetworzona pomyślnie”, a `session status` pokazuje w
`response` liczniki `invoiceCount`, `successfulInvoiceCount`, `failedInvoiceCount` i listę stron UPO.
Test: trzy faktury, wszystkie przyjęte w 3 s.

**Czytaj liczniki, nie sam `status_code`.** Kod 200 sesji znaczy, że sesja się zakończyła; o poszczególnych
fakturach mówią `failedInvoiceCount` i lista faktur sesji.

## Pułapka UPO przy `--wait-upo`

`ksef send batch ... --wait-upo` zwróciło w próbie `RETRY_EXHAUSTED: UPO reference number is not available in
session status`, a faktury były przyjęte (widoczne w `invoice list`, 3 z 3). CLI nie znajduje numeru UPO tam,
gdzie jest, pole `upo_ref` jego odpowiedzi jest puste. Numer leży w `session status` w
`response.upo.pages[].referenceNumber`. Obejście:

```bash
ksef --json session status --id partia1 | python3 -c "import sys,json; print(json.load(sys.stdin)['data']['response']['upo']['pages'][0]['referenceNumber'])"
ksef upo wait --session-ref REF_SESJI --upo-ref REF_UPO --out upo-partia.xml
```

Sprawdzone: UPO 6709 B zapisane w 1,4 s. **Nie używaj `ksef upo wait --batch-auto`**: szuka tego samego pustego pola i
czeka cały limit prób (`--max-attempts` 60 po 2 s = 2 minuty) bez wyniku. Zawsze podawaj `--upo-ref` albo
`--max-attempts` z małą liczbą.

Zapisuj sesję (`--save-session NAZWA`); bez tego `ksef session list` jest puste, a numer sesji znasz tylko z
odpowiedzi polecenia. Sesja wsadowa ma okno ważności (w próbie `validUntil` 12 h po utworzeniu).

## Sesja online

`send online` otwiera, wysyła i zamyka sesję jednej faktury. Dla serii (od kilkudziesięciu faktur) kosztowny jest
sam narzut sesji, wtedy wsad. `ksef session list|show|status|export|import|drop` zarządzają zapisanymi
punktami kontrolnymi; `--save-session` na `send online` zapisuje punkt do wznowienia po przerwaniu.

## Limity (zmierzone i podane przez KSeF)

| Limit | Wartość | Gdzie wychodzi |
|---|---|---|
| faktura | 1 MB, 3 MB z załącznikiem | `ksef-narzedzia test-logowanie`; `audyt-fa3.py` E12 |
| faktur w sesji | 10 000 | `ksef-narzedzia test-logowanie` |
| zakres `invoice list` | najwyżej 100 dni | `VALIDATION_ERROR`, kod 2 |
| strona listy | 10–250 pozycji, `--page-offset` to numer strony od 0 | `invoice list` |
| pobieranie faktur | 16 żądań na minutę (HTTP 429, nagłówek `Retry-After`) | zmierzone przy `invoice download` w pętli |
| zapytania `invoice list` (metadane faktur) | **20 na godzinę** (429 z `Retry-After` do ok. 47 minut) | zmierzone 10.10.2026 po serii prób |

Na 429 klient `ksef` kończy się kodem błędu `RATE_LIMIT`; sekundy do odczekania są w `hint` jako `Retry-After:`
(tekst „po 46 minutach i 57 sekundach” czytaj tylko z tej linii, bo mieszanie minut i sekund łatwo przekłamać).
Odczekaj i powtórz (skrypt `scripts/pobierz-faktury.py` czeka do 15 minut, a przy dłuższym limicie kończy się
komunikatem i da się go uruchomić ponownie bez straty pracy). Przy 600 fakturach do pobrania zaplanuj ok. 40 minut (16 na minutę to sufit), a listy nie odpytuj w pętli:
20 zapytań na godzinę wystarcza na 20 stron po 250 faktur, więc zawsze `--page-size 250`.

## Idempotencja: wysyłka powtórzona po przerwaniu

Gdy nie wiesz, czy wysyłka się powiodła (przerwane połączenie, brak odpowiedzi), **nie wysyłaj od razu
ponownie**. Sprawdź `ksef invoice list --subject-type Subject1` po numerze faktury. Ponowna wysyłka przyjętej
faktury kończy się 440 duplikat z numerem KSeF istniejącej (to akurat dobre: dostajesz numer), ale zmiana numeru
`P_2` „żeby przeszło” tworzy drugą fakturę.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ksef` · danaco-id-0102 · plik `references/sesje-wsad-i-limity.md`
