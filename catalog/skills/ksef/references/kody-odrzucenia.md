---
skill: ksef
danaco-id: danaco-id-0102
program: ksef
plik: references/kody-odrzucenia.md
temat: "Kody statusu i błędy odrzucenia faktury w KSeF: komunikat, przyczyna, naprawa, plus błędy klienta ksef"
---

# Kody odrzucenia i błędy klienta

## Kiedy czytać ten plik

Gdy `ksef send` zwraca `ok: false`, status inny niż 200 albo kod wyjścia różny od 0. Tabela pochodzi z prób na
TEST z 10.10.2026; kody, których tam nie wywołano, są oznaczone i czytasz je z `errors[0].hint`.

## Jak czytać odpowiedź

```json
{"ok": false, "errors": [{"code": "API_ERROR",
 "message": "Invoice processing failed with status 450.",
 "hint": "Błąd weryfikacji semantyki dokumentu faktury Details: The element 'Podmiot2' ... has invalid child element 'GV' ..."}]}
```

Numer po `status` to kod KSeF; `hint` to opis kodu i po `Details:` szczegół (przy 450 to komunikat walidatora XSD
z nazwą elementu). Kodowanie w `--json` ucieka polskie litery (`ł`); `python3 -c 'import json'` ich nie
psuje, `grep` po tekście tak.

## Kody sprawdzone na TEST

| Kod | Opis w hint | Przyczyna w próbie | Naprawa |
|---|---|---|---|
| 200 | Sukces | faktura przyjęta, `ksef_number` i UPO | zapisz numer KSeF |
| 410 | Nieprawidłowy zakres uprawnień: „Kontekst X nie jest uprawniony do wystawienia faktury w imieniu sprzedawcy (NIP: Y)” | `Podmiot1/NIP` różny od NIP kontekstu logowania | wystaw w kontekście sprzedawcy albo nadaj uprawnienie; nie zmieniaj NIP w XML, by „przeszło” |
| 440 | Duplikat faktury: „Faktura o numerze KSeF ... została już prawidłowo przesłana ... w sesji ...” | ten sam NIP sprzedawcy i `P_2` co faktura już przyjęta | nie ponawiaj; pobierz istniejącą (`ksef invoice download`); poprawka to korekta, nie ten sam numer |
| 450 | Błąd weryfikacji semantyki dokumentu faktury | naruszenie XSD: brak `JST` i `GV`, zły element, plik niebędący fakturą (`Could not find schema information for the element 'Faktura'`) | popraw według komunikatu; wcześniej łapie to `ksef-narzedzia waliduj` |

Odrzucona faktura (410, 450) **nie zajmuje numeru**: po poprawce wysyłasz ją z tym samym `P_2` i przechodzi
(sprawdzone: ten sam numer, 450 a potem 200). Przyjęta zajmuje go na stałe: zmiana treści przy tym samym
numerze daje 440, nawet gdy kwoty są inne.

Kody spoza tej tabeli (np. 400, 415, 420, 430, 500) nie były wywoływane w paczce; czytaj ich opis z `hint` i nie
zgaduj. Limity techniczne podaje `ksef-narzedzia test-logowanie` (1 MB na fakturę, 3 MB z załącznikiem,
10 000 faktur w sesji). `audyt-fa3.py` zgłasza przekroczenie 1 MB jako E12 przed wysyłką.

## Czego KSeF nie odrzuci (przyjmie z kodem 200)

| Błąd w fakturze | Dowód | Kto to łapie |
|---|---|---|
| zła kwota łączna `P_15` | wysyłka 10.10.2026, status 200 (także w sesji wsadowej) | `audyt-fa3.py` E07 |
| VAT policzony z sum wierszy zamiast od sumy stawki | przyjmowany, to ten sam schemat | `audyt-fa3.py` E04 |
| korekta wskazująca nieistniejący numer KSeF | numer `5261040828-20261009-0123AB-456CDE-12` przyjęty, 200 | `audyt-fa3.py` sprawdza tylko wzorzec numeru (E11) |
| nabywca nieczynny na białej liście | schemat go nie dotyczy | `biala-lista-vat` przed wysyłką |
| NIP nabywcy ze złą sumą kontrolną, ale poprawnym wzorcem | schemat sprawdza wzorzec, nie sumę | `audyt-fa3.py` E01 |

## Błędy klienta `ksef` (nie KSeF)

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `AUTH_ERROR`, kod 3 po wcześniejszym logowaniu | brak `KSEF_CLI_TOKEN_STORE_KEY` albo inny `HOME` | ustaw oba jak w SKILL.md |
| `VALIDATION_ERROR`, kod 2: `Date range exceeds KSeF limit` | `invoice list` na więcej niż 100 dni | okna po 90 dni (`scripts/pobierz-faktury.py`) |
| `VALIDATION_ERROR: Invalid subject type` | zła wartość `--subject-type` | `Subject1`, `Subject2`, `Subject3`, `SubjectAuthorized` |
| `RATE_LIMIT HTTP 429` „Przekroczono limit 16 żądań na minutę” | pobieranie faktur pętlą | czekaj `Retry-After` sekund; skrypt paczki robi to sam |
| `RETRY_EXHAUSTED: UPO reference number is not available in session status` przy `send batch --wait-upo` | CLI nie znajduje numeru UPO w odpowiedzi sesji | faktury zwykle są przyjęte; patrz `references/sesje-wsad-i-limity.md` |
| `API_ERROR ... status 450` z `Could not find schema information` | plik nie jest FA(3) (zła przestrzeń nazw, rozmiar zero, HTML zamiast XML) | sprawdź nagłówek i `waliduj` |

## Postępowanie po odrzuceniu

1. Przeczytaj `hint` w całości, nie tylko kod.
2. Napraw źródło danych (JSON), nie wynikowy XML, i zbuduj od nowa `buduj-fa3.py`.
3. Powtórz `audyt-fa3.py` i `waliduj`, dopiero potem `send`.
4. Przy 440 najpierw ustal, czy faktura już jest w KSeF (`ksef invoice list --subject-type Subject1`), zanim
   zmienisz numer; zmiana numeru na „wolny” tworzy drugą fakturę za to samo.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ksef` · danaco-id-0102 · plik `references/kody-odrzucenia.md`
