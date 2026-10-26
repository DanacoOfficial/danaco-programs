---
skill: ksef
danaco-id: danaco-id-0102
program: ksef
plik: references/bledy-typowe-agenta.md
temat: "Błędy, które agent zwykle popełnia przy KSeF i fakturach FA(3): objaw, dlaczego powstaje, poprawna praktyka, dowód"
---

# Błędy typowe agenta

## Kiedy czytać ten plik

Przed pierwszą wysyłką w zadaniu i przy każdym nietypowym wyniku. Każdy wiersz to błąd, który model popełnia, gdy
pracuje „z głowy”; „dowód” wskazuje próbę z TEST (10.10.2026) albo plik paczki, który go odtwarza.

## Dane i kwoty

| Błąd | Dlaczego powstaje | Poprawnie | Dowód |
|---|---|---|---|
| pisze XML ręcznie lub szablonem tekstowym | wygląda prosto, a schemat ma sztywną kolejność elementów i wiele pól sum | `buduj-fa3.py` z JSON | `bezjst` → 450 „invalid child element 'GV'” |
| VAT jako suma VAT z wierszy | tak liczy większość arkuszy | VAT raz od sumy netto stawki | `faktura-grosze`: 1,79 a nie 1,80 |
| `float` i `round()` | domyślne w Pythonie | `Decimal` + `ROUND_HALF_UP` | `round(2.675, 2)` = 2,67; `Decimal("0.125")` = 0,12 bez half-up |
| kurs z dnia wystawienia lub tabeli C | „kurs z dziś” | `nbp-kursy do-faktury` z datą obowiązku, tabela A | `faktura-eur`: 4,3797 z 7.10 dla obowiązku 8.10 |
| korekta VAT od różnicy netto | wydaje się równoważne | VAT(po) minus VAT(przed) | netto 1,01 → 0,24: -0,17, nie -0,18 |
| zmyślony NIP „na próbę” bez sumy kontrolnej | schemat sprawdza tylko wzorzec | NIP z poprawną sumą (`audyt-fa3.py` E01) | `nip_ok` w obu skryptach |

## Zaufanie do KSeF

| Błąd | Poprawnie | Dowód |
|---|---|---|
| uznaje `status_code` 200 za dowód poprawności faktury | 200 znaczy „zgodna ze schematem”; kwoty, korekty i dane sprawdzasz sam | zła `P_15` przyjęta (też we wsadzie); korekta ze zmyślonym numerem KSeF przyjęta |
| po 440 zmienia numer faktury, „żeby przeszło” | sprawdź, czy faktura już jest w KSeF; zmiana numeru robi duplikat merytoryczny | 440 mimo zmienionej treści przy tym samym numerze |
| po 410 podmienia NIP sprzedawcy na NIP kontekstu | wystaw w kontekście właściwego sprzedawcy | 410 „Kontekst X nie jest uprawniony ... w imieniu sprzedawcy” |
| przy 450 poprawia plik XML ręcznie | popraw dane i zbuduj od nowa; numer faktury jest wolny po odrzuceniu | ten sam `P_2` po 450 przeszedł z 200 |
| ogłasza „wysłane” bez numeru KSeF i UPO | raport: środowisko, numer KSeF, status, plik UPO | `data.ksef_number`, `upo_path` w odpowiedzi |

## Obsługa narzędzia

| Błąd | Poprawnie | Dowód |
|---|---|---|
| token w `--ksef-token` lub wypisany na ekran | `KSEF_TOKEN` ze zmiennej, plik 0600 (`test-token --zapisz`) | argument jest widoczny w `ps` i w transkrypcie |
| bez `HOME` zadania i `KSEF_CLI_TOKEN_STORE_KEY` | oba ustaw przed `init` | `AUTH_ERROR` kod 3 po zalogowaniu |
| `send batch --wait-upo` bez sprawdzenia liczników | czytaj `session status`: `successfulInvoiceCount` i UPO z `response.upo.pages[]` | `RETRY_EXHAUSTED`, a 3 z 3 faktur przyjęte |
| `ksef upo wait --batch-auto` | `--upo-ref` z `session status` | ~2 minuty polling bez wyniku |
| lista faktur w pętli bez planu limitów | 20 zapytań na godzinę: `--page-size 250`, okna 90 dni | 429 z `Retry-After` ok. 47 minut |
| pobieranie zakupowych po `Issue` | `PermanentStorage` | faktura z 9.10 niewidoczna w oknie 10–11.10 |
| pobiera setki faktur bez pauzy | 16 na minutę; skrypt `pobierz-faktury.py` czeka sam | 429 po 16 pobraniach |
| na PROD „próbnie” | próby tylko na TEST; PROD wysyła prawdziwe faktury | `--env TEST` w `init` |
| uznaje pusty wynik Latarni za awarię lub jej brak | ocenia daty `start` i `published`, potem `ksef health check` | `TOTAL_FAILURE` z 31.01.2026 bez `end` bywa archiwalny |

## Tekst i znaki

| Błąd | Poprawnie | Dowód |
|---|---|---|
| zakłada, że `waliduj` OK = tekst dobry | `audyt-fa3.py` wykrywa podwójne kodowanie, BOM, twardą spację | `moj.xml`: waliduj OK, audyt E13 |
| nazwa z `&` wklejona do XML | escape albo generator | `&` bez encji: parser odrzuca plik |
| podmienia typograficzne znaki na ASCII „dla bezpieczeństwa” | zostaw Unicode | zmienia dane klienta |

## Praca na TEST

Odpowiedzi środowiska testowego są fikcyjne i bez skutków podatkowych; NIP 5261040828 jest wspólny i publiczny,
a w jego kontekście widać faktury innych osób (kilkadziesiąt dziennie). Nie wklejaj tam danych klientów, nie
opisuj numeru KSeF z TEST jako „faktury klienta” i zawsze podaj w raporcie, że wysyłka była na TEST.

## Lista kontrolna przed „gotowe”

1. Środowisko podane (TEST lub PROD), dane z JSON, XML wygenerowany skryptem.
2. `audyt-fa3.py` kod 0, `waliduj` OK; uwagi U.. przeczytane i uzasadnione.
3. `kontekst-faktury.py` kod 0 (status nabywcy i kurs) albo świadoma decyzja klienta.
4. `status_code` 200, numer KSeF i UPO zapisane, numer przy fakturze w systemie klienta.
5. Raport z liczbą faktur przyjętych, odrzuconych (z kodem i hint) i niewysłanych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ksef` · danaco-id-0102 · plik `references/bledy-typowe-agenta.md`
